local opts = { noremap = true, silent = true }
local keymap = vim.keymap.set
local wk = require("which-key")

keymap("", "<Space>", "<Nop>", opts)

-- QUALITY OF LIFE KEYBINDS =======================================================================
keymap("i", "jk", "<esc>", opts)                -- sets the shift from insert to normal mode as jk
keymap("v", "q", "<esc>", opts)                 -- sets the shift from visual to normal mode as q
keymap("n", "k", "gk", opts)                    -- allows for easier vertical navigation within wrapped lines
keymap("n", "j", "gj", opts)
keymap("n", "<c-d>", "<c-d>zz", opts)           -- centers the cursor while moving vertically in a buffer using ctrl d and ctrl u 
keymap("n", "<c-u>", "<c-u>zz", opts)
keymap("n", "<leader>w", ":set wrap!<cr>", opts)              -- toggles text wraping
keymap("v", ">", ">gv", opts)                   -- stays in visual mode highlight when < or >
keymap("v", "<", "<gv", opts)

-- BUFFER NAVIGATION ==============================================================================
keymap("n", "<leader>e", "<cmd>Neotree toggle<cr>", { noremap = true, silent = true, desc = 'Neotree Toggle' })         -- neotree toggle
keymap("n", "<leader>a", "<cmd>AerialToggle!<CR>", { noremap = true, silent = true, desc = 'Aerial Toggle' })         -- neotree toggle
keymap("n", "<c-h>", "<c-w>h", opts)                          -- moving cursor to window on the left
keymap("n", "<c-l>", "<c-w>l", opts)                          -- moving cursor to window on the right
keymap("n", "<c-j>", "<c-w>j", opts)                          -- moving cursor to window on the left
keymap("n", "<c-k>", "<c-w>k", opts)                          -- moving cursor to window on the right

-- TOGGLETERM TERMINALS ===========================================================================
keymap({ "n", "t" }, "<C-4>", function() _G.term_4:toggle() end, opts)
keymap({ "n", "t" }, "<C-5>", function() _G.term_5:toggle() end, opts)
keymap({ "n", "t" }, "<C-6>", function() _G.term_6:toggle() end, opts)
keymap({ "n", "t" }, "<C-7>", function() _G.term_7:toggle() end, opts)
keymap({ "n", "t" }, "<C-8>", function() _G.term_8:toggle() end, opts)
keymap({ "n", "t" }, "<C-9>", function() _G.term_9:toggle() end, opts)
keymap({ "n", "t" }, "<C-0>", function() _G.term_0:toggle() end, opts)

-- BUFFERLINE NAVIGATION AND REARRANGEMENT ========================================================
keymap("n", "<S-h>", "<cmd>BufferLineCyclePrev<CR>", opts)        -- moving between buffer tabs on top using shift h and l
keymap("n", "<S-l>", "<cmd>BufferLineCycleNext<CR>", opts)

-- PEEK MARKDOWN PREVIEW ==========================================================================

local function visual_cursors_with_delay()
  vim.cmd('silent! execute "normal! \\<Plug>(VM-Visual-Cursors)"')
  vim.cmd('sleep 200m')
  vim.cmd('silent! execute "normal! A"')
end

-- WHICH-KEY MAPPINGS =============================================================================
wk.add({
  -- BUFFERLINE NAVIGATION AND REARRANGEMENT ======================================================
  { "<leader>b", group = "BufferLine", remap = false },
  { "<leader>bl", "<cmd>BufferLineMoveNext<cr>", desc = "Move Right", remap = false },
  { "<leader>bh", "<cmd>BufferLineMovePrev<cr>", desc = "Move Left", remap = false },
  { "<leader>bq", "<cmd>bp!|bd#<cr>", desc = "Close Buffer", remap = false },

  -- TELESCOPE ====================================================================================
  { "<leader>f", group = "Telescope", remap = false },
  { "<leader>ff", "<cmd>Telescope find_files<cr>", desc = "File Search", remap = false },
  { "<leader>fg", "<cmd>Telescope live_grep<cr>", desc = "Text Search", remap = false },

  -- PEEK MARKDOWN =================================================================================
  { "<leader>p", group = "Peek Markdown", remap = false },
  { "<leader>po", "<cmd>PeekOpen<cr>", desc = "Open Preview", remap = false },
  { "<leader>pc", "<cmd>PeekClose<cr>", desc = "Close Preview", remap = false },

  -- IRON REPL (functional keymaps defined in iron.lua, descriptions for which-key below) ==========
  { "<leader>i", group = "IronREPL", remap = false },
  { "<leader>ir", desc = "Toggle REPL" },
  { "<leader>iR", desc = "Restart REPL" },
  { "<leader>is", group = "Send", remap = false },
  { "<leader>isc", desc = "Send Motion" },
  { "<leader>isf", desc = "Send File" },
  { "<leader>isp", desc = "Send Paragraph" },
  { "<leader>isu", desc = "Send Until Cursor" },
  { "<leader>ii", desc = "Interrupt" },
  { "<leader>iq", desc = "Exit" },
  { "<leader>ic", desc = "Clear" },

  -- VIMTEX LATEX =================================================================================
  { "<leader>l", group = "Vimtex", remap = false },
  { "<leader>ll", "<cmd>VimtexCompile<cr>", desc = "Compile", remap = false },
  { "<leader>li", "<cmd>VimtexInfo<cr>", desc = "Info", remap = false },
  { "<leader>lt", "<cmd>VimtexTocToggle<cr>", desc = "TOC Toggle", remap = false },
  { "<leader>la", "<cmd>VimtexReload<cr>", desc = "Reload", remap = false },
  { "<leader>lv", "<cmd>VimtexView<cr>", desc = "View", remap = false },

  -- AUTOSESSION ==================================================================================
  { "<leader>w", group = "AutoSession", remap = false },
  { "<leader>wr", "<cmd>AutoSession restore<cr>", desc = "Restore", remap = false },
  { "<leader>ws", "<cmd>AutoSession save<cr>", desc = "Save", remap = false },

  -- VISUAL MULTI =================================================================================
  { "<leader>m", group = "Visual Multi", remap = false },
  { "<leader>mn", "<Plug>(VM-Find-Under)", desc = "Find Word", remap = false, mode = { "n" } },
  { "<leader>ma", "<Plug>(VM-Select-All)<Tab>", desc = "Select All", remap = false, mode = { "n" } },
  { "<leader>mp", "<Plug>(VM-Add-Cursor-At-Pos)", desc = "Add Cursor At Pos", remap = false, mode = { "n" } },
  { "<leader>mv", visual_cursors_with_delay, desc = "Visual Cursors", remap = false, mode = { "v" } },
  { "<leader>mo", "<Plug>(VM-Toggle-Mappings)", desc = "Toggle Mappings", remap = false, mode = { "n" } },
})

-- CUSTOM SNIPPETS =================================================================================
keymap("v", "J", ":m '>+1<CR>gv=gv", opts)                    -- moves lines in visual mode
keymap("v", "K", ":m '<-2<CR>gv=gv", opts)

-- SECTION DIVIDERS =================================================================================
local function insert_section_divider()
  local line = vim.api.nvim_get_current_line()
  local cursor_col = vim.api.nvim_win_get_cursor(0)[2]
  local total_width = 100
  local suffix = " " .. string.rep("=", total_width - #line - 1)
  local new_line = line .. suffix
  vim.api.nvim_set_current_line(new_line)
end

vim.keymap.set('n', '<leader>=', insert_section_divider, opts)

local function insert_section_divider()
  local line = vim.api.nvim_get_current_line()
  local cursor_col = vim.api.nvim_win_get_cursor(0)[2]
  local total_width = 75
  local suffix = " " .. string.rep("-", total_width - #line - 1)
  local new_line = line .. suffix
  vim.api.nvim_set_current_line(new_line)
end

vim.keymap.set('n', '<leader>-', insert_section_divider, opts)

local function insert_section_divider()
  local line = vim.api.nvim_get_current_line()
  local cursor_col = vim.api.nvim_win_get_cursor(0)[2]
  local total_width = 50
  local suffix = " " .. string.rep(">", total_width - #line - 1)
  local new_line = line .. suffix
  vim.api.nvim_set_current_line(new_line)
end

vim.keymap.set('n', '<leader>.', insert_section_divider, opts)


-- NOTEPAD =========================================================================================
vim.keymap.set("n", "<leader>np", function()
  local notepad = vim.fn.getcwd() .. "/notepad.txt"
  if vim.fn.filereadable(notepad) == 1 then
    vim.cmd("edit " .. notepad)
  else
    vim.cmd("edit " .. notepad)
    vim.notify("Created new notepad.txt", vim.log.levels.INFO)
  end
end, { desc = "Open notepad.txt in current directory" })

-- WRAP RAISEBOX FUNCTION ==========================================================================
local function wrap_raisebox()
  local keys = vim.api.nvim_replace_termcodes('q', true, false, true)
  vim.api.nvim_feedkeys(keys, 'x', false)

  local start_line = vim.fn.line("'<")
  local end_line   = vim.fn.line("'>")

  local lines = vim.api.nvim_buf_get_lines(0, start_line - 1, end_line, false)

  -- detect existing indentation from the first selected line
  local base_indent = lines[1]:match("^%s*") or ""

  -- indent each selected line by 2 extra spaces (on top of base_indent)
  local indented = {}
  for _, l in ipairs(lines) do
    -- strip the base_indent first so we don't double it, then re-add + 2 spaces
    local stripped = l:sub(#base_indent + 1)
    table.insert(indented, base_indent .. "  " .. stripped)
  end

  local wrapped = {}
  table.insert(wrapped, base_indent .. "\\raisebox{}{")
  for _, l in ipairs(indented) do
    table.insert(wrapped, l)
  end
  table.insert(wrapped, base_indent .. "}")

  vim.api.nvim_buf_set_lines(0, start_line - 1, end_line, false, wrapped)

  vim.api.nvim_win_set_cursor(0, { start_line, #(base_indent .. "\\raisebox{") })
  vim.cmd('startinsert')
end

vim.api.nvim_create_autocmd("FileType", {
  pattern = "tex",
  callback = function()
    vim.keymap.set('v', '<leader>rb', wrap_raisebox, { buffer = true, desc = "Wrap selection in \\raisebox{}{}" })
  end,
})

-- WRAP CHEMNAME FUNCTION ==========================================================================
local function wrap_chemname()
  local keys = vim.api.nvim_replace_termcodes('q', true, false, true)
  vim.api.nvim_feedkeys(keys, 'x', false)
  local start_line = vim.fn.line("'<")
  local end_line   = vim.fn.line("'>")
  local lines = vim.api.nvim_buf_get_lines(0, start_line - 1, end_line, false)
  -- detect existing indentation from the first selected line
  local base_indent = lines[1]:match("^%s*") or ""
  -- indent each selected line by 2 extra spaces (on top of base_indent)
  local indented = {}
  for _, l in ipairs(lines) do
    -- strip the base_indent first so we don't double it, then re-add + 2 spaces
    local stripped = l:sub(#base_indent + 1)
    table.insert(indented, base_indent .. "  " .. stripped)
  end
  local wrapped = {}
  table.insert(wrapped, base_indent .. "\\chemname{")
  for _, l in ipairs(indented) do
    table.insert(wrapped, l)
  end
  table.insert(wrapped, base_indent .. "}{}")
  vim.api.nvim_buf_set_lines(0, start_line - 1, end_line, false, wrapped)
  local last_line = start_line + #wrapped - 1
  vim.api.nvim_win_set_cursor(0, { last_line, #(base_indent .. "}{") })
  vim.cmd('startinsert')
end

vim.api.nvim_create_autocmd("FileType", {
  pattern = "tex",
  callback = function()
    vim.keymap.set('v', '<leader>cn', wrap_chemname, { buffer = true, desc = "Wrap selection in \\chemname{}{}" })
  end,
})

-- INSERT EMPTY LINES ==============================================================================
local function insert_blank_lines()
  local start_line = vim.fn.line("'<")
  local end_line = vim.fn.line("'>")

  if start_line >= end_line then
    return -- need at least 2 lines to insert "between"
  end

  -- Grab the selected lines (0-indexed, end-exclusive for get_lines)
  local lines = vim.api.nvim_buf_get_lines(0, start_line - 1, end_line, false)

  -- Build a new table with a blank line inserted between each pair
  local new_lines = {}
  for idx, line in ipairs(lines) do
    table.insert(new_lines, line)
    if idx < #lines then
      table.insert(new_lines, '')
    end
  end

  -- Replace the original range in one shot
  vim.api.nvim_buf_set_lines(0, start_line - 1, end_line, false, new_lines)
end

vim.api.nvim_create_autocmd("FileType", {
  pattern = "tex",
  callback = function()
    vim.keymap.set('x', '<leader>el', insert_blank_lines, { buffer = true, desc = "Insert blank line between each selected line" })
  end,
})
