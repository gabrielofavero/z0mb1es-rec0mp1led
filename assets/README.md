# Port artwork

Only artwork created for this port belongs here. Cover art was reconstructed based on original game icon.

`icon/icon.svg` is the square red creature source. `icon/icon-gray.svg` is its gray variant. Each has a 256px PNG preview and a seven-size ICO (16, 24, 32, 48, 64, 128, and 256px). `icon/icon-black.svg` keeps the red artwork on a solid black background, with a 1024px `icon/icon-black.png` export for the installer header. Use `icon/icon.ico` for the game executable, setup icon, and Control Panel entry.

`icon/icon-macos.svg` and its 1024px PNG keep the black background inside a rounded tile with transparent padding for the macOS app bundle. Regenerate just this variant with `python scripts/build-installer-art.py --macos-icon-only`; the renderer also supports Chrome or Edge in `/Applications` on macOS.

`cover/cover.svg` is the 450×450 source and `cover/cover.png` is its square raster export. `installer/wizard-side.svg` rearranges the cover's title, subtitle, creature, and reflection for the tall side panel. `installer/wizard-large-*.bmp` contains the seven side-image sizes used by the Blitz installer: 202×386, 269×515, 336×643, 403×772, 430×824, 498×953, and 534×1022. Each is a 24-bit BMP on black; the side creature is scaled separately from the title to balance the panel.

Run `python scripts/build-installer-art.py` from the repository root to regenerate the raster files from the SVGs. Use `--icons-only` for icon changes or `--side-only` for the tall side images. This developer-only command needs Pillow, NumPy, and local Edge or Chrome. Check in the generated files with the installer artwork so the installer build and the player's machine do not need those tools.

`steam/` contains Steam library artwork recomposed from `cover/cover.svg`, with larger subjects and tighter spacing than the original cover. Each asset has an editable SVG and a ready-to-use PNG:

| Asset | Size | Content |
| --- | --- | --- |
| `steam/boxart-grid` | 600×900 | Portrait library capsule with title and creature |
| `steam/banner` | 920×430 | Landscape library header with title and creature |
| `steam/icon` | 1024×1024 | Square creature icon on black |
| `steam/hero` | 3840×1240 | Creature and reflection, without text or logo |
| `steam/logo` | 1280×400 | Title and subtitle on a transparent background |

The library capsule, header, and hero use [Steam's library asset dimensions](https://partner.steamgames.com/doc/store/assets/libraryassets). Regenerate this set with `python scripts/build-steam-art.py`; it uses the same developer-only rendering prerequisites as the installer artwork. Adjust the per-format placements in that script to change the composition. The original cover and installer assets are preserved.
