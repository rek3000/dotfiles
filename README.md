# dotfiles

My rices over the years. The current one is **Nothing**, a KDE Plasma 6 setup.

## Current: KDE Plasma "Nothing" rice

Black, gray and one red accent (`#EB3131`), dot-matrix details, rounded "island" widgets.

| Part | Choice |
|---|---|
| OS | CachyOS, Plasma 6 on Wayland |
| Global theme | Nothing by jomada (KDE Store) (color scheme, Plasma style, Aurorae decoration) |
| Application style | Darkly (`darkly-qt6-git`), 10px radius |
| Window corners | `kwin-effect-rounded-corners`, 10px |
| Icons | Colloid-Grey-Dark |
| Fonts | Geist 11 (UI), Iosevka Nerd Font (mono), Doto (clock) |
| Top bar | Panel Colorizer islands, Application Dashboard with a 3x3 dot icon |
| Highlights | flat, 8px radius to sit inside 10px windows and islands (`kde/plasma-style/gen-viewitem.py`, radius is the 2nd arg) |
| Popups | 10px rounded, soft shadow, no border, floating (`kde/plasma-style/gen-dialog.py`) |
| Active indicator | rounded red tint (no outline) instead of underline (`kde/plasma-style/gen-tabbar.py`) |
| Dock | rounded 12px, 46px tall; short gray dash = running, red dash + pill = focused; pager shows windows as draggable icons, red dash on the current desktop (`gen-tasks.py`, `gen-panel.py`, `gen-pager.py`) |
| Text fields / KRunner | borderless (sits flat in the rounded popup), no focus ring, floating KRunner (`kde/plasma-style/gen-lineedit.py`) |
| Progress bars / OSD | dot-matrix LEDs: red dots filled, gray dots empty (`kde/plasma-style/gen-barmeter.py`) |
| Wallpaper (optional) | `NothingDots`: dot grid with a Phone (3)-style 25x25 Glyph Matrix, light and dark (`kde/wallpaper-gen/gen-dotgrid.py`) |
| Motion | animation speed 0.65, dock slides in 180 ms |
| Terminal | Ghostty, Vesper theme, 90% opacity with blur |
| Prompt | Starship (gray, red dot on error) |
| Fetch / monitor | fastfetch, btop `nothing` theme |
| Spotify | Spicetify Sleek, `Nothing` color scheme |
| Discord | Sunbird (Discord Phoenix) `Nothing` theme (needs the desktop-themes plugin) |
| Zen Browser | `apps/zen` userChrome: flat black/gray, workspace tint removed, red dash under the active tab, Geist |
| Konsole / Kate | `Nothing` color scheme from Vesper on `#1b1b1d`, Iosevka 11, red cursor |
| Zed | `apps/zed/nothing.json` theme: Nothing UI, Vesper syntax, red cursor, Geist UI font |

### Install on a fresh Plasma 6 system

```bash
git clone https://github.com/rek3000/dotfiles && cd dotfiles
./install.sh --dry-run   # preview every step
./install.sh             # run it from inside a Plasma session, then log out and back in
```

Steps (run one with `--only <step>`):

| Step | What it does |
|---|---|
| `packages` | pacman/AUR: Darkly, rounded-corners effect, Geist, Iosevka Nerd, starship, ghostty, btop, fastfetch |
| `assets` | copies the vendored Nothing global theme, Plasma style, window decoration, colors, wallpaper, Panel Colorizer, Doto font, launcher icon; installs Colloid-Grey-Dark icons |
| `kde` | sets only the keys this rice owns (fonts, accent, Darkly, effects, KRunner, notifications, lock screen) |
| `layout` | rebuilds the top bar and dock with `kde/panel/layout.js` (replaces existing panels; `--skip-layout` to keep yours) |
| `shell` | symlinks zsh, starship, fastfetch, ghostty, btop configs (old files kept as `*.bak`) |
| `apps` | Spicetify Sleek `Nothing` scheme and the Sunbird theme, if those apps exist |

Panels are built by a Plasma desktop script instead of copying `plasma-org.kde.plasma.desktop-appletsrc`,
because that file stores per-machine widget IDs and screen numbers.

### Tweaking the Plasma style

The rounded highlights, popups, active pill and text fields are generated:

```bash
python3 kde/plasma-style/gen-viewitem.py kde/assets/desktoptheme/Nothing/widgets/viewitem.svgz 8
python3 kde/plasma-style/gen-dialog.py   kde/assets/desktoptheme/Nothing/dialogs/background.svgz 10
python3 kde/plasma-style/gen-tabbar.py   kde/assets/desktoptheme/Nothing/widgets/tabbar.svgz 8
python3 kde/plasma-style/gen-lineedit.py kde/assets/desktoptheme/Nothing/widgets/lineedit.svgz 8
python3 kde/plasma-style/gen-tasks.py    kde/assets/desktoptheme/Nothing/widgets/tasks.svgz 8
python3 kde/plasma-style/gen-panel.py    kde/assets/desktoptheme/Nothing/widgets/panel-background.svgz 12
python3 kde/plasma-style/gen-pager.py    kde/assets/desktoptheme/Nothing/widgets/pager.svgz 6
./install.sh --only assets && systemctl --user restart plasma-plasmashell
```

`kde/snapshot/` holds raw config files from the original machine for reference; the installer does not use them.

## Layout

```
kde/        assets (vendored themes), panel layout, style generators, darklyrc, snapshot
terminal/   ghostty, kitty, alacritty, btop
shell/      zsh, starship, fastfetch, neofetch
apps/       spicetify, sunbird themes
wm/         older window manager rices
  hyprland/   hypr, eww, ags (legacy-hypr is an older config)
  sway/
  xorg/       dwm, dwmblocks, awesomewm, qtile, berry, polybar, picom, sxhkd
scripts/    helper scripts (screen share, power menu, volume, ...)
system/     gentoo and kernel configs
images/     screenshots
```

## Older rices

### dwm

DWM with systray, fullgaps and autostart patches. Terminal: alacritty. OS: Artix Linux.

![dwm rice](images/rice3.png)

I don't know the author of the wallpaper, so contact me for crediting. Thanks!

## Credits

- Nothing global theme, Plasma style and decoration: jomada (GPL-3.0 / LGPL), modified here
- Panel Colorizer: luisbocanegra (GPL-3.0)
- Doto font: Google Fonts (OFL)
