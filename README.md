# Sorcerer Supreme Chrome Theme & Dynamic New Tab

A full-browser **Manifest V3** Google Chrome theme + companion dynamic New Tab extension inspired by Marvel's **Sorcerer Supreme** (Sanctum Sanctorum, Eldritch Mandalas, Eye of Agamotto, Cloak of Levitation, Dark Dimension, and Mirror Dimension) and classic Marvel Comics halftone inkwork.

All UI colors are sampled directly from the New Tab background artwork (`theme/images/ntp_background.png`).

## Repository Structure

```text
sorcerer-supreme-chrome-theme/
├── theme/                  # Load-unpacked Chrome Theme (frames, tabs, toolbar, omnibox, Incognito, NTP)
├── newtab-extension/       # Load-unpacked MV3 New Tab companion (60fps Eldritch FX + MP4/WebM/GIF support)
└── scripts/
    └── generate_theme_assets.py   # Regenerates all UI PNG textures, badges, and icons & syncs shared assets
```

## Quick Install in Chrome

1. Open `chrome://extensions/` and enable **Developer mode**.
2. Click **Load unpacked** and select `theme/`.
3. Click **Load unpacked** again and select `newtab-extension/`.

## Iterating on Assets

Edit `scripts/generate_theme_assets.py` (or replace `theme/images/ntp_background.png`) and run:

```bash
python3 scripts/generate_theme_assets.py
```

This regenerates all procedural frame/toolbar/tab textures, the comic corner-box attribution badge, and extension icons, and syncs `ntp_background.png` and `icons/` into `newtab-extension/`. Afterward, click the refresh icon on both items in `chrome://extensions/`.
