# Dotfiles

## Navigation

- This repository is the canonical source for personal macOS configuration and reusable command-line tools. Configurations are deployed to application paths through symlinks.
- Reusable skills live in agents/skills/ and are exposed through ~/.agents and per-skill links in ~/.claude/skills.
- Repository-specific skills live in .agents/skills/. The .claude/skills link exposes the same folder to Claude Code.
- [.agents/skills/dotfiles/](.agents/skills/dotfiles/SKILL.md) handles symlink deployment and tool onboarding for this checkout.
- [.agents/skills/desktop/](.agents/skills/desktop/SKILL.md) handles desktop service troubleshooting.

- [agents/AGENTS.md](agents/AGENTS.md) — Owns reusable skills and their supporting commands.

- [apps/AGENTS.md](apps/AGENTS.md) — Owns application configuration outside the shell, terminal, and window-management groups.

- [bin/AGENTS.md](bin/AGENTS.md) — Owns executable commands used in daily terminal work.

- [scripts/AGENTS.md](scripts/AGENTS.md) — Houses machine bootstrap, package setup, deployment, and verification entrypoints.

- [shell/AGENTS.md](shell/AGENTS.md) — Owns Zsh configuration and reusable prompt text.

- [terminal/AGENTS.md](terminal/AGENTS.md) — Owns Kitty, Neovim, and Tmux configuration.

- [wm/AGENTS.md](wm/AGENTS.md) — Owns window management, hotkey configuration, desktop automation, and status widgets.

## Standards

- Use the linked subsystem guidance below to locate configuration, tools, and checks for the task.
