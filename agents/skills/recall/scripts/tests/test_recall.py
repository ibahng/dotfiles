from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "recall.py"
NOW = datetime.now(timezone.utc)


def stamp(days_ago=0, minutes=0):
    return (NOW - timedelta(days=days_ago) + timedelta(minutes=minutes)).isoformat().replace("+00:00", "Z")


class Recall(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name).resolve()
        self.repo = self.base / "work.space/project"
        self.repo.mkdir(parents=True)
        self.git("init", "-q", "-b", "main")
        (self.base / "claude/projects").mkdir(parents=True)
        (self.base / "codex/sessions").mkdir(parents=True)

    def git(self, *arguments):
        environment = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
        subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test@example.com", "-C", str(self.repo), *arguments],
                       check=True, capture_output=True, env=environment)

    def commit(self, name, message):
        path = self.repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(message)
        self.git("add", "-A")
        self.git("commit", "-qm", message)

    def claude(self, identifier, *entries, cwd=None, extra=""):
        cwd = str(cwd or self.repo)
        folder = self.base / "claude/projects" / re.sub(r"[^A-Za-z0-9]", "-", cwd)
        folder.mkdir(exist_ok=True)
        lines = [json.dumps({"type": role, "cwd": cwd, "timestamp": time, "message": {"role": role, "content": content}, **flags})
                 for role, time, content, flags in entries]
        path = folder / f"{identifier}.jsonl"
        path.write_text("\n".join(lines) + "\n" + extra)
        return path

    def codex(self, identifier, *entries, **metadata):
        meta = {"id": identifier, "cwd": str(self.repo), "thread_source": "user", **metadata}
        lines = [{"type": "session_meta", "timestamp": stamp(), "payload": meta}]
        lines += [{"type": "response_item", "timestamp": time, "payload": {
            "type": "message", "role": role, "content": [{"type": "input_text" if role == "user" else "output_text", "text": text}]}}
            for role, time, text in entries]
        (self.base / f"codex/sessions/{identifier}.jsonl").write_text("\n".join(map(json.dumps, lines)))

    def run_recall(self, command, *arguments, code=0, current="current"):
        environment = {name: value for name, value in os.environ.items() if name not in ("CLAUDE_CODE_SESSION_ID", "CODEX_THREAD_ID")}
        if current:
            environment["CLAUDE_CODE_SESSION_ID"] = current
        result = subprocess.run([sys.executable, str(SCRIPT), command, "--repo", str(self.repo), "--claude-home",
                                 str(self.base / "claude"), "--codex-home", str(self.base / "codex"), *arguments],
                                capture_output=True, text=True, env=environment)
        self.assertEqual(result.returncode, code, result.stderr)
        return json.loads(result.stdout) if code == 0 else result.stderr

    def test_both_sources_keep_only_conversation(self):
        self.claude("one",
                    ("user", stamp(1), "<system-reminder>widget secret</system-reminder>Fix the account-management flow", {}),
                    ("user", stamp(1), "widget skill text", {"isMeta": True}),
                    ("user", stamp(1), "widget summary", {"isCompactSummary": True}),
                    ("user", stamp(1), "widget peer", {"origin": {"kind": "peer"}}),
                    ("user", stamp(1), [{"type": "tool_result", "content": "widget output"}], {}),
                    ("user", stamp(1), "<command-name>/plan</command-name><command-args>account management</command-args>", {}),
                    ("assistant", stamp(1), [{"type": "thinking", "thinking": "widget"}, {"type": "text", "text": "Done with it."}], {}),
                    ("user", stamp(1), "<command-name>/compact</command-name><command-args></command-args>", {}))
        self.codex("two", ("user", stamp(2), "# AGENTS.md widget"), ("developer", stamp(2), "widget"),
                   ("user", stamp(2), "Review Account Management"), ("assistant", stamp(2), "Reviewed."))
        report = self.run_recall("search", "--term", "account_management")
        self.assertEqual([chat["source"] for chat in report["chats"]], ["claude-code", "codex"])
        self.assertEqual([item["text"] for item in report["chats"][0]["excerpts"]],
                         ["Fix the account-management flow", "/plan account management"])
        self.assertEqual(report["chats"][0]["ending"]["text"], "Done with it.")
        self.assertEqual(self.run_recall("search", "--term", "widget")["chats"], [])

    def test_other_projects_current_chat_and_subagents_are_excluded(self):
        self.claude("current", ("user", stamp(), "topic now", {}))
        self.claude("neighbor", ("user", stamp(), "topic elsewhere", {}), cwd=f"{self.repo}-old")
        self.claude("nested", ("user", stamp(), "topic nested", {}), cwd=self.repo / "sub")
        self.codex("child", ("user", stamp(), "topic child"), parent_thread_id="parent")
        self.codex("outside", ("user", stamp(), "topic outside"), cwd="/elsewhere")
        report = self.run_recall("search", "--term", "topic")
        self.assertEqual([chat["chat"] for chat in report["chats"]], ["nested"])
        report = self.run_recall("search", "--term", "topic", current=None)
        self.assertTrue(any("current chat" in gap for gap in report["gaps"]))
        self.assertIn("found 0", self.run_recall("read", "--chat", "neighbor", code=2))

    def test_window_filters_messages_and_commits(self):
        self.claude("long", ("user", stamp(30), "topic early", {}), ("user", stamp(1), "topic late", {}))
        report = self.run_recall("search", "--term", "topic")
        self.assertEqual([item["text"] for item in report["chats"][0]["excerpts"]], ["topic late"])
        report = self.run_recall("search", "--term", "topic", "--all")
        self.assertEqual(len(report["chats"][0]["excerpts"]), 2)
        self.assertIsNone(report["since"])

    def test_budget_shares_space_and_reports_omissions(self):
        for name in ("a", "b"):
            self.claude(name, *(("user", stamp(1, minute), f"topic {name}{minute} " + "x" * 90, {}) for minute in range(20)))
        report = self.run_recall("search", "--term", "topic", "--budget", "450")
        self.assertEqual({chat["chat"] for chat in report["chats"]}, {"a", "b"})
        self.assertLessEqual(report["coverage"]["excerpt_characters"], 450)
        self.assertIn("of 40 matching messages", report["limits"][0])

    def test_forked_chat_repetition_is_shown_once(self):
        repeated = "topic " + "repeated " * 20
        self.codex("original", ("user", stamp(2), repeated))
        self.codex("fork", ("user", stamp(1), repeated), ("user", stamp(1), "topic continues"))
        report = self.run_recall("search", "--term", "topic")
        self.assertEqual({chat["chat"]: chat["match_count"] for chat in report["chats"]}, {"original": 1, "fork": 1})

    def test_damaged_and_unknown_files_are_reported(self):
        self.claude("damaged", ("user", stamp(), "topic", {}), extra="{broken\n")
        folder = self.claude("unknown").parent
        (folder / "unknown.jsonl").write_text('{"kind": "new format"}\n')
        (self.base / "codex/sessions/bad.jsonl").write_text('{"type": "other"}\n')
        report = self.run_recall("search", "--term", "topic")
        self.assertEqual(len(report["chats"]), 1)
        for expected in ("1 unreadable line(s)", "no recognizable Claude Code records", "no Codex session metadata"):
            self.assertTrue(any(expected in gap for gap in report["gaps"]), expected)

    def test_git_reports_matches_reverts_and_uncommitted_work(self):
        self.commit("skills/account-management/SKILL.md", "Add guide")
        self.commit("other.txt", "Unrelated")
        self.git("revert", "--no-edit", "HEAD~1")
        self.commit("skills/account-management/SKILL.md", "Restore guide")
        (self.repo / "skills/account-management/new file.md").write_text("draft")
        (self.repo / "loose.txt").write_text("draft")
        git = self.run_recall("search", "--term", "account management")["git"]
        self.assertEqual([commit["subject"] for commit in git["commits"]], ["Restore guide", 'Revert "Add guide"', "Add guide"])
        self.assertTrue(git["commits"][1]["reverts"].startswith(git["commits"][2]["commit"]))
        self.assertEqual([entry["path"] for entry in git["uncommitted"]], ["skills/account-management/new file.md"])
        self.assertEqual(git["uncommitted_elsewhere_count"], 1)

    def test_activity_without_topic_uses_requests(self):
        self.claude("one", ("user", stamp(), "Do it", {}), ("assistant", stamp(), "Did it", {}))
        report = self.run_recall("search")
        self.assertEqual([item["text"] for item in report["chats"][0]["excerpts"]], ["Do it"])
        self.assertEqual(report["git"]["commits"], [])

    def test_read_pages_through_one_chat(self):
        self.claude("abc-one", *(("user", stamp(20, number), f"part {number} " + "y" * 40, {}) for number in range(5)))
        first = self.run_recall("read", "--chat", "abc", "--budget", "110")
        self.assertEqual([message["message"] for message in first["messages"]], [1, 2])
        rest = self.run_recall("read", "--chat", "abc", "--start", str(first["next_start"]))
        self.assertEqual([message["message"] for message in rest["messages"]], [3, 4, 5])
        self.assertIsNone(rest["next_start"])
        self.assertIn("5 messages", self.run_recall("read", "--chat", "abc", "--start", "9", code=2))
        self.run_recall("search", "--days", "0", code=2)


if __name__ == "__main__":
    unittest.main()
