-- Lite XL settings. Tern's come first; add your own at the end.
local core = require "core"
local config = require "core.config"
local style = require "core.style"

-- Colours follow the Tern theme, also when it changes while the editor is open.
local theme = os.getenv("HOME") .. "/.config/tern/current/lite-xl.lua"
local theme_time
local function follow_theme()
  local info = system.get_file_info(theme)
  if info and info.modified ~= theme_time then
    theme_time = info.modified
    local ok, err = pcall(dofile, theme)
    if not ok then
      core.error("Tern theme: %s", err)
    end
    core.redraw = true
  end
end
follow_theme()
core.add_thread(function()
  while true do
    follow_theme()
    coroutine.yield(2)
  end
end)

local fonts = "/usr/share/fonts/truetype/tern/"
style.font = renderer.font.load(fonts .. "TernSans-Regular.ttf", 14 * SCALE)
style.code_font = renderer.font.load(fonts .. "TernMono-Regular.ttf", 14 * SCALE)

config.line_limit = 100
