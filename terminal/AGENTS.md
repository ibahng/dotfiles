# Terminal and editor configuration

## Navigation

- [kitty/kitty.conf](kitty/kitty.conf) is the terminal configuration.
- [tmux/.tmux.conf](tmux/.tmux.conf) is the multiplexer configuration.
- [nvim/init.lua](nvim/init.lua) loads the Lua configuration under nvim/lua/main/, including core settings, plugins, and language tooling.

- [nvim/AGENTS.md](nvim/AGENTS.md) — Owns Neovim startup, core settings, plugin specifications, and language tooling.

## Standards

- Follow the affected tool's existing module and configuration layout. Inspect loaded modules before changing an entrypoint.
- Neovim core keymaps live in nvim/lua/main/core/keymaps.lua. Treat plugin synchronization as a package change when choosing startup checks.
- Check ~/.config/kitty, ~/.config/nvim, and ~/.tmux.conf for their current deployment targets before changing links.
- Verify behavior in the affected tool or a separate test session. Loading Neovim can trigger plugin setup, and reloading Tmux can alter running sessions.
