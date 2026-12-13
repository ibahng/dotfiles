# Shell configuration and prompt snippets

## Navigation

- [zsh/.zshrc](zsh/.zshrc) is the shell startup entrypoint. Inspect its source statements and PATH changes for startup issues.
- [prompts/](prompts/) holds the snippets consumed by [bin/prompt](../bin/prompt).

## Standards

- Inspect sourced paths against the current layout before editing shell startup. Check a proposed path without reading or exposing secret values.
- Keep local secret files untracked. Preserve completion and alias behavior when changing functions or command discovery.
- Check for alias collisions before adding shell functions; the startup file already has an explicit unalias loop for navigation functions.
- Run zsh -n shell/zsh/.zshrc from the repository root for syntax validation. Test startup in a separate shell when needed, accounting for commands that startup executes.
