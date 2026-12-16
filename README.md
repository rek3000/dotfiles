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
| Text fields / KRunner | borderless (sits flat in the rounded popup), no focus ring, floating KRunner (`kde/plasma-style/gen-lineedit.py`) |
| Terminal | Ghostty, Vesper theme, 90% opacity with blur |
| Prompt | Starship (gray, red dot on error) |
| Fetch / monitor | fastfetch, btop `nothing` theme |
| Spotify | Spicetify Sleek, `Nothing` color scheme |
| Discord | Sunbird (Discord Phoenix) `Nothing` theme |

### Install

```bash
sudo pacman -S darkly-qt6-git kwin-effect-rounded-corners starship btop fastfetch
./install.sh --dry-run   # preview
./install.sh             # existing files are kept as *.bak
```

Then:

1. Install the Nothing global theme from System Settings, then Global Theme, then Get New.
2. Install Colloid icons: `git clone https://github.com/vinceliuice/Colloid-icon-theme && ./install.sh -t grey`.
3. Install the Doto font into `~/.local/share/fonts`.
4. Panel layout: copy `kde/config/plasma-org.kde.plasma.desktop-appletsrc` to `~/.config/` while logged out, or rebuild it with the scripts in `kde/panel/`.
5. Spotify: `spicetify config current_theme Sleek color_scheme Nothing && spicetify apply`.
6. Sunbird: the theme is copied to `discord-phoenix/sunbird/themes/`. Enable it in Sunbird settings.
7. Log out and back in.

### Changing the panel from a script

```bash
qdbus6 org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript "$(cat kde/panel/launcher-and-clock.js)"
```

`kde/panel/panel-colorizer.json` is the Panel Colorizer `globalSettings` value for the islands.

## Layout

```
kde/        Plasma configs, color scheme, launcher icon, panel scripts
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
