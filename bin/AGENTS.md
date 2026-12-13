# Daily command-line tools

## Navigation

- [prompt](prompt) reads snippets from [shell/prompts/](../shell/prompts/) and supports listing, printing, and clipboard copying.
- [prun](prun) runs a Python script through uv and writes adjacent stdout and stderr files.

## Standards

- Keep commands executable and preserve their argument, output, and exit-status behavior when revising them.
- Quote paths and forwarded arguments. Test using paths and arguments containing spaces when changing command execution.
- Use bash -n on Bash scripts, then exercise affected behavior with temporary fixtures. Clipboard operations and prun output files have side effects.
