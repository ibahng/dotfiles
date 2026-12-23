#!/usr/bin/env python3
"""Collect bounded, read-only desktop service evidence as JSON."""

import argparse
import json
import os
from pathlib import Path
import plistlib
import shutil
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
TOOLS = {
    "yabai": ("yabai", ["-m", "query", "--spaces"]),
    "skhd": ("skhd", None),
    "sketchybar": ("sketchybar", ["--query", "bar"]),
    "hammerspoon": ("Hammerspoon", None),
    "ubersicht": ("Übersicht", None),
}
OUTPUT_BYTES = 16384


def run(argv, timeout):
    """Avoid shell execution and bound captured output and command duration."""
    try:
        with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
            try:
                result = subprocess.run(argv, stdout=out, stderr=err, timeout=timeout)
                status, code = "completed", result.returncode
            except subprocess.TimeoutExpired:
                status, code = "timeout", None
            streams = {}
            for name, file in (("stdout", out), ("stderr", err)):
                file.seek(0)
                data = file.read(OUTPUT_BYTES + 1)
                streams[name] = data[:OUTPUT_BYTES].decode("utf-8", errors="replace")
                streams[name + "_truncated"] = len(data) > OUTPUT_BYTES
            return {"command": argv, "status": status, "returncode": code, **streams}
    except OSError as error:
        return {"command": argv, "status": "unavailable", "error": str(error)}


def log_tail(path):
    try:
        if not path.is_file():
            return {"path": str(path), "status": "unavailable"}
        with path.open("rb") as source:
            source.seek(0, 2)
            size = source.tell()
            source.seek(max(0, size - OUTPUT_BYTES))
            content = source.read(OUTPUT_BYTES)
        return {"path": str(path), "status": "read", "text": content.decode("utf-8", errors="replace"),
                "truncated": size > OUTPUT_BYTES}
    except OSError as error:
        return {"path": str(path), "status": "unavailable", "error": str(error)}


def service_records(tool, home, timeout):
    records = []
    gaps = []
    directories = [home / "Library/LaunchAgents", Path("/Library/LaunchAgents"), Path("/Library/LaunchDaemons")]
    for directory in directories:
        try:
            candidates = sorted(directory.glob("*.plist"))
            for path in candidates:
                # Inspect only matching registrations, not unrelated agent secrets.
                if tool.casefold() not in path.name.casefold():
                    continue
                if len(records) >= 12:
                    gaps.append("Service registration limit reached")
                    return records, gaps
                try:
                    if path.stat().st_size > 1024 * 1024:
                        raise ValueError("plist exceeds 1 MiB")
                    with path.open("rb") as source:
                        data = plistlib.load(source)
                    if not isinstance(data, dict):
                        raise ValueError("Expected a plist dictionary")
                    selected = {key: data[key] for key in ("Label", "Program", "ProgramArguments",
                                "RunAtLoad", "KeepAlive", "StandardOutPath", "StandardErrorPath") if key in data}
                    label = data.get("Label")
                    record = {"path": str(path), "settings": selected}
                    if isinstance(label, str) and label:
                        domain = "system" if directory.name == "LaunchDaemons" else f"gui/{os.getuid()}"
                        record["launchctl"] = run(["launchctl", "print", f"{domain}/{label}"], timeout)
                    logs = []
                    for key in ("StandardOutPath", "StandardErrorPath"):
                        value = data.get(key)
                        if isinstance(value, str) and Path(value).is_absolute() and value not in [item["path"] for item in logs]:
                            logs.append(log_tail(Path(value)))
                    record["logs"] = logs
                    records.append(record)
                except (OSError, ValueError, TypeError, OverflowError, plistlib.InvalidFileException) as error:
                    gaps.append(f"{path}: {error}")
        except OSError as error:
            gaps.append(f"{directory}: {error}")
    return records, gaps


def diagnose(tool, root, home, timeout):
    process_name, query = TOOLS[tool]
    binary_name = "hs" if tool == "hammerspoon" else tool
    executable = shutil.which(binary_name)
    process = run(["pgrep", "-x", process_name], timeout)
    pids = [pid for pid in process.get("stdout", "").split() if pid.isdigit()]
    processes = run(["ps", "-ww", "-p", ",".join(pids), "-o", "pid=,ppid=,command="], timeout) if pids else None
    records, gaps = service_records(tool, home, timeout)
    registry_name = tool
    links = run([sys.executable, str(root / ".agents/skills/dotfiles/scripts/symlinks.py"),
                 "check", "--root", str(root), "--home", str(home), "--tool", registry_name], timeout)
    result = {"tool": tool, "executable": executable, "process_lookup": process,
              "processes": processes, "registrations": records, "deployment": links, "gaps": gaps}
    if query and executable:
        result["query"] = run([executable, *query], timeout)
    else:
        result["query"] = {"status": "not_collected", "reason": "No supported CLI query selected or executable absent"}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[4])
    parser.add_argument("--home", type=Path, default=Path.home())
    parser.add_argument("--tool", action="append", choices=TOOLS, help="repeat to select components; default all")
    parser.add_argument("--timeout", type=float, default=5)
    args = parser.parse_args()
    if not 0 < args.timeout <= 60:
        parser.error("timeout must be greater than zero and at most 60 seconds")
    try:
        root = args.root.expanduser().resolve(strict=True)
        home = args.home.expanduser().resolve(strict=True)
        if not root.is_dir() or not home.is_dir():
            parser.error("root and home must be directories")
        reports = [diagnose(tool, root, home, args.timeout) for tool in dict.fromkeys(args.tool or TOOLS)]
        print(json.dumps({"root": str(root), "home": str(home), "services": reports,
                          "limits": "Registrations are matched by plist filename. App-internal logs and permissions require targeted inspection."},
                         indent=2, default=str))
        # Failures and absent services are diagnostic evidence, represented in JSON.
        return 0
    except (OSError, RuntimeError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    sys.exit(main())
