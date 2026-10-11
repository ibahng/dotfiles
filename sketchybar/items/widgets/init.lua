local settings = require("settings")
local tbl = require("utils.tbl")

local widgets = {
    "weather",
    -- "settings",
    -- "clipboard",
    "battery",
    -- "volume",
    "wifi",
    "ram",
    "cpu",
    "world_clock",
    "agent",
    -- "rss",
    -- "stocks"
}

for _, widget in ipairs(widgets) do
    if tbl.get_index_by_value(settings.hide_widgets, widget) == -1 then
        require("items.widgets." .. widget)
    end
end
