---
name: new-tool-onboarding
description: Standard operating procedure for onboarding a new CLI or GUI tool into the system and integrating its configuration into dotfiles.
tags:
  - workflow
  - onboarding
---

# Purpose

Ensure that whenever a new application is adopted, its installation, configuration directory, external symlink, shell environment, and Git tracking are established correctly without steps being missed.

# Trigger Conditions

Use this workflow when:
- The user decides to adopt a new terminal or desktop tool and wants it permanently managed in dotfiles.

# Skills Orchestrated

- [[brew-manager]] - Installs the package cleanly.
- [[symlink-deployer]] - Establishes the symlink from `dotfiles` to `~/.config/`.
- [[zsh-architect]] - Adds aliases, completion, or `$PATH` variables.
- [[commit-curator]] - Commits the new setup to Git.

# Pipeline Stages

1. **Installation:** Install the tool via `brew install <package>` or `brew install --cask <app>`.
2. **Directory Creation:** Create `~/dotfiles/<app>/` and place the initial config file inside it.
3. **Symlink Linking:** Create the symbolic link using `ln -s ~/dotfiles/<app> ~/.config/<app>`.
4. **Shell Integration:** If an alias or environment variable is needed, update `~/dotfiles/zshrc/.zshrc`.
5. **Registry Update:** Add the tool to the table in [[dotfiles-map]].
6. **Commit:** Commit all new files using [[commit-curator]].
