#!/bin/sh
# Regenerates the design system's cards: components, card widths, then heights measured to fit their content.
S="$1"; cd "$S" || exit 1
RT_BLOBS=data/blobs.json python3 -I tools/components.py ds data/icon-paths.json >/dev/null && sh tools/widths.sh ds && python3 -I tools/render.py "$S" >/dev/null && python3 -I tools/fit.py "$S" >/dev/null && python3 -I tools/render.py "$S" >/dev/null && echo built
