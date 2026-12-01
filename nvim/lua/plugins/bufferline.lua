return {
  'akinsho/bufferline.nvim',
  version = '*',
  dependencies = 'nvim-tree/nvim-web-devicons',

  config = function()
    local bufferline = require 'bufferline'
    bufferline.setup {}

    -- Drag and drop tabs. bufferline has no drag support, but pressing on a tab
    -- already selects it, so while dragging we keep moving the current buffer
    -- to the tab under the mouse.
    local function drag_tab()
      local mouse = vim.fn.getmousepos()
      if mouse.screenrow ~= 1 or mouse.winrow ~= 0 then return end -- winrow is 0 only on the tabline

      -- Each tab is wrapped in two `%<bufnr>@...handle_click@` markers; the width
      -- of everything before a marker is the tab's start or end column.
      local tabline, starts, ends = nvim_bufferline(), {}, {}
      for pos, id in tabline:gmatch '()%%(%d+)@[^@]*handle_click@' do
        id = tonumber(id)
        local col = vim.api.nvim_eval_statusline(tabline:sub(1, pos - 1), { use_tabline = true }).width
        if starts[id] then ends[id] = col else starts[id] = col end
      end

      local col, current = mouse.screencol - 1, vim.api.nvim_get_current_buf()
      local from, to, target
      for i, element in ipairs(bufferline.get_elements().elements) do
        local start = starts[element.id]
        if element.id == current then
          from = i
        elseif start and start <= col and col < ends[element.id] then
          to, target = i, element.id
        end
      end
      if not (from and to and ends[current]) then return end

      -- Only move once the pointer is where the dragged tab will land, otherwise
      -- a narrow tab dragged over a wide one flips back and forth.
      local width = ends[current] - starts[current]
      if to > from and col < ends[target] - width then return end
      if to < from and col >= starts[target] + width then return end

      -- move_to swaps two tabs, so walk one step at a time to get an insert.
      local step = to > from and 1 or -1
      for i = from, to - step, step do
        bufferline.move_to(i + step, i)
      end
    end

    for _, key in ipairs { '<LeftDrag>', '<LeftRelease>' } do
      vim.keymap.set('n', key, function()
        vim.schedule(drag_tab)
        return key -- keep the default mouse behaviour
      end, { expr = true, desc = 'Drag tab' })
    end
  end,
}
