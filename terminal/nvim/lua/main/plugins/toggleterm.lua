-- TOGGLETERM - terminal within nvim
return {
  "akinsho/toggleterm.nvim",
  opts = {
    size = 50,
    direction = "float",
    float_opts = {
      border = "curved",
      width = function()
        return math.ceil(vim.o.columns * 0.97)
      end,
      height = function()
        return math.ceil(vim.o.lines * 0.85)
      end,
    },
  },
  config = function(_, opts)
    require("toggleterm").setup(opts)

    -- Forward OSC 9 desktop notifications to the host terminal.
    vim.api.nvim_create_autocmd("TermRequest", {
      group = vim.api.nvim_create_augroup("TerminalNotifications", { clear = true }),
      callback = function(ev)
        local sequence = ev.data.sequence
        if sequence:match("^\027%]9;") then
          io.stderr:write(sequence .. "\027\\")
          io.stderr:flush()
        end
      end,
    })

    -- Support floating window footer (bottom-left indicator)
    local ui = require("toggleterm.ui")
    local orig_get_float_config = ui._get_float_config
    ui._get_float_config = function(term, opening)
      local config = orig_get_float_config(term, opening)
      if term.footer then
        config.footer = term.footer
        config.footer_pos = term.footer_pos or "left"
      end
      return config
    end

    -- Define highlight groups for active and inactive terminal tabs
    local function set_tab_highlights()
      vim.api.nvim_set_hl(0, "ToggleTermTabActive", { fg = "#DCA561", bold = true })
      vim.api.nvim_set_hl(0, "ToggleTermTabInactive", { fg = "#DCD7BA" })
    end
    set_tab_highlights()

    vim.api.nvim_create_autocmd("ColorScheme", {
      group = vim.api.nvim_create_augroup("ToggleTermTabHighlights", { clear = true }),
      callback = set_tab_highlights,
    })

    -- Helper to build bottom-left tabs indicator: [4] [5] [6] [7] [8] [9] [0]
    local terminal_keys = { "4", "5", "6", "7", "8", "9", "0" }

    local function make_terminal_indicator(active_key)
      local chunks = {}
      for _, k in ipairs(terminal_keys) do
        local is_active = (k == active_key)
        local hl = is_active and "ToggleTermTabActive" or "ToggleTermTabInactive"
        table.insert(chunks, { string.format(" [%s] ", k), hl })
      end
      return chunks
    end

    -- Create seven floating terminals (global so keymaps.lua can access them)
    local Terminal = require("toggleterm.terminal").Terminal

    _G.term_4 = Terminal:new({
      direction = "float",
      footer = make_terminal_indicator("4"),
      footer_pos = "left",
      float_opts = {
        border = "curved",
      },
      hidden = true,
    })

    _G.term_5 = Terminal:new({
      direction = "float",
      footer = make_terminal_indicator("5"),
      footer_pos = "left",
      float_opts = {
        border = "curved",
      },
      hidden = true,
    })

    _G.term_6 = Terminal:new({
      direction = "float",
      footer = make_terminal_indicator("6"),
      footer_pos = "left",
      float_opts = {
        border = "curved",
      },
      hidden = true,
    })

    _G.term_7 = Terminal:new({
      direction = "float",
      footer = make_terminal_indicator("7"),
      footer_pos = "left",
      float_opts = {
        border = "curved",
      },
      hidden = true,
    })

    _G.term_8 = Terminal:new({
      direction = "float",
      footer = make_terminal_indicator("8"),
      footer_pos = "left",
      float_opts = {
        border = "curved",
      },
      hidden = true,
    })

    _G.term_9 = Terminal:new({
      direction = "float",
      footer = make_terminal_indicator("9"),
      footer_pos = "left",
      float_opts = {
        border = "curved",
      },
      hidden = true,
    })

    _G.term_0 = Terminal:new({
      direction = "float",
      footer = make_terminal_indicator("0"),
      footer_pos = "left",
      float_opts = {
        border = "curved",
      },
      hidden = true,
    })

    -- Backward compatibility aliases
    _G.term1 = _G.term_7
    _G.term2 = _G.term_8
    _G.term3 = _G.term_9
    _G.term4 = _G.term_0
  end,
}
