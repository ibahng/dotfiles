from dataclasses import dataclass, field
from datetime import datetime, timezone
import json
from pathlib import Path
import re

INJECTED_BLOCK = re.compile(r"<(system-reminder|task-notification|local-command-stdout|local-command-stderr|local-command-caveat)>.*?</\1>", re.S)
COMMAND_NAME = re.compile(r"<command-name>(.*?)</command-name>", re.S)
COMMAND_ARGUMENTS = re.compile(r"<command-args>(.*?)</command-args>", re.S)
CODEX_INJECTED = ("# AGENTS.md", "<environment_context", "<skill>", "<skill ", "<codex_internal_context",
                  "<user_instructions", "<turn_aborted")
INTERRUPTION = "[Request interrupted by user"


@dataclass
class Message:
    number: int
    role: str
    time: datetime
    text: str


@dataclass
class Chat:
    source: str
    identifier: str
    path: Path
    title: str = ""
    messages: list = field(default_factory=list)
    unreadable_lines: int = 0

    def add(self, role, timestamp, text):
        text = text.strip()
        if text:
            self.messages.append(Message(len(self.messages) + 1, role, parse_time(timestamp), text))


def parse_time(value):
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)


def within(path, root):
    path = Path(path)
    return path == root or root in path.parents


def records(chat):
    with chat.path.open(encoding="utf-8", errors="replace") as source:
        for line in source:
            try:
                record = json.loads(line)
            except ValueError:
                chat.unreadable_lines += 1
                continue
            if isinstance(record, dict):
                yield record
            else:
                chat.unreadable_lines += 1


def text_blocks(content, kinds):
    if isinstance(content, str):
        return [content]
    return [block["text"] for block in content if block.get("type") in kinds]


def claude_text(text):
    name = COMMAND_NAME.search(text)
    if name:
        arguments = COMMAND_ARGUMENTS.search(text)
        request = arguments[1].strip() if arguments else ""
        return f"{name[1].strip()} {request}" if request else ""
    text = INJECTED_BLOCK.sub("", text).strip()
    return "" if text.startswith(INTERRUPTION) else text


def written_in_conversation(record):
    return (record.get("type") in ("user", "assistant")
            and not any(record.get(flag) for flag in ("isMeta", "isCompactSummary", "isSidechain"))
            and (record.get("origin") or {}).get("kind", "human") == "human")


def load_claude_chat(path, root):
    chat = Chat("claude-code", path.stem, path)
    in_project = recognized = False
    for record in records(chat):
        if record.get("cwd") and within(record["cwd"], root):
            in_project = True
        if record.get("type") == "ai-title":
            chat.title = record.get("aiTitle", chat.title)
        recognized = recognized or record.get("type") in ("user", "assistant", "ai-title")
        if written_in_conversation(record):
            blocks = text_blocks(record["message"]["content"], ("text",))
            chat.add(record["type"], record["timestamp"], "\n".join(filter(None, map(claude_text, blocks))))
    if not recognized:
        raise ValueError("no recognizable Claude Code records")
    return chat if in_project else None


def is_codex_subagent(metadata):
    return bool(metadata.get("parent_thread_id")) or metadata.get("thread_source") == "subagent"


def codex_metadata(path):
    with path.open(encoding="utf-8", errors="replace") as source:
        first = json.loads(source.readline())
    if first.get("type") != "session_meta":
        raise ValueError("no Codex session metadata on the first line")
    return first["payload"]


def load_codex_chat(path, root):
    metadata = codex_metadata(path)
    if is_codex_subagent(metadata) or not within(metadata["cwd"], root):
        return None
    chat = Chat("codex", metadata["id"], path)
    for record in records(chat):
        payload = record.get("payload") or {}
        if record.get("type") != "response_item" or payload.get("type") != "message":
            continue
        if payload.get("role") not in ("user", "assistant"):
            continue
        blocks = text_blocks(payload["content"], ("input_text", "output_text"))
        chat.add(payload["role"], record["timestamp"],
                 "\n".join(text for text in blocks if not text.lstrip().startswith(CODEX_INJECTED)))
    return chat


def claude_paths(home, root):
    folder_prefix = re.sub(r"[^A-Za-z0-9]", "-", str(root))
    return sorted((home / "projects").glob(f"{folder_prefix}*/*.jsonl"))


def codex_paths(home):
    return sorted(path for folder in ("sessions", "archived_sessions") for path in (home / folder).rglob("*.jsonl"))


def load_chats(root, claude_home, codex_home, since, excluded):
    chats, gaps, source_bytes = [], [], 0
    sources = (("Claude Code", claude_home / "projects", claude_paths(claude_home, root), load_claude_chat),
               ("Codex", codex_home / "sessions", codex_paths(codex_home), load_codex_chat))
    for label, folder, paths, load in sources:
        if not folder.is_dir():
            gaps.append(f"No {label} history folder at {folder}")
        for path in paths:
            try:
                status = path.stat()
                if since and datetime.fromtimestamp(status.st_mtime, timezone.utc) < since:
                    continue
                chat = load(path, root)
            except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
                gaps.append(f"Cannot read {label} chat {path}: {type(error).__name__}: {error}")
                continue
            if chat is None or chat.identifier in excluded:
                continue
            source_bytes += status.st_size
            if chat.unreadable_lines:
                gaps.append(f"{chat.unreadable_lines} unreadable line(s) in {label} chat {path}")
            if chat.messages:
                chats.append(chat)
    return sorted(chats, key=lambda chat: chat.messages[0].time), gaps, source_bytes
