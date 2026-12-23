# dotfiles

Personal macOS configuration and reusable terminal tools. Read [AGENTS.md](AGENTS.md) for repository navigation and working conventions.

Deployment is defined in [the skill’s link registry](.agents/skills/dotfiles/assets/links.json). Run commands from the checkout root using Python 3.9 or later on POSIX.

```sh
python3 scripts/install.py check
python3 scripts/install.py plan
python3 scripts/install.py apply
```

Use `--tool <name>` to select a tool, or `--home <temporary-directory>` to test deployment in isolation. Correct links are preserved. Existing real files, directories, and links outside this checkout are conflicts to resolve before applying. The command does not restart applications.

The `claude-skills` entry links every skill folder in `agents/skills/`. After adding, renaming, or deleting a global skill, run `python3 scripts/install.py apply --tool claude-skills`. This also removes dead links to deleted skills and leaves skills from other sources in place.

## Machine setup

Run these commands from a cloned checkout. Bootstrap resolves its supporting files from its own location, so it also works when called from another directory.

```sh
bash scripts/bootstrap.sh
bash scripts/bootstrap.sh --apply
```

The default runs package checks, previews links, and reports readiness. `--apply` installs declared packages, applies links, and verifies the result. A failed modifying stage stops subsequent stages. Fix the reported issue and rerun the same command.

Select one stage with `--stage packages`, `--stage links`, or `--stage verify`. Use `--home /existing/directory` to select a different destination for link and home-path checks. Package installation always affects the current Mac. Verification checks executables on the current PATH.

| File | Responsibility |
| --- | --- |
| `scripts/bootstrap.sh` | Coordinates setup stages and checks prerequisites. |
| `scripts/Brewfile` | Declares the curated package and font baseline. |
| `scripts/packages.sh` | Checks, installs, or explicitly upgrades declared packages. |
| `scripts/install.py` | Checks, previews, and applies generated symlink definitions. |
| `scripts/verify.py` | Reports link state, dependencies, helper artifacts, and manual setup steps as JSON. |

```sh
bash scripts/packages.sh check
bash scripts/packages.sh install
bash scripts/packages.sh upgrade
python3 scripts/verify.py
```

Package installation uses `--no-upgrade`. Upgrades are explicit and Homebrew versions remain rolling. Package commands disable Homebrew auto-update. The Brewfile uses the current upstream Skhd tap, `asmvik/formulae`, and Sketchybar’s `felixkratz/formulae` tap. Homebrew may require a trust decision before evaluating a third-party formula. Review the indicated formula and follow Homebrew’s guidance when that occurs. [Homebrew Bundle](https://docs.brew.sh/Brew-Bundle-and-Brewfile), [Skhd installation](https://github.com/asmvik/skhd#install)

Übersicht, Fastfetch, and aha are included in the default package baseline and installed by the package stage. The baseline includes Bob as the existing Neovim version manager. Packages in the Brewfile reflect configuration dependencies and selected installed fonts and applications.

The initial read-only check on this Mac reported Homebrew Python as missing because `python3` currently comes from Apple’s developer tools. It also reported `asmvik/formulae/skhd` as missing because the installed Skhd receipt names the earlier `koekeishiya/formulae` tap. Review that package provenance before applying the package stage on this existing machine. The manifest uses the current upstream installation path for a new Mac.

### Manual setup

- Install Homebrew using its [official instructions](https://brew.sh/) when missing. Bootstrap’s package stage can then install Python before running the Python commands. Those commands require Python 3.9 or later.
- Select the intended Neovim version through Bob. The inspected machine used v0.11.6. Starting Neovim can download its plugin manager and initialize plugins.
- Set up the intended Yabai version separately. The inspected machine uses `~/.local/bin/yabai`. Review the absolute executable paths and elevated scripting-addition commands in `wm/yabai/yabairc` before activation.
- Set up Oh My Zsh and its custom autosuggestions and syntax-highlighting plugins. Review the absolute paths and optional Google Cloud, secrets, and other integrations in `shell/zsh/.zshrc` for the new machine.
- Install a compatible Sketchybar Lua module at `~/.local/share/sketchybar_lua/sketchybar.so` and ensure `lunajson` is available to that Lua runtime. Inspect the helper makefiles before building. Loading the bar configuration invokes helper compilation.
- Install the desired TeX distribution when using `apps/latex/.latexmkrc`. Verification checks for `latexmk`.
- Select Obsidian and Übersicht configuration paths in their application settings. Review widget helper paths before enabling Übersicht.
- Grant required macOS permissions and enable the intended services after checking their configuration.

Verification uses `pass`, `fail`, `warn`, and `manual` statuses. Exit `0` means automated checks passed, `1` means an automated check failed, and `2` means an execution or input error. Warnings and manual items still need review. Use `--skip-packages` for verification that omits the Homebrew check. Verification inspects files and executable availability without loading application configuration.

## Registered links

<!-- links-table:start -->
| Tool | Repository source | Destination |
| --- | --- | --- |
| kitty | `terminal/kitty` | `~/.config/kitty` |
| nvim | `terminal/nvim` | `~/.config/nvim` |
| tmux | `terminal/tmux/.tmux.conf` | `~/.tmux.conf` |
| zsh | `shell/zsh/.zshrc` | `~/.zshrc` |
| yabai | `wm/yabai` | `~/.config/yabai` |
| skhd | `wm/skhd` | `~/.config/skhd` |
| sketchybar | `wm/sketchybar` | `~/.config/sketchybar` |
| hammerspoon | `wm/hammerspoon` | `~/.hammerspoon` |
| yazi | `apps/yazi` | `~/.config/yazi` |
| lazygit | `apps/lazygit/config.yml` | `~/Library/Application Support/lazygit/config.yml` |
| latex | `apps/latex/.latexmkrc` | `~/.latexmkrc` |
| agents-skills | `agents/skills` | `~/.agents/skills` |
| global-agents | `agents/GLOB_AGENTS.md` | `~/.agents/AGENTS.md` |
| codex-global-agents | `agents/GLOB_AGENTS.md` | `~/.codex/AGENTS.md` |
| claude-global-agents | `agents/GLOB_AGENTS.md` | `~/.claude/CLAUDE.md` |
| claude-skills | `agents/skills/*` | `~/.claude/skills/*` |
| opencode-global-agents | `agents/GLOB_AGENTS.md` | `~/.config/opencode/AGENTS.md` |
| dsh-global-agents | `agents/GLOB_AGENTS.md` | `~/.dsh/AGENTS.md` |
| antigravity-global-agents | `agents/GLOB_AGENTS.md` | `~/.gemini/GEMINI.md` |
| bin | `bin` | `~/bin` |
| fastfetch | `apps/fastfetch/config.jsonc` | `~/.config/fastfetch/config.jsonc` |

<!-- links-table:end -->

The standalone installer embeds the skill’s deployment engine and registry. After editing either source, run `python3 .agents/skills/dotfiles/scripts/symlinks.py generate` to regenerate the installer and this table. Add `--check` to verify that both generated outputs are current. For ongoing maintenance through the skill, use `python3 .agents/skills/dotfiles/scripts/symlinks.py` with the same operations and options.

Obsidian and Übersicht use configuration directories selected in their application settings and require no symlinks. Their repository sources are `apps/obsidian/` and `wm/ubersicht/`, recorded in the registry’s `app_managed` section.

Repository-specific procedures are available through the local `dotfiles` and `desktop` skill routers under `.agents/skills/`. The `.claude/skills` link exposes the same folder to Claude Code.

## Historical installation note

This records a past Yabai workaround. Check the current executable and installation method before reusing it.

Feburary 28, 2026 -- There have been some issues regarding yabai-v7.1.17 set up (specifically workspace navigation commands) on macOS Taheo 26.3. The issue was resolved when yabai was downgraded to yabai-v7.1.16.

```zsh
# yabai downgrade

mkdir -p $(brew --repository)/Library/Taps/local/homebrew-yabai/Formula

curl https://raw.githubusercontent.com/asmvik/homebrew-formulae/c9fc60dcb9746ae35a08e1fa8e6eaa2f604a3b92/yabai.rb \\n  -o $(brew --repository)/Library/Taps/local/homebrew-yabai/Formula/yabai.rb
```

