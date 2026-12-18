# Application configuration

## Navigation

- [fastfetch/config.jsonc](fastfetch/config.jsonc) configures system information output used by the Übersicht widget.
- [latex/](latex/) contains .latexmkrc.
- [lazygit/config.yml](lazygit/config.yml) configures Lazygit.
- [obsidian/](obsidian/) contains Vim-related editor configuration.
- [yazi/](yazi/) contains the file manager settings, keymaps, and theme.

## Standards

- Inspect the specific application entrypoint and preserve its existing configuration format.
- Confirm the destination an application actually reads before changing deployment. Application configuration may live under `~/.config`, the home directory, or `~/Library/Application Support`.
- Check the edited configuration in the relevant application. Treat runtime and plugin behavior as application-specific.
