# Neovim configuration

## Navigation

- [init.lua](init.lua) sets leaders and loads plugin setup, core configuration, and LSP behavior.
- [lua/main/core/](lua/main/core/) contains editor options and core keymaps.
- [lua/main/lazy.lua](lua/main/lazy.lua) bootstraps lazy.nvim and imports plugin specifications.
- [lua/main/plugins/](lua/main/plugins/) contains plugin specifications and their configuration.
- [lua/main/plugins/lsp/](lua/main/plugins/lsp/) configures language servers and Mason integration.
- [lua/main/lsp.lua](lua/main/lsp.lua) defines shared LSP attachment behavior and diagnostics.
- [after/](after/) contains late runtime configuration, including after/lsp/lua_ls.lua.
- [colors/](colors/) contains the local colorscheme.
- [lazy-lock.json](lazy-lock.json) records resolved plugin revisions.

## Standards

- Follow the main.* module layout and existing lazy.nvim specification format. Put a change in the module that owns the behavior.
- Keep general editor mappings in [lua/main/core/keymaps.lua](lua/main/core/keymaps.lua) and plugin-specific behavior with its plugin specification. Inspect shared LSP attachment mappings when changing language-tooling behavior.
- Coordinate server configuration, Mason setup, and after/lsp/ overrides when changing language tooling. Check which layer supplies the effective setting.
- Change lazy-lock.json as part of an intentional plugin revision update and review the resulting package changes.
- Run `luac -p <changed-file>` for Lua syntax checks. Use a separate Neovim session for runtime verification and account for lazy.nvim bootstrapping or plugin setup before launching it.
