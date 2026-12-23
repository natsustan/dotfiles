-- 快捷键开关 lazygit：在当前面板右侧分屏打开，目录跟随当前面板。
-- 按 q 关闭；或在同一标签页的任意面板里再按一次快捷键关闭。
local KEY = "shift+cmd+l"
local RATIO = 0.6 -- 原面板所占比例，lazygit 占剩下的 0.4
local BIN = os.getenv("HOME") .. "/.local/share/mise/installs/lazygit/latest/lazygit"
local TERM = "com.superlogical.terminal"

local function must(res, err)
  if err ~= nil then error(err, 0) end
  return res
end

rex.action{
  name = "lazygit",
  title = "Toggle lazygit",
  category = "Git",
  run = function(ctx)
    local blocks = must(rex.session.list_blocks{}).blocks or {}
    local window_id
    for _, b in ipairs(blocks) do
      if b.block_id == ctx.block_id then window_id = b.window_id end
    end

    -- 当前标签页里已有 lazygit：关闭
    for _, b in ipairs(blocks) do
      if window_id and b.window_id == window_id and b.label == "lazygit" then
        must(rex.call("block.close", { session_id = ctx.session_id, block_id = b.block_id }))
        return
      end
    end

    local p = must(rex.block.call(TERM, "process", { block_id = ctx.block_id }))
    must(rex.session.new_split{
      anchor_id = ctx.block_id,
      direction = "horizontal", -- 改成 "vertical" 则在下方打开
      side = "after",
      ratio = RATIO,
      focus = true,
      layout = rex.layout.block{
        flavor = TERM .. ".shell",
        label = "lazygit",
        options = { command = { BIN }, cwd = (p.foreground or {}).cwd or (p.child or {}).cwd },
      },
    })
  end,
}

rex.bind(KEY, "lazygit")
