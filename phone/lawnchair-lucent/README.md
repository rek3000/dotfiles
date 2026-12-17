# Lawnchair Lucent

A patched Lawnchair 15 build that themes **every** app with the Nothing "Lucent" look,
including apps installed later. No icon pack rebuilds needed.

Source lives in a fork, branch `lucent`, based on tag `v15.0.0-beta3.0`:

- [rek3000/lawnchair](https://github.com/rek3000/lawnchair/tree/lucent): launcher changes. Its submodule points at the fork below.
- [rek3000/platform_frameworks_libs_systemui](https://github.com/rek3000/platform_frameworks_libs_systemui/tree/lucent): `LucentTile`, themed icon drawing, shadow fix.

## What the fork changes

| File | Change |
|------|--------|
| `LawnchairProcessInitializer.kt` | Themed icon colours in dark mode: translucent grey tile `#3A3A3E` at 55% alpha, glyph `#F0F0F0`. |
| `LucentTile.java` (new) | Draws the tile: fill, soft top sheen and a rim light that fades from top to bottom. It's the same design as `../iconpack/render.py`. |
| `ThemedIconDrawable.java` | Lawnicons-themed icons use `LucentTile` instead of a flat fill. |
| `LawnchairIconProvider.kt` | `lucent()`: apps without a Lawnicons glyph get one at runtime. It uses the app's own monochrome layer if present, otherwise one generated from the icon. Legacy (non-adaptive) icons are wrapped first. |
| `MonochromeIconFactory.java` | Replaces AOSP's grayscale copy with mark extraction: background colour from an edge ring, plate detection, logo-or-knockout, then re-centred to 50% of the tile. This is the Java port of `render.py`'s `raster_mask`. |
| `LucentTile.LucentAdaptiveIcon` | Generated icons draw the tile directly. Stock adaptive icons flatten their layers over opaque black, which made generated tiles darker than the rest. |
| `ShadowGenerator.java` | Clear before redrawing so translucent icons are not composited twice. |
| `LauncherIcons.java` | Always generate a mono glyph (drops the `forceMonochromeAppIcons` flag gate). |

## Build and install

```sh
./build.sh --install
```

This clones the fork with its submodule into `~/.cache/nothing-lucent/lawnchair` (or pulls it if already there), then builds `lawnWithQuickstepNightlyRelease`.

The build installs as `app.lawnchair.nightly` (debug signed), as its own package. Build requirements:

- OpenJDK 17. GraalVM's `jlink` breaks AGP.
- The script forces IPv4 for the JVM.

## Phone settings (Lawnchair nightly)

1. Move your layout over from stock Lawnchair: in stock Lawnchair, open **Settings ⋮** and choose **Create backup**. Then, in the nightly, choose **Restore backup**.
2. Open **General › Icon style**. Set **Icon pack** to *System icons* and **Themed icon source** to *Lawnicons*. Set **Themed icons** to *Home screen and app drawer*.
3. In **General**, turn off **Transparent themed icons** and **Show shadow behind icons**.
4. Make it the default home app: `adb shell cmd role add-role-holder android.app.role.HOME app.lawnchair.nightly`
5. The backup does not carry custom font files or permissions. Redo these by hand:
   - **Font**: open **General › Font › Headings** (and **Headings (medium)**), choose **Add fonts**, then pick `Download/Doto.ttf`.
   - **At a Glance**: run `adb shell cmd notification allow_listener app.lawnchair.nightly/com.android.launcher3.notification.NotificationListener`. Then tap **Tap to set up** on the home screen and choose **Create**.

To fix a bad generated glyph, long-press the app, choose **Edit**, and pick any icon. The picked icon gets the Lucent treatment too.
