# RTAP design system (claude.ai)

The scripts and source for the **RTAP** design system on claude.ai, and the starting screens of the **RTAP App** design canvas. Designs are made on the canvas; Claude reads a canvas link and builds the design in `map/`.

| | Link |
| --- | --- |
| Design system "RTAP" | https://claude.ai/artifact/DSqTkqxkuLobyUeVibRqm7 |
| Design canvas "RTAP App" | https://claude.ai/artifact/Nw8bLnDZV2dGJM24CZRasA |

**`map/` is the source of truth.** Every card re-creates real app code (each card's notes end with the `Source:` files it was built from). Never invent copy, sizes or states; check the code.

## The rule

- **The design system is generated from this folder.** Don't hand-edit it in claude.ai: the next publish from here would overwrite the edit. Change it here, rebuild, check, publish.
- **The canvas belongs to whoever is designing.** `canvas.py` and `screens.py` built its first screens; don't re-run them over a canvas people have worked on. Edit only the screens asked for.

## When the app's UI changes

Part of finishing a UI change in `map/`:

1. Update the card in `tools/components.py` (each card is one `comp('Name', group, height, html, readme)` call; shared styles are in `ds/project/components/bundle.css`). If colours or text styles changed in `map/src/theme/tokens.ts`, also regenerate tokens (below).
2. Rebuild: `sh tools/build-ds.sh "$PWD"` (from this folder).
3. Look: `sh tools/shoot.sh "$PWD" "$PWD/shots"` renders every card to `shots/<Card>.png`. Open the ones you changed and compare them with the device.
4. Publish the files that changed (`git status ds/`) to the design system, with a new `lastChange` note in `ds/project/design-system.json`. Claude does this with its Artifact tool.
5. Commit this folder in the root repo.

## Layout

| Path | What |
| --- | --- |
| `ds/project/` | The design system as published: `README.md` (the brand book, hand-written), `design-system.json` (index, asset groups, hand-maintained), `tokens.json` / `tokens.css` (generated), `components/bundle.css` (the shared `rt-` styles, hand-written), `components/<Card>/` (generated). |
| `tools/components.py` | Writes every component card (preview + notes). |
| `tools/build-ds.sh` | components → card widths (`widths.sh`) → heights measured to fit (`fit.py`, headless Chrome) → local render copy (`render.py`). |
| `tools/shoot.sh` | Screenshots each card into a folder. |
| `tools/tokens.py`, `tools/colors.mts` | Tokens from the app's theme: `node --experimental-strip-types tools/colors.mts > data/colors.json`, then `python3 -I tools/tokens.py ds data/colors.json`. |
| `tools/icons.py`, `data/icons.txt` | Icon paths for every icon the app uses, parsed from `@mdi/js` 7.4.47 (`npm pack @mdi/js@7.4.47`, unpack it in a temp folder, then `python3 -I tools/icons.py <unpacked>/package/mdi.js data/icons.txt data/icon-paths.json`). Add a name to `icons.txt` when the app uses a new icon. |
| `tools/symbols.mjs`, `welcome-symbols.mjs`, `mortar.mjs` | MIL-STD symbols rendered with the app's own `milsymbol`, the way `map/` draws them (into `symbols/`, `symbols2/`). |
| `tools/backdrop.mts`, `backdrop-missions.mts` | The topographic backdrop from `map/src/features/landing/landing-art.ts` (into `backdrop/`, `backdrop2/`). |
| `tools/qr.mjs` | Real QR codes with the app's `qrcode` package (`data/qr-*.json`). |
| `tools/cover.py` | The design system's cover card. |
| `tools/canvas.py`, `tools/screens.py` | Built the canvas's first screens (see the rule above). |
| `data/blobs.json` | Ids of the images uploaded to the design system (symbols, markers). |

Images (symbols, markers, backdrop, logos) are uploaded to the design system as assets and referenced by `/_blob/<id>`; `render.py` maps those ids back to the local files so cards render offline. A new image: generate it, upload it to the design system (Artifact tool, `asset: true`), and record its id.

## Needs

Python 3, Node 22+ (for `--experimental-strip-types`), Google Chrome (headless), and `map/` checked out beside `docs/` (the scripts import its theme, landing art, symbology and packages).

## Gotchas learned the hard way

- NativeWind letter-spacing classes are pixels, not em: `tracking-wide` 0.25, `wider` 0.5, `widest` 1.
- React Native text with no size class is 14 pt.
- The shared button reset is `:where(.rt) button`, deliberately the weakest rule; a component's own class always wins.
- A point symbol's SVG is centred on its map anchor, so the graphic is its top half; crop it for thumbnails.
- Always render and look before calling a card right.
