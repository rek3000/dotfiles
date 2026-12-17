#!/usr/bin/env bash
# Install the "Nothing" KDE Plasma 6 rice on a fresh (Arch-based) system.
#
#   ./install.sh                 everything
#   ./install.sh --dry-run       print what would happen, change nothing
#   ./install.sh --skip-packages don't touch pacman/AUR
#   ./install.sh --skip-layout   keep your current panels
#   ./install.sh --only shell    run one step: packages|assets|kde|layout|shell|apps
#
# Safe to re-run. Existing files that get replaced are kept as *.bak.
# Run it from inside a Plasma session (the layout step talks to plasmashell).
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DATA="${XDG_DATA_HOME:-$HOME/.local/share}"
CONF="${XDG_CONFIG_HOME:-$HOME/.config}"
DRY=0 SKIP_PKG=0 SKIP_LAYOUT=0 ONLY=""

while (($#)); do
  case "$1" in
    --dry-run) DRY=1 ;;
    --skip-packages) SKIP_PKG=1 ;;
    --skip-layout) SKIP_LAYOUT=1 ;;
    --only) ONLY="$2"; shift ;;
    -h|--help) sed -n '2,11p' "$0"; exit 0 ;;
    *) echo "unknown option: $1" >&2; exit 2 ;;
  esac
  shift
done

# ── helpers ────────────────────────────────────────────────────────────────
c_red=$'\e[38;2;235;49;49m' c_dim=$'\e[38;2;138;138;143m' c_off=$'\e[0m'
step() { printf '\n%s●%s %s\n' "$c_red" "$c_off" "$*"; }
info() { printf '  %s%s%s\n' "$c_dim" "$*" "$c_off"; }
run()  { if ((DRY)); then printf '  + %s\n' "$*"; else "$@"; fi; }
want() { [[ -z "$ONLY" || "$ONLY" == "$1" ]]; }
have() { command -v "$1" >/dev/null 2>&1; }

backup() {  # keep a non-symlink file once as .bak before replacing it
  local dst="$1"
  if [[ -e "$dst" && ! -L "$dst" && ! -e "$dst.bak" ]]; then run cp -a "$dst" "$dst.bak"; fi
  if [[ -L "$dst" ]]; then run rm "$dst"; fi
}
link() {  # link <repo path> <target>
  run mkdir -p "$(dirname "$2")"; backup "$2"; run ln -sfn "$REPO/$1" "$2"; info "link $1"
}
put() {   # put <repo path> <target dir>  (copy a directory or file, replacing it)
  local src="$REPO/$1" dst="$2/$(basename "$1")"
  run mkdir -p "$2"
  [[ -e "$dst" ]] && run rm -rf "$dst"
  run cp -a "$src" "$dst"; info "copy $1"
}
kset() {  # kset <file> <group> <key> <value>   (group may be "A/B" for nested)
  local file="$1" group="$2" key="$3" val="$4" args=()
  IFS=/ read -ra parts <<<"$group"
  for g in "${parts[@]}"; do args+=(--group "$g"); done
  run kwriteconfig6 --file "$file" "${args[@]}" --key "$key" "$val"
}

# ── 1. packages ────────────────────────────────────────────────────────────
REPO_PKGS=(git python zsh starship fastfetch btop ghostty otf-geist ttf-iosevka-nerd
           kwin-effect-rounded-corners)
AUR_PKGS=(darkly-qt6-git)

install_packages() {
  step "Packages"
  if ((SKIP_PKG)); then info "skipped (--skip-packages)"; return; fi
  if ! have pacman; then
    info "not an Arch system. Install by hand: ${REPO_PKGS[*]} ${AUR_PKGS[*]}"; return
  fi
  local missing=() aur=()
  for p in "${REPO_PKGS[@]}"; do pacman -Qq "$p" &>/dev/null || missing+=("$p"); done
  for p in "${AUR_PKGS[@]}"; do pacman -Qq "$p" &>/dev/null || aur+=("$p"); done
  # kwin-effect-rounded-corners lives in the CachyOS repo; plain Arch has the -git AUR one
  if [[ " ${missing[*]} " == *" kwin-effect-rounded-corners "* ]] && \
     ! pacman -Si kwin-effect-rounded-corners &>/dev/null; then
    missing=("${missing[@]/kwin-effect-rounded-corners}"); aur+=(kwin-effect-rounded-corners-git)
  fi
  missing=(${missing[@]})
  if ((${#missing[@]})); then run sudo pacman -S --needed --noconfirm "${missing[@]}"
  else info "repo packages already installed"; fi
  if ((${#aur[@]})); then
    # try the normal repos first (chaotic-aur ships these), then an AUR helper
    if pacman -Si "${aur[@]}" &>/dev/null; then run sudo pacman -S --needed --noconfirm "${aur[@]}"
    elif have paru; then run paru -S --needed --noconfirm "${aur[@]}"
    elif have yay; then run yay -S --needed --noconfirm "${aur[@]}"
    else info "install from the AUR yourself: ${aur[*]}"; fi
  fi
}

# ── 2. theme assets (vendored in kde/assets) ───────────────────────────────
install_assets() {
  step "Theme assets"
  put kde/assets/look-and-feel/Nothing   "$DATA/plasma/look-and-feel"
  put kde/assets/desktoptheme/Nothing    "$DATA/plasma/desktoptheme"
  put kde/assets/aurorae/Nothing         "$DATA/aurorae/themes"
  put kde/assets/color-schemes/Nothing.colors "$DATA/color-schemes"
  put kde/assets/wallpapers/Nothing1     "$DATA/wallpapers"
  put kde/assets/wallpapers/NothingDots  "$DATA/wallpapers"
  put kde/assets/plasmoids/luisbocanegra.panel.colorizer "$DATA/plasma/plasmoids"
  put kde/assets/fonts/Doto.ttf          "$DATA/fonts"
  put kde/assets/icons/nothing-launcher.svg "$DATA/icons/hicolor/scalable/apps"
  run fc-cache -f >/dev/null

  if [[ -d "$DATA/icons/Colloid-Grey-Dark" ]]; then info "Colloid-Grey-Dark icons already installed"
  else
    local tmp; tmp="$(mktemp -d)"
    run git clone -q --depth 1 https://github.com/vinceliuice/Colloid-icon-theme "$tmp/colloid"
    run "$tmp/colloid/install.sh" -d "$DATA/icons" -t grey
    run rm -rf "$tmp"
  fi
  # Plasma caches rendered SVGs; drop the cache so the new theme files show up
  run rm -f "$HOME"/.cache/plasma-svgelements* "$HOME"/.cache/ksvg-elements*
}

# ── 3. KDE settings (only the keys this rice owns) ─────────────────────────
apply_kde() {
  step "KDE settings"
  have plasma-apply-colorscheme && run plasma-apply-colorscheme Nothing >/dev/null
  have plasma-apply-desktoptheme && run plasma-apply-desktoptheme Nothing >/dev/null

  local font="Geist,11,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
  kset kdeglobals General ColorScheme Nothing
  kset kdeglobals General AccentColor "235,49,49"
  kset kdeglobals General accentColorFromWallpaper false
  kset kdeglobals General font "$font"
  kset kdeglobals General menuFont "$font"
  kset kdeglobals General toolBarFont "Geist,10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
  kset kdeglobals General smallestReadableFont "Geist,9,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
  kset kdeglobals General fixed "Iosevka Nerd Font,11,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
  kset kdeglobals WM activeFont "Geist,11,-1,5,500,0,0,0,0,0,0,0,0,0,0,1"
  kset kdeglobals KDE widgetStyle Darkly
  kset kdeglobals KDE LookAndFeelPackage Nothing
  kset kdeglobals Icons Theme Colloid-Grey-Dark
  kset plasmarc Theme name Nothing

  # application style + window decoration: Darkly
  backup "$CONF/darklyrc"; run cp "$REPO/kde/config/darklyrc" "$CONF/darklyrc"; info "copy darklyrc"
  kset kwinrc org.kde.kdecoration2 library org.kde.darkly
  kset kwinrc org.kde.kdecoration2 theme Darkly
  kset kwinrc org.kde.kdecoration2 BorderSize Tiny
  kset kwinrc org.kde.kdecoration2 BorderSizeAuto false
  kset kwinrc org.kde.kdecoration2 ButtonsOnLeft MFS

  # effects: blur without grain, rounded app windows (not popups, they draw their own)
  kset kwinrc Plugins blurEnabled true
  kset kwinrc Effect-blur BlurStrength 9
  kset kwinrc Effect-blur NoiseStrength 0
  # motion: a bit faster than stock, quick dock slide
  kset kdeglobals KDE AnimationDurationFactor 0.65
  kset kwinrc Effect-slidingpopups SlideInTime 180
  kset kwinrc Effect-slidingpopups SlideOutTime 140
  kset kwinrc Plugins kwin4_effect_shapecornersEnabled true
  kset kwinrc Round-Corners ActiveCornerRadius 10
  kset kwinrc Round-Corners InactiveCornerRadius 10
  kset kwinrc Round-Corners DisableOutlineMaximize true
  kset kwinrc Round-Corners DisableOutlineFullScreen true
  kset kwinrc Round-Corners IncludeDialogs false
  kset kwinrc Desktops Number 4
  kset kwinrc Desktops Rows 1

  # KRunner floats in the middle, notifications top right
  kset krunnerrc General FreeFloating true
  kset plasmanotifyrc Notifications PopupPosition TopRight

  # lock screen wallpaper
  local wp; wp="$(ls "$DATA/wallpapers/Nothing1/contents/images/"* 2>/dev/null | head -1 || true)"
  if [[ -n "$wp" ]]; then
    have plasma-apply-wallpaperimage && { run plasma-apply-wallpaperimage "$wp" >/dev/null 2>&1 || true; }
    kset kscreenlockerrc Greeter WallpaperPlugin org.kde.image
    kset kscreenlockerrc "Greeter/Wallpaper/org.kde.image/General" Image "file://$wp"
    kset kscreenlockerrc "Greeter/Wallpaper/org.kde.image/General" PreviewImage "file://$wp"
  fi

  if have qdbus6 && ! ((DRY)); then
    qdbus6 org.kde.KWin /KWin reconfigure >/dev/null 2>&1 || true
  fi
}

# ── 4. panel layout ────────────────────────────────────────────────────────
DOCK_APPS=(zen.desktop com.mitchellh.ghostty.desktop org.kde.dolphin.desktop systemsettings.desktop)

apply_layout() {
  step "Panel layout"
  if ((SKIP_LAYOUT)); then info "skipped (--skip-layout)"; return; fi
  if ! have qdbus6 || ! qdbus6 org.kde.plasmashell /PlasmaShell >/dev/null 2>&1; then
    info "plasmashell not running; log into Plasma and run: $0 --only layout"; return
  fi
  local launchers="" app script
  for app in "${DOCK_APPS[@]}"; do
    [[ -e /usr/share/applications/$app || -e $DATA/applications/$app ]] && launchers+="applications:$app,"
  done
  script="$(python3 - "$REPO" "$DATA" "${launchers%,}" <<'PY'
import json, sys
repo, data, launchers = sys.argv[1:]
js = open(f"{repo}/kde/panel/layout.js").read()
col = json.load(open(f"{repo}/kde/panel/panel-colorizer.json"))
js = js.replace("__COLORIZER_JSON__", json.dumps(col))
js = js.replace("__LAUNCHER_ICON__", f"{data}/icons/hicolor/scalable/apps/nothing-launcher.svg")
js = js.replace("__LAUNCHERS__", launchers)
print(js)
PY
)"
  info "this replaces your current panels"
  if ((DRY)); then info "+ evaluateScript kde/panel/layout.js"; return; fi
  qdbus6 org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript "$script" >/dev/null
  # restart so the theme files and Panel Colorizer load cleanly
  systemctl --user restart plasma-plasmashell.service 2>/dev/null || true
  info "panels rebuilt"
}

# ── 5. shell and terminal ──────────────────────────────────────────────────
install_shell() {
  step "Shell and terminal"
  link shell/zsh/.zshrc                   "$HOME/.zshrc"
  link shell/starship/starship.toml       "$CONF/starship.toml"
  link shell/fastfetch/config.jsonc       "$CONF/fastfetch/config.jsonc"
  link terminal/ghostty/config            "$CONF/ghostty/config"
  link terminal/ghostty/theme.ghostty     "$CONF/ghostty/auto/theme.ghostty"
  link terminal/btop/themes/nothing.theme "$CONF/btop/themes/nothing.theme"
  if [[ -f "$CONF/btop/btop.conf" ]]; then
    run sed -i 's/^color_theme = .*/color_theme = "nothing"/; s/^theme_background = .*/theme_background = false/' "$CONF/btop/btop.conf"
  else
    link terminal/btop/btop.conf "$CONF/btop/btop.conf"
  fi
  [[ -d "$HOME/.oh-my-zsh" ]] || info "note: .zshrc expects oh-my-zsh (https://ohmyz.sh)"
}

# ── 6. app themes (only for apps that are installed) ───────────────────────
install_apps() {
  step "App themes"
  local spice="$CONF/spicetify/Themes/Sleek/color.ini" sp
  sp="$(command -v spicetify || ls "$DATA/spicetify/spicetify" 2>/dev/null || true)"
  if [[ -n "$sp" && -f "$spice" ]]; then
    if ! grep -q '^\[Nothing\]' "$spice"; then
      ((DRY)) || { echo; cat "$REPO/apps/spicetify/sleek-nothing.ini"; } >> "$spice"
      info "added Sleek [Nothing] scheme"
    fi
    run "$sp" config current_theme Sleek color_scheme Nothing >/dev/null
    run "$sp" apply >/dev/null 2>&1 || info "spicetify apply failed; run 'spicetify backup apply'"
  else
    info "spicetify with Sleek theme not found, skipped"
  fi
  if [[ -d "$DATA/discord-phoenix/sunbird" ]]; then
    local sb="$DATA/discord-phoenix/sunbird"
    put apps/sunbird/nothing.theme.css "$sb/themes"
    # select it only when no theme is chosen yet; it shows once the
    # desktop-themes plugin is installed (Settings > Sunbird > Plugin Catalog)
    if [[ ! -f "$sb/themes.json" ]] && ! ((DRY)); then
      printf '{\n  "active": "nothing.theme.css"\n}\n' >"$sb/themes.json"
    fi
    info "Sunbird: install the desktop-themes plugin from the Plugin Catalog to show the theme"
  else
    info "Sunbird not found, skipped"
  fi
  # Zen: the profile the installed build opens (installs.ini), else profiles.ini
  local zen="$CONF/zen" zp
  zp="$(awk -F= '/^Default=/{print $2; exit}' "$zen/installs.ini" 2>/dev/null)"
  [[ -z "$zp" ]] && zp="$(awk -F= '/^Path=/{p=$2} /^Default=1/{print p; exit}' "$zen/profiles.ini" 2>/dev/null)"
  if [[ -n "$zp" && -d "$zen/$zp" ]]; then
    run mkdir -p "$zen/$zp/chrome"
    run cp "$REPO"/apps/zen/chrome/userChrome.css "$REPO"/apps/zen/chrome/userContent.css "$zen/$zp/chrome/"
    run cp "$REPO"/apps/zen/user.js "$zen/$zp/user.js"
    info "Zen: restart the browser to load userChrome.css"
  else
    info "Zen profile not found, skipped"
  fi
  # Konsole and Kate
  if [[ -d "$CONF/zed" ]] || have zeditor; then
    run mkdir -p "$CONF/zed/themes"
    run cp "$REPO"/apps/zed/nothing.json "$CONF/zed/themes/"
    info "Zed: pick theme 'Nothing' (theme selector), ui_font_family Geist"
  fi
  run mkdir -p "$DATA/konsole" "$DATA/org.kde.syntax-highlighting/themes"
  run cp "$REPO"/apps/konsole/Nothing.colorscheme "$REPO"/apps/konsole/Nothing.profile "$DATA/konsole/"
  run kwriteconfig6 --file konsolerc --group "Desktop Entry" --key DefaultProfile Nothing.profile
  run cp "$REPO"/apps/kate/Nothing.theme "$DATA/org.kde.syntax-highlighting/themes/"
  local f
  for f in katerc kwriterc; do
    run kwriteconfig6 --file $f --group "KTextEditor Renderer" --key "Color Theme" Nothing
    run kwriteconfig6 --file $f --group "KTextEditor Renderer" --key "Text Font" "Iosevka Nerd Font,11,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
  done
}

want packages && install_packages
want assets   && install_assets
want kde      && apply_kde
want layout   && apply_layout
want shell    && install_shell
want apps     && install_apps

step "Done"
info "log out and back in once so KWin loads the rounded-corners effect and fonts"
