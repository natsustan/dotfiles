# dotfiles

My macOS Configuration Files

### homebrew 

```
cd ~/dotfiles/homebrew && brew bundle
```

### Rime

Rime, a powerful Chinese Input Method Engine.

#### Symlink

```
rm -rf ~/Library/Rime
ln -s ~/dotfiles/rime ~/Library
```

#### Tips

Use `control + ~` to adjust Traditional/Simplified Chinese.

### fish

```
ln -s ~/dotfiles/config/fish/config.fish ~/.config/fish/
```

### zsh

#### Symlink

```
ln -s ~/dotfiles/config/zsh/zshrc ~/.zshrc
chsh -s /bin/zsh
```

#### Commands

```bash
chmod +x ~/dotfiles/bin/<command>
```

`~/dotfiles/bin` is added to `PATH` by the zsh and fish configs, so commands do not need individual symlinks.
Shell functions that must modify the current shell, such as `ga` and `gd`, are sourced explicitly by the zsh config.

### hammerspoon

setting the location of configuration files

```
defaults write org.hammerspoon.Hammerspoon MJConfigFile "~/dotfiles/hammerspoon/init.lua"
```

<!-- ### Firefox


```
ln -s ~/dotfiles/firefox/chrome ~/Library/Application\ Support/Firefox/Profiles/xxx.default-release/
``` -->


### git

```
git config --global core.excludesfile ~/dotfiles/git/gitignore_global
```

### ghostty

```
ln -s ~/dotfiles/config/ghostty ~/.config/ghostty
ln -s ~/dotfiles/config/ghostty/config ~/Library/Application\ Support/com.mitchellh.ghostty/config
```

### Rex

```
ln -s ~/dotfiles/config/rex ~/.config/rex
```

### Cursor

```
ln -s ~/dotfiles/config/cursor/settings.json ~/Library/Application\ Support/Cursor/User/settings.json
```

### Zed

```
ln -s ~/dotfiles/config/zed/settings.json ~/.config/zed/settings.json
```

### Warp

```
mkdir -p ~/.warp
ln -s ~/dotfiles/config/warp/settings.toml ~/.warp/settings.toml
ln -s ~/dotfiles/config/warp/keybindings.yaml ~/.warp/keybindings.yaml
```

### Agents

```
mkdir -p ~/.config/amp ~/.pi/agent ~/.claude ~/.gemini/config ~/.codex

ln -sf ~/dotfiles/agents/AGENTS.md ~/.config/amp/AGENTS.md
ln -sf ~/dotfiles/agents/AGENTS.md ~/.pi/agent/AGENTS.md
ln -sf ~/dotfiles/agents/AGENTS.md ~/.claude/CLAUDE.md
ln -sf ~/dotfiles/agents/AGENTS.md ~/.gemini/config/AGENTS.md
ln -sf ~/dotfiles/agents/AGENTS.md ~/.codex/AGENTS.md
```

`bin/agent-build-guard.py` 是 Claude Code 和 agy 共用的 `PreToolUse` hook，拦截把 DerivedData 建在临时目录的 `xcodebuild` 和 `simctl shutdown all`。Claude Code 在 `~/.claude/settings.json` 里以 `Bash` 为 matcher 接入，agy 在 `~/.gemini/config/hooks.json` 里以 `run_command` 接入。

### Others

#### 使用 Touch ID 认证 sudo

```
sudo cp /etc/pam.d/sudo_local.template /etc/pam.d/sudo_local
sudo chmod +w /etc/pam.d/sudo_local
sudo vim /etc/pam.d/sudo_local
```
