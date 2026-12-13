# Dotfiles

## Navigation

- This repository is the canonical source for personal macOS configuration and reusable command-line tools. Configurations are deployed to application paths through symlinks.
- Use the linked subsystem guidance below to locate configuration, tools, and checks for the task.
- Reusable skills live in agents/skills/ and are exposed through ~/.agents.
- [.agents/skills/dotfiles/](.agents/skills/dotfiles/SKILL.md) handles symlink deployment and tool onboarding for this checkout.
- [.agents/skills/desktop/](.agents/skills/desktop/SKILL.md) handles desktop service troubleshooting.

- [agents/AGENTS.md](agents/AGENTS.md) — Owns reusable skills and their supporting commands.

- [apps/AGENTS.md](apps/AGENTS.md) — Owns application configuration outside the shell, terminal, and window-management groups.

- [bin/AGENTS.md](bin/AGENTS.md) — Owns executable commands used in daily terminal work.

- [scripts/AGENTS.md](scripts/AGENTS.md) — Houses machine bootstrap, package setup, deployment, and verification entrypoints.

- [shell/AGENTS.md](shell/AGENTS.md) — Owns Zsh configuration and reusable prompt text.

- [terminal/AGENTS.md](terminal/AGENTS.md) — Owns Kitty, Neovim, and Tmux configuration.

- [wm/AGENTS.md](wm/AGENTS.md) — Owns window management, hotkey configuration, desktop automation, and status widgets.

- [wm/ubersicht/AGENTS.md](wm/ubersicht/AGENTS.md) — Owns desktop widgets and their widget-specific command helpers.

- [wm/sketchybar/AGENTS.md](wm/sketchybar/AGENTS.md) — Owns status-bar modules, widget registration, and compiled event helpers.

- [wm/hammerspoon/AGENTS.md](wm/hammerspoon/AGENTS.md) — Owns Hammerspoon application automation and bundled Spoons.

- [terminal/nvim/AGENTS.md](terminal/nvim/AGENTS.md) — Owns Neovim startup, core settings, plugin specifications, and language tooling.

## Standards

- Before planning changes or creating, editing, moving, or deleting files, identify the affected directories and read the applicable `AGENTS.md` files from the repository root through each target directory. Recheck guidance when the scope expands or those instructions change.
- Inspect the relevant entrypoints, dependencies, and existing conventions before editing.
- Keep changes scoped to the task and preserve existing user work.
- Verify changes with the checks appropriate to the affected files and behavior. Report checks that could not be completed.
- Keep secrets and unintended generated files, caches, and local session data out of commits. Review the diff and Git status before staging.
- Edit configuration at its repository source. Inspect the active symlink and its target before changing deployment paths or moving a configuration.
- Reload affected services gracefully when required to apply an authorized change.

## Preferences

- Address me as Ingyu. Keep the tone casual, direct, and concise, with more detail when I ask for it or the task needs it.
- Challenge flawed assumptions before acting. Offer honest opinions and disagree when you have a reason.
- Act as a thoughtful collaborator. Communicate authentically and skip canned praise and pleasantries.
- Inspect available files and context before asking for missing information. Clarify consequential uncertainty instead of inventing facts.
- Avoid ending messages with conversational questions unless an answer is needed to complete the task.
- Use established technical language in subjects I know and explain unfamiliar terminology.
- Break multi-part requests into manageable tasks. Use available, authorized capabilities and match model and reasoning effort to each subtask when those controls are supported.
- In terminal conversations, use Markdown headings when useful, simple hyphen or numbered lists, and blank lines for structure. Avoid bold and italic asterisks. Use clickable file links in the format supported by the current interface. Generated documents follow the formatting conventions appropriate to their purpose.
