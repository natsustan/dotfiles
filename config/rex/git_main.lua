-- 快捷键在当前面板的仓库里执行 git checkout main && git pull。
-- 弹出一个小浮层显示过程：成功后自动关闭，失败则保留，按回车关闭。
local KEY = "shift+cmd+m"
local TERM = "com.superlogical.terminal"
local SCRIPT = [[
if git checkout main && git pull; then
  sleep 1
else
  printf '\n失败，按回车关闭 '
  read -r _
fi
]]

local function must(res, err)
  if err ~= nil then error(err, 0) end
  return res
end

rex.action{
  name = "git_main",
  title = "Checkout main and pull",
  category = "Git",
  run = function(ctx)
    local p = must(rex.block.call(TERM, "process", { block_id = ctx.block_id }))
    must(rex.session.new_layer{
      bounds = { 0.2, 0.3, 0.6, 0.4 }, -- x, y, 宽, 高（占窗口的比例）
      focus = true,
      layout = rex.layout.block{
        flavor = TERM .. ".shell",
        label = "git main",
        options = {
          command = { "/bin/sh", "-c", SCRIPT },
          cwd = (p.foreground or {}).cwd or (p.child or {}).cwd,
        },
      },
    })
  end,
}

rex.bind(KEY, "git_main")
