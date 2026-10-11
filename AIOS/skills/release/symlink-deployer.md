---
name: symlink-deployer
description: Deploys and bootstraps all symbolic links from ~/dotfiles to their canonical locations (~, ~/.config, ~/Library/Application Support) on a fresh or updated system.
tags:
  - utilities
  - release
---

# Purpose

Provide an idempotent, automated mechanism to link configurations from `~/dotfiles` into the active macOS user environment, enabling 1-click machine setup or repair.

# Trigger Conditions

Use this skill when:
- Setting up a new Mac from this dotfiles repository.
- A user reports that a newly added tool is not reading its configuration.
- Repairing missing symlinks detected by [[symlink-auditor]].

# Procedure

### Step 1: Ensure Target Parent Directories Exist
```zsh
mkdir -p ~/.config
mkdir -p "$HOME/Library/Application Support"
mkdir -p ~/.gemini/config
```

### Step 2: Deploy Symlinks Idempotently
For each component in [[dotfiles-map]]:
```zsh
# Flags: -s (symbolic), -f (force/overwrite existing link), -n (treat symlink to directory as file)
ln -sfn ~/dotfiles/kitty/kitty.conf ~/.config/kitty/kitty.conf
ln -sfn ~/dotfiles/lazygit/config.yml "$HOME/Library/Application Support/lazygit/config.yml"
ln -sfn ~/dotfiles/nvim ~/.config/nvim
ln -sfn ~/dotfiles/yabai ~/.config/yabai
ln -sfn ~/dotfiles/skhd ~/.config/skhd
ln -sfn ~/dotfiles/zshrc/.zshrc ~/.zshrc
ln -sfn ~/dotfiles/hammerspoon/.hammerspoon ~/.hammerspoon
ln -sfn ~/dotfiles/sketchybar ~/.config/sketchybar
ln -sfn ~/dotfiles/fastfetch ~/.config/fastfetch
ln -sfn ~/dotfiles/yazi ~/.config/yazi
ln -sfn ~/dotfiles/sc-im ~/.config/sc-im
ln -sfn ~/dotfiles/tmux/.tmux.conf ~/.tmux.conf
ln -sfn ~/dotfiles/latexmkrc/.latexmkrc ~/.latexmkrc
ln -sfn ~/dotfiles/gemini/config/hooks.json ~/.gemini/config/hooks.json
```

### Step 3: Verification
Verify each symlink points to a readable file:
```zsh
find ~/.config ~ -maxdepth 2 -type l ! -exec test -e {} \; -print
```
