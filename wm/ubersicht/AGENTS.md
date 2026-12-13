# Übersicht widgets

## Navigation

- [fastfetch.jsx](fastfetch.jsx) renders system information from fastfetch output.
- [cpu-cores.widget/](cpu-cores.widget/) displays CPU usage and core information.
- [top-mem.widget/](top-mem.widget/) displays process resource information.
- [world-clock.widget/](world-clock.widget/) renders clocks for configured cities.
- [rss.widget/](rss.widget/) contains the feed widget and its fetching helper.
- [ticker.widget/](ticker.widget/) contains the market ticker and its data-fetching helper.
- [spotify.widget/](spotify.widget/) contains the playback widget and its track-query helper.

## Standards

- Keep each widget’s rendering and command helpers within its existing widget directory. Follow the affected file’s JSX or CoffeeScript conventions.
- Select this directory through Übersicht preferences when deploying it. Verify the selected path after moving the checkout or widget directory.
- Check command paths and required executables before testing. Some widgets contain absolute helper paths that need review when directories move.
- Test the affected widget individually through Übersicht and inspect its errors and displayed output. Review refresh intervals before enabling repeated commands.
