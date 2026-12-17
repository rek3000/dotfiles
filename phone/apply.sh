#!/usr/bin/env bash
# Nothing look for an Android phone over adb (tested: Redmi Note 13 Pro 5G, HyperOS 1).
#   ./apply.sh         apply: red accent, 0.75x animations, push wallpapers
#   ./apply.sh undo    restore the values saved in undo-values.txt
set -euo pipefail
cd "$(dirname "$0")"
adb get-state >/dev/null

if [[ "${1:-}" == undo ]]; then
  while IFS='=' read -r key val; do
    ns=${key%% *}; name=${key#* }
    [[ "$val" == null ]] && adb shell settings delete "$ns" "$name" || adb shell settings put "$ns" "$name" "'$val'"
  done < undo-values.txt
  echo "restored"; exit 0
fi

if [[ ! -f undo-values.txt ]]; then
  for k in window_animation_scale transition_animation_scale animator_duration_scale; do
    echo "global $k=$(adb shell settings get global $k)"
  done > undo-values.txt
  echo "secure theme_customization_overlay_packages=$(adb shell settings get secure theme_customization_overlay_packages)" >> undo-values.txt
fi

for k in window_animation_scale transition_animation_scale animator_duration_scale; do
  adb shell settings put global $k 0.75
done
# Material You: monochromatic palette (pure grays, Nothing style). Lawnchair
# themed icons and Google apps follow it.
adb shell settings put secure theme_customization_overlay_packages \
  "'{\"android.theme.customization.system_palette\":\"EB3131\",\"android.theme.customization.accent_color\":\"EB3131\",\"android.theme.customization.color_source\":\"preset\",\"android.theme.customization.theme_style\":\"MONOCHROMATIC\",\"android.theme.customization.color_both\":\"1\",\"_applied_timestamp\":$(date +%s%3N)}'"

adb push nothing-dots-phone-dark.png nothing-dots-phone-light.png /sdcard/Pictures/ >/dev/null
echo "wallpapers in Pictures/; set one from the gallery (Set as wallpaper)"
