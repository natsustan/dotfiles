# AGENTS.md

This file provides guidance to AI coding agents when working with this repository.

## Overview

macOS dotfiles for `natsustan/dotfiles`. Configs are deployed via manual symlinks from this repo to their expected system locations (see `Readme.md` for all symlink commands).

## Structure

- `config/` — XDG-style configs: `fish/`, `zsh/`, `tmux/`, `nvim/`, `ghostty/`, `kitty/`, `rex/`, `starship/`, `mise/`, `cursor/`, `zed/`
- `git/` — gitconfig and global gitignore
- `hammerspoon/` — macOS automation (Spoons: Vifari, DoubleQToQuit, AppAutoQuits, etc.)
- `rime/` — Chinese input method engine configs (ice schema)
- `homebrew/` — Brewfile for declarative package management
- `bin/` — custom scripts (`agent-git-trees.sh`, `detect-electron-apps-by-version.sh`)
- `agents/` — shared global agent instructions symlinked to agent-specific config paths
- `macOSicons/` — custom app icons (.icns)

## Key Commands

```bash
# Install all packages
cd ~/dotfiles/homebrew && brew bundle

# Install tool runtimes (node, bun, neovim, starship, tmux, eza, lazygit, etc.)
mise install
```

## tmux

- Config lives at `config/tmux/tmux.conf` and is expected to be symlinked to `~/.config/tmux/tmux.conf`.
- Prefix is `C-a`.
- Default shell is fish.
- Mouse, vi copy mode, large scrollback, focus events, and macOS clipboard integration are enabled.
- Extended keys use CSI-u for better terminal/editor key handling.
- `prefix + r` reloads the config from `~/.config/tmux/tmux.conf`.
- Pane navigation uses `prefix + h/j/k/l`; splits use `prefix + |` and `prefix + -`.
- `C-S-Left` and `C-S-Right` move windows left/right.

## Conventions

- **Primary shell:** fish (set as default in tmux and terminals)
- **Vi keybinds:** used in tmux, shells, and editors consistently
- **Fonts:** Berkeley Mono / iA Writer Duo across terminals and editors
- **Themes:** GitHub Light/Dark family; system appearance detection enabled
- **Some config files contain Chinese comments** (Hammerspoon, Ghostty, Rime)
- **No automated installer** — all setup is manual symlinks per Readme.md
