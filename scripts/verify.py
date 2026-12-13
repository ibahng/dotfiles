#!/usr/bin/env python3
"""Report deployment readiness without loading configuration or starting services."""

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--home", type=Path, default=Path.home(), help="home whose configuration paths are checked")
    parser.add_argument("--skip-packages", action="store_true", help="omit the Homebrew manifest check")
    args = parser.parse_args()
    root = Path(__file__).resolve().parent.parent
    home = args.home.expanduser().resolve()
    checks = []

    def record(name, status, detail):
        checks.append({"name": name, "status": status, "detail": detail})

    try:
        if not home.is_dir():
            raise ValueError("The destination home must exist")
        result = subprocess.run(
            [sys.executable, str(root / "scripts/install.py"), "check", "--home", str(home)],
            capture_output=True, text=True, timeout=30,
        )
        if result.returncode not in (0, 1):
            raise ValueError(result.stderr.strip() or "Installer check failed")
        deployment = json.loads(result.stdout)
        for link in deployment["links"]:
            record("link:" + link["name"], "pass" if link["status"] == "correct" else "fail",
                   f"{link['destination']}: {link['status']}")
        if not args.skip_packages:
            result = subprocess.run(
                ["/bin/bash", str(root / "scripts/packages.sh"), "check"],
                capture_output=True, text=True, timeout=120,
            )
            record("packages", "pass" if result.returncode == 0 else "fail",
                   (result.stdout + result.stderr).strip())
        for executable in ["python3", "bob", "nvim", "tmux", "yazi", "lazygit", "rg", "jq", "zoxide", "yabai", "skhd", "sketchybar", "lua", "luarocks"]:
            path = shutil.which(executable)
            record("executable:" + executable, "pass" if path else "fail", path or "Missing from PATH")
        required_paths = {
            "Oh My Zsh": home / ".oh-my-zsh/oh-my-zsh.sh",
            "Zsh autosuggestions": home / ".oh-my-zsh/custom/plugins/zsh-autosuggestions/zsh-autosuggestions.zsh",
            "Zsh syntax highlighting": home / ".oh-my-zsh/custom/plugins/zsh-syntax-highlighting/zsh-syntax-highlighting.zsh",
            "Sketchybar Lua module": home / ".local/share/sketchybar_lua/sketchybar.so",
            "CPU event provider": root / "wm/sketchybar/helpers/event_providers/cpu_load/bin/cpu_load",
            "Network event provider": root / "wm/sketchybar/helpers/event_providers/network_load/bin/network_load",
            "Menu helper": root / "wm/sketchybar/helpers/menus/bin/menus",
        }
        for name, path in required_paths.items():
            record(name, "pass" if path.is_file() else "warn", str(path))
        record("Sketchybar Lua compatibility", "manual", "Confirm the installed Lua module and lunajson match the Lua runtime before building helpers or reloading Sketchybar.")
        record("Neovim version", "manual", "Use Bob to select the intended Neovim version before launching the configuration. This Mac previously used v0.11.6.")
        record("Yabai setup", "manual", "Review the separately installed Yabai version and absolute scripting-addition paths in wm/yabai/yabairc before service activation.")
        record("TeX", "pass" if shutil.which("latexmk") else "manual", "The latex configuration requires a separate TeX distribution providing latexmk.")
        record("Machine-specific shell paths", "manual", "Review absolute paths and optional integrations in shell/zsh/.zshrc for the destination machine.")
        record("macOS permissions and services", "manual", "Verify Accessibility and Automation permissions and enable intended services interactively after reviewing configuration.")
        for app in deployment["app_managed"]:
            record(app["name"], "manual", app["reason"] + " Source: " + str(root / app["source"]))
        for executable in ["fastfetch", "aha"]:
            path = shutil.which(executable)
            record("executable:" + executable, "pass" if path else "fail", path or "Missing from PATH")
        print(json.dumps({"root": str(root), "home": str(home), "checks": checks}, indent=2))
        return 1 if any(check["status"] == "fail" for check in checks) else 0
    except (OSError, ValueError, KeyError, subprocess.TimeoutExpired) as error:
        print(f"Verification error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
