#!/bin/sh
# usage: shoot.sh <scratchpad> <outdir>  — renders every card in render/ to <outdir>/<Card>.png
S="$1"; OUT="$2"; CH="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
mkdir -p "$OUT"
python3 -I -c "
import json
for c,w,h in json.load(open('$S/render/cards.json')): print(c,w,h)" | while read c w h; do
  "$CH" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=1 --virtual-time-budget=4000 --user-data-dir="$S/chrome-prof" --window-size=$w,$h --screenshot="$OUT/$c.png" "file://$S/render/components/$c/preview.html" >/dev/null 2>&1
done
