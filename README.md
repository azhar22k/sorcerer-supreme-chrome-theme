# Sorcerer Supreme Chrome Theme & Dynamic New Tab

A full-browser **Manifest V3 Google Chrome theme** and **60fps animated New Tab Page extension** inspired by **Doctor Strange / Marvel's Sorcerer Supreme** — featuring the **Sanctum Sanctorum**, **Eldritch Mandalas**, **Eye of Agamotto**, **Cloak of Levitation**, **Dark Dimension Incognito mode**, and classic **Marvel Comics Ben-Day halftone** inkwork.

Designed for both **Vertical Tabs** and standard horizontal tabs in Google Chrome, with every UI color sampled directly from the Sanctum Sanctorum artwork (`theme/images/ntp_background.png`).

![Sorcerer Supreme Chrome Theme & Dynamic New Tab](assets/screenshot.gif)

---

## Features

### 1. Full-Browser Chrome Theme (`theme/`)
- **Vertical Tabs & Window Frame:** 2D-seamless Astral Void (`#0e0d1a`) halftone texture that tiles cleanly down Chrome's Vertical Tabs sidebar and across the top window frame with zero seam lines.
- **Top Navbar & Active Tab:** Elevated Sanctum Slate (`#1c1930`) toolbar with Eldritch Gold (`#e2b252`) button icons, Agamotto Emerald (`#5ad7af`) omnibox text, and crisp comic ink trims.
- **Dark Dimension Incognito Mode:** Dedicated deep violet (`#140c20`) frame, tabs, and mystic overlay for Incognito windows.
- **Comic Corner-Box Attribution Badge:** Custom `SANCTUM // EARTH-616` badge rendered on Chrome's built-in New Tab fallback.

### 2. Dynamic Sanctum New Tab Extension (`newtab-extension/`)
- **60fps HTML5 Canvas Mystic FX:** Rotating Eldritch Mandalas, pulsing Eye of Agamotto glyphs, drifting cosmic embers, and smooth mouse parallax.
- **Multi-Engine Search Bar:** Switch between `GOOGLE`, `YOUTUBE`, `GITHUB`, and `WIKI` (or enter a direct URL).
- **Mystic Portal Shortcuts:** Add, customize, and remove quick-launch shortcuts (persisted in `localStorage`).
- **Live Clock & Zen Mode:** `HH:MM` clock with Kamar-Taj date header, `MYSTIC FX` toggle, and `ASTRAL ZEN` mode to hide the HUD and view the pure animated artwork.

---

## Color Palette

| Token | Hex | RGB | Usage |
| :--- | :--- | :--- | :--- |
| **Astral Void** | `#0e0d1a` | `[14, 13, 26]` | Window frame, vertical tab rail, omnibox, NTP backdrop |
| **Sanctum Slate** | `#161526` | `[22, 21, 38]` | Inactive tabs, control pills, shortcut cards |
| **Elevated Slate** | `#1c1930` | `[28, 25, 48]` | Top toolbar, active tab highlight |
| **Eldritch Gold** | `#e2b252` | `[226, 178, 82]` | Toolbar icons, borders, rotating mandalas |
| **Agamotto Emerald** | `#5ad7af` | `[90, 215, 175]` | Omnibox text, links, Eye of Agamotto glyphs |
| **Cloak Crimson** | `#9e2a2d` | `[158, 42, 45]` | Search badge, corner emblem, active accents |
| **Dark Dimension Violet** | `#673081` | `[103, 48, 129]` | Incognito mode & halftone depth |

---

## Repository Structure

```text
sorcerer-supreme-chrome-theme/
├── assets/
│   └── screenshot.gif             # Animated preview of the theme & Dynamic New Tab features
├── theme/                         # Load-unpacked MV3 Chrome Theme (frame, toolbar, tabs, Incognito)
│   ├── manifest.json
│   ├── icons/                     # Extension icons (16, 48, 128)
│   └── images/                    # Seamless textures, overlays, NTP background & corner badge
├── newtab-extension/              # Load-unpacked MV3 New Tab Page extension (60fps Eldritch FX)
│   ├── manifest.json
│   ├── newtab.html
│   ├── styles.css
│   ├── newtab.js
│   ├── icons/
│   └── assets/
├── scripts/
│   └── generate_theme_assets.py   # Procedural PNG asset generator & asset sync script
└── LICENSE                        # MIT License
```

> **Why are `theme/` and `newtab-extension/` separate?** Chrome's Manifest V3 rules forbid combining `"theme"` and `"chrome_url_overrides"` in a single `manifest.json`. You can install `theme/` alone for static browser styling, or load both together for the full browser theme + 60fps animated New Tab page.

---

## Quick Install in Google Chrome

1. Clone or download this repository.
2. Open `chrome://extensions/` and enable **Developer mode** (top right).
3. Click **Load unpacked** and select the `theme/` folder.
4. Click **Load unpacked** again and select the `newtab-extension/` folder.
5. *(Optional)* To hide Chrome's native bottom bar (**Sorcerer Supreme: Dynamic Sanctum New Tab** / **Customise Chrome**), right-click that bottom bar on a New Tab page and select **Hide footer on New Tab page**.

---

## Customizing & Regenerating Theme Assets

To tweak colors or textures, edit `scripts/generate_theme_assets.py` (or replace `theme/images/ntp_background.png`) and run:

```bash
python3 scripts/generate_theme_assets.py
rm -f "theme/Cached Theme.pak"
```

This pure-Python script (standard library only — no external dependencies) regenerates all window frame, toolbar, tab, and icon PNGs and syncs `ntp_background.png` and `icons/` into `newtab-extension/`. Removing `theme/Cached Theme.pak` ensures Chrome recompiles the theme when you click refresh in `chrome://extensions/`.

---

## License

Licensed under the [MIT License](LICENSE). This is an unofficial fan-inspired theme project; Doctor Strange, Sorcerer Supreme, and related names are trademarks of Marvel Characters, Inc.

