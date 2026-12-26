import argparse
from datetime import datetime, timedelta, timezone
from itertools import zip_longest
import json
import os
from pathlib import Path
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent / "supp"))
from chat_history import load_chats, parse_time
from git_evidence import collect, repository_root

DESCRIPTION = "Collect bounded evidence of recent work from Claude Code and Codex chats and local Git."
CURRENT_CHAT_VARIABLES = ("CLAUDE_CODE_SESSION_ID", "CODEX_THREAD_ID")
EXCERPT_CHARACTERS = 700
ENDING_CHARACTERS = 900
REPEATED_TEXT_CHARACTERS = 80


def term_pattern(terms):
    if not terms:
        return None
    alternatives = []
    for term in terms:
        words = [re.escape(word) for word in re.split(r"[-_\s]+", term) if word]
        if not words:
            raise ValueError("Search terms must contain text")
        alternatives.append(r"[-_\s]*".join(words))
    return re.compile("|".join(alternatives), re.I)


def excerpt(text, pattern, limit):
    if len(text) <= limit:
        return text
    match = pattern.search(text) if pattern else None
    start = max(0, min(match.start() - limit // 3, len(text) - limit)) if match else 0
    return ("…" if start else "") + text[start:start + limit] + ("…" if start + limit < len(text) else "")


def render(message, text):
    return {"message": message.number, "role": message.role, "time": message.time.isoformat(timespec="minutes"),
            "text": text}


def relevant_messages(chat, pattern, since, seen):
    selected = []
    for message in chat.messages:
        repeated = (message.role, message.text) in seen
        if len(message.text) >= REPEATED_TEXT_CHARACTERS:
            seen.add((message.role, message.text))
        in_window = since is None or message.time >= since
        matches = pattern.search(message.text) if pattern else message.role == "user"
        if in_window and matches and not repeated:
            selected.append(message)
    return selected


def select_within_budget(matches, pattern, budget):
    chosen = {chat.identifier: [] for chat, _ in matches}
    used = 0
    newest_first = [[(chat, message) for message in reversed(messages)] for chat, messages in reversed(matches)]
    for turn in zip_longest(*newest_first):
        for candidate in filter(None, turn):
            chat, message = candidate
            text = excerpt(message.text, pattern, EXCERPT_CHARACTERS)
            if used + len(text) > budget:
                return chosen, used
            chosen[chat.identifier].append(render(message, text))
            used += len(text)
    return chosen, used


def describe_chat(chat, messages, excerpts):
    last = chat.messages[-1]
    return {"chat": chat.identifier, "source": chat.source, "title": chat.title,
            "started": chat.messages[0].time.isoformat(timespec="minutes"),
            "last_active": last.time.isoformat(timespec="minutes"),
            "message_count": len(chat.messages), "match_count": len(messages),
            "excerpts": sorted(excerpts, key=lambda item: item["message"]),
            "ending": render(last, excerpt(last.text, None, ENDING_CHARACTERS))}


def search(args, root, git_root):
    pattern = term_pattern(args.term)
    since = None if args.all else datetime.now(timezone.utc) - timedelta(days=args.days)
    excluded = {os.environ[name] for name in CURRENT_CHAT_VARIABLES if os.environ.get(name)} | set(args.exclude_chat)
    chats, gaps, source_bytes = load_chats(root, args.claude_home, args.codex_home, since, excluded)
    if not excluded:
        gaps.append("The current chat could not be identified; pass --exclude-chat if it appears below")
    seen = set()
    matches = [(chat, messages) for chat in chats if (messages := relevant_messages(chat, pattern, since, seen))]
    chosen, used = select_within_budget(matches, pattern, args.budget)
    shown = [(chat, messages) for chat, messages in matches if chosen[chat.identifier]]
    total = sum(len(messages) for _, messages in matches)
    returned = sum(map(len, chosen.values()))
    limits = [f"Showing {returned} of {total} matching messages; raise --budget or narrow the terms"] if returned < total else []
    if git_root is None:
        gaps.append(f"Not a Git repository: {root}")
    return {"root": str(root), "terms": args.term, "since": since.isoformat(timespec="minutes") if since else None,
            "chats": [describe_chat(chat, messages, chosen[chat.identifier]) for chat, messages in reversed(shown)],
            "git": collect(root, pattern, since, parse_time) if git_root else None,
            "coverage": {"chats_searched": len(chats), "chats_matching": len(matches), "source_bytes": source_bytes,
                         "conversation_characters": sum(len(message.text) for chat in chats for message in chat.messages),
                         "excerpt_characters": used},
            "gaps": gaps, "limits": limits}


def find_chat(chats, identifier):
    found = [chat for chat in chats if chat.identifier.startswith(identifier)]
    if len(found) != 1:
        raise ValueError(f"Expected one chat in this project matching {identifier}, found {len(found)}")
    return found[0]


def read(args, root, git_root):
    chats, gaps, _ = load_chats(root, args.claude_home, args.codex_home, None, set())
    chat = find_chat(chats, args.chat)
    messages = chat.messages[args.start - 1:]
    if not messages:
        raise ValueError(f"The chat has {len(chat.messages)} messages")
    shown, remaining = [], args.budget
    for message in messages:
        if shown and len(message.text) > remaining:
            break
        text = excerpt(message.text, None, args.budget)
        shown.append(render(message, text))
        remaining -= len(text)
    following = shown[-1]["message"] + 1
    return {"chat": chat.identifier, "source": chat.source, "title": chat.title, "message_count": len(chat.messages),
            "messages": shown, "next_start": following if following <= len(chat.messages) else None,
            "gaps": [gap for gap in gaps if str(chat.path) in gap]}


def positive(value):
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("must be at least 1")
    return number


def configure(parser, handler, budget):
    parser.add_argument("--repo", type=Path, default=Path("."), help="project whose history is read")
    parser.add_argument("--budget", type=positive, default=budget, help="maximum characters of chat text to return")
    parser.add_argument("--claude-home", type=Path, default=Path(os.environ.get("CLAUDE_CONFIG_DIR", Path.home() / ".claude")))
    parser.add_argument("--codex-home", type=Path, default=Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")))
    parser.set_defaults(handler=handler)


def main():
    parser = argparse.ArgumentParser(description=DESCRIPTION)
    commands = parser.add_subparsers(dest="command", required=True)
    searching = commands.add_parser("search", help="find recent chat excerpts and Git changes, optionally on a topic")
    configure(searching, search, 20000)
    searching.add_argument("--term", action="append", default=[], help="topic wording; repeat for alternatives")
    window = searching.add_mutually_exclusive_group()
    window.add_argument("--days", type=positive, default=7, help="how far back to look")
    window.add_argument("--all", action="store_true", help="search the full saved history")
    searching.add_argument("--exclude-chat", action="append", default=[], help="chat ID to skip; repeatable")
    reading = commands.add_parser("read", help="read consecutive messages from one chat")
    configure(reading, read, 12000)
    reading.add_argument("--chat", required=True, help="chat ID or unique prefix")
    reading.add_argument("--start", type=positive, default=1, help="message number to start from")
    args = parser.parse_args()
    try:
        directory = args.repo.expanduser().resolve(strict=True)
        git_root = repository_root(directory)
        root = Path(git_root).resolve() if git_root else directory
        print(json.dumps(args.handler(args, root, git_root), indent=1, ensure_ascii=False))
        return 0
    except (OSError, ValueError, OverflowError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    sys.exit(main())
