-- Prefer the project's Biome rules; preserve existing formatters elsewhere.
local function biome_or(fallback)
  return function(bufnr)
    if vim.fs.root(bufnr, { 'biome.json', 'biome.jsonc' }) then
      return { 'biome' }
    end
    return fallback
  end
end

return {
  'stevearc/conform.nvim',
  event = { 'BufWritePre' },
  cmd = { 'ConformInfo' },
  keys = {
    {
      '<leader>F',
      function()
        require('conform').format { async = true, lsp_format = 'fallback' }
      end,
      mode = '',
      desc = '[F]ormat buffer',
    },
  },
  opts = {
    notify_on_error = false,
    format_on_save = {
      timeout_ms = 1000,
      lsp_format = 'fallback',
    },
    formatters_by_ft = {
      lua = { 'stylua' },
      html = { 'htmlbeautifier' },
      json = biome_or { 'fixjson' },
      jsonc = biome_or {},
      javascript = biome_or { 'prettier' },
      javascriptreact = biome_or { 'prettier' },
      typescript = biome_or { 'prettier' },
      typescriptreact = biome_or { 'prettier' },
    },
    formatters = {
      prettier = {
        prepend_args = {
          '--tab-width',
          '2',
          '--no-semi',
          '--single-quote',
          '--no-bracket-spacing',
          '--print-width',
          '80',
          '--config-precedence',
          'prefer-file',
        },
      },
    },
  },
}
