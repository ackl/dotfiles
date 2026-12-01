return {
  'nvim-lualine/lualine.nvim',
  dependencies = {
    'nvim-tree/nvim-web-devicons',
  },
  opts = {
    options = {
      globalstatus = true, -- one bar for the whole window, not one per split
      component_separators = '│', -- thin divider inside a section
      section_separators = '', -- sections already differ by background colour
      ignore_focus = { 'CHADTree' }, -- bar keeps showing the last real file while the tree has focus
    },
    sections = {
      lualine_a = { 'mode' },
      lualine_b = {
        -- name of vim's working directory, the dir the filename path is relative to
        function() return ' ' .. vim.fn.fnamemodify(vim.fn.getcwd(), ':t') end,
        -- long branch names would push the filename off the bar
        { 'branch', fmt = function(name) return #name > 20 and name:sub(1, 19) .. '…' or name end },
        'diff',
        'diagnostics',
      },
      lualine_c = { { 'filename', path = 1 } }, -- path = 1: relative to cwd
      lualine_x = { 'lsp_status', 'encoding', 'fileformat', 'filetype' },
      lualine_y = { 'progress' },
      lualine_z = { 'location' },
    },
  },
}
