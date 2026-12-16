#!/usr/bin/env bash
# Install the "Nothing" KDE rice and shell/terminal configs from this repo.
#
# Usage:
#   ./install.sh            link everything (backs up existing files to *.bak)
#   ./install.sh --dry-run  show what would happen
#
# Files are symlinked so edits in ~/.config land back in the repo.
# KDE files are copied instead, because Plasma rewrites them in place.
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DRY=0
[[ "${1:-}" == "--dry-run" ]] && DRY=1

run() { if ((DRY)); then echo "+ $*"; else "$@"; fi; }

backup() {
  local dst="$1"
  if [[ -e "$dst" && ! -L "$dst" ]]; then run mv "$dst" "$dst.bak"; fi
  if [[ -L "$dst" ]]; then run rm "$dst"; fi
}

link() {  # link <repo path> <target>
  local src="$REPO/$1" dst="$2"
  run mkdir -p "$(dirname "$dst")"
  backup "$dst"
  run ln -s "$src" "$dst"
  echo "link  $1 -> $dst"
}

copy() {  # copy <repo path> <target>
  local src="$REPO/$1" dst="$2"
  run mkdir -p "$(dirname "$dst")"
  if [[ -e "$dst" ]]; then run cp "$dst" "$dst.bak"; fi
  run cp "$src" "$dst"
  echo "copy  $1 -> $dst"
}

# shell and terminal
link shell/zsh/.zshrc                 "$HOME/.zshrc"
link shell/starship/starship.toml     "$HOME/.config/starship.toml"
link shell/fastfetch/config.jsonc     "$HOME/.config/fastfetch/config.jsonc"
link terminal/ghostty/config          "$HOME/.config/ghostty/config"
link terminal/ghostty/theme.ghostty   "$HOME/.config/ghostty/auto/theme.ghostty"
link terminal/btop/themes/nothing.theme "$HOME/.config/btop/themes/nothing.theme"
link terminal/kitty                   "$HOME/.config/kitty"

# KDE Plasma (copied: Plasma rewrites these)
for f in kdeglobals kwinrc darklyrc kscreenlockerrc plasmanotifyrc kcminputrc krunnerrc; do
  copy "kde/config/$f" "$HOME/.config/$f"
done
copy kde/color-schemes/Nothing.colors "$HOME/.local/share/color-schemes/Nothing.colors"
copy kde/plasma-style/viewitem.svgz "$HOME/.local/share/plasma/desktoptheme/Nothing/widgets/viewitem.svgz"
copy kde/plasma-style/dialog-background.svgz "$HOME/.local/share/plasma/desktoptheme/Nothing/dialogs/background.svgz"
copy kde/plasma-style/tabbar.svgz "$HOME/.local/share/plasma/desktoptheme/Nothing/widgets/tabbar.svgz"
copy kde/plasma-style/lineedit.svgz "$HOME/.local/share/plasma/desktoptheme/Nothing/widgets/lineedit.svgz"
copy kde/icons/nothing-launcher.svg   "$HOME/.local/share/icons/hicolor/scalable/apps/nothing-launcher.svg"

# Apps
copy apps/sunbird/nothing.theme.css \
  "${XDG_DATA_HOME:-$HOME/.local/share}/discord-phoenix/sunbird/themes/nothing.theme.css"
if [[ -d "$HOME/.config/spicetify/Themes/Sleek" ]] && \
   ! grep -q '^\[Nothing\]' "$HOME/.config/spicetify/Themes/Sleek/color.ini"; then
  ((DRY)) || { echo; cat "$REPO/apps/spicetify/sleek-nothing.ini"; } >> "$HOME/.config/spicetify/Themes/Sleek/color.ini"
  echo "add   Sleek [Nothing] color scheme"
fi

cat <<'EOF'

Done. Manual steps left (see README.md, "KDE: Nothing rice"):
  - packages: darkly-qt6-git kwin-effect-rounded-corners starship
  - panel layout: kde/config/plasma-org.kde.plasma.desktop-appletsrc
  - spicetify config current_theme Sleek color_scheme Nothing && spicetify apply
  - log out and back in
EOF
