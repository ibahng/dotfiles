# Sketchybar configuration

## Navigation

- [sketchybarrc](sketchybarrc) loads the helper setup and main configuration.
- [init.lua](init.lua) batches bar configuration and starts the Lua event loop.
- [bar.lua](bar.lua) configures the bar itself.
- [default.lua](default.lua) defines default item properties.
- [settings.lua](settings.lua) centralizes configuration and widget visibility settings.
- [colors.lua](colors.lua) defines the shared palette.
- [icons.lua](icons.lua) defines shared icons.
- [items/](items/) contains bar items and the widget registration list in items/widgets/init.lua.
- [helpers/](helpers/) contains supporting Lua modules, compiled event providers, menu helpers, and build files.
- [scripts/](scripts/) contains external commands invoked by bar components.
- [utils/](utils/) contains shared file, table, and location utilities.

## Standards

- Add widgets under items/widgets/ and register them in items/widgets/init.lua. Check settings.hide_widgets and the surrounding item’s event subscriptions when changing visibility or updates.
- Reuse the shared settings, colors, icons, and defaults. Match neighboring modules when defining items and callbacks.
- Keep event names and payload handling consistent between Lua subscribers and the helper that emits each event.
- Run `luac -p <changed-file>` for Lua syntax checks. Inspect helper makefiles before building because loading sketchybarrc invokes compilation through helpers/init.lua.
- After an authorized reload, verify the affected item’s displayed state and event updates in Sketchybar. Syntax checks alone do not exercise the application APIs.
