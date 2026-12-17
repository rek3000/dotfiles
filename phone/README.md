# Phone: Nothing look on Android (adb)

Tested on a Redmi Note 13 Pro 5G (HyperOS 1, Android 14).

`./apply.sh` sets a monochromatic Material You palette, 0.75x animations and
pushes the Glyph Matrix wallpapers to `Pictures/`. `./apply.sh undo` restores
the saved values.

Launcher (by hand, Lawnchair 15 + Lawnicons from their GitHub releases):

- Default home: `adb shell cmd role add-role-holder android.app.role.HOME app.lawnchair 0`
  (back to stock: same command with `com.miui.home`)
- General > Font: General/Body Geist, Headings Doto (Add fonts > `Doto.ttf`)
- General > Icon style: icon pack Lawnicons, Themed icons on home screen and app drawer
- General > Accent color: custom `#8A8A8F`
- Dock: no background, no labels

HyperOS forces 3-button navigation while a third-party launcher is the default.
