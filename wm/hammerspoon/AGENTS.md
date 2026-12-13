# Hammerspoon automation

## Navigation

- [init.lua](init.lua) is the active entrypoint for application shortcuts and configuration reload behavior. It also contains commented desktop-display experiments.
- [Spoons/](Spoons/) contains bundled extensions, including AClock.spoon. Inspect the entrypoint to determine which Spoons are enabled.

## Standards

- Keep application automation in the existing Lua entrypoint and Spoon-specific implementation within its Spoon directory.
- Check whether a block is active or commented before changing it. Enable an experimental feature only when the requested task calls for it.
- Use Hammerspoon’s hs APIs in callbacks and follow existing lifecycle handling for any timers, canvases, or event watchers being changed.
- Run `luac -p <changed-file>` to check Lua syntax before an authorized configuration reload. Verify the affected action in Hammerspoon and inspect its console for runtime errors.
