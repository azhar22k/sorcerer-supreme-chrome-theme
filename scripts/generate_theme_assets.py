#!/usr/bin/env python3
"""Generate crisp, seamless, pixel-accurate UI textures, overlays, attribution badge,
and extension icons for the Sorcerer Supreme: Mystic Arts & Comics Chrome theme.
Uses ONLY colors sampled directly from images/ntp_background.png.
Pure Python standard library (zlib, struct, math).
"""

import math
import os
import shutil
import struct
import zlib

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
THEME_DIR = os.path.join(REPO_ROOT, "theme")
NEWTAB_DIR = os.path.join(REPO_ROOT, "newtab-extension")
IMAGES_DIR = os.path.join(THEME_DIR, "images")
ICONS_DIR = os.path.join(THEME_DIR, "icons")

# Exact palette sampled from ntp_background.png
ASTRAL_VOID = (14, 13, 26)
ASTRAL_SLATE = (22, 21, 38)
CLOAK_CRIMSON = (158, 42, 45)
ELDRITCH_GOLD = (226, 178, 82)
AGAMOTTO_EMERALD = (90, 215, 175)
DARK_DIM_VIOLET = (103, 48, 129)
MIRROR_CRYSTAL = (154, 163, 167)


def write_png(path: str, width: int, height: int, pixels: bytearray) -> None:
    assert len(pixels) == width * height * 4

    def chunk(tag: bytes, data: bytes) -> bytes:
        return (
            struct.pack("!I", len(data))
            + tag
            + data
            + struct.pack("!I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        )

    raw = bytearray()
    stride = width * 4
    for y in range(height):
        raw.append(0)
        start = y * stride
        raw.extend(pixels[start : start + stride])

    ihdr = struct.pack("!IIBBBBB", width, height, 8, 6, 0, 0, 0)
    idat = zlib.compress(bytes(raw), level=6)

    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n")
        f.write(chunk(b"IHDR", ihdr))
        f.write(chunk(b"IDAT", idat))
        f.write(chunk(b"IEND", b""))


def clamp(v: float, lo: float = 0.0, hi: float = 255.0) -> int:
    if v < lo:
        return int(lo)
    if v > hi:
        return int(hi)
    return int(v)


def blend_pixel(buf: bytearray, idx: int, r: float, g: float, b: float, a: float) -> None:
    if a <= 0.0:
        return
    if a >= 1.0:
        buf[idx] = clamp(r)
        buf[idx + 1] = clamp(g)
        buf[idx + 2] = clamp(b)
        buf[idx + 3] = 255
        return
    dst_a = buf[idx + 3] / 255.0
    out_a = a + dst_a * (1.0 - a)
    if out_a <= 1e-6:
        buf[idx] = buf[idx + 1] = buf[idx + 2] = buf[idx + 3] = 0
        return
    buf[idx] = clamp((r * a + buf[idx] * dst_a * (1.0 - a)) / out_a)
    buf[idx + 1] = clamp((g * a + buf[idx + 1] * dst_a * (1.0 - a)) / out_a)
    buf[idx + 2] = clamp((b * a + buf[idx + 2] * dst_a * (1.0 - a)) / out_a)
    buf[idx + 3] = clamp(out_a * 255.0)


def add_benday_halftone(
    buf: bytearray,
    w: int,
    h: int,
    spacing: int,
    max_radius: float,
    dot_rgb: tuple[int, int, int],
    max_alpha: float,
    y_fade_mode: str = "top",
) -> None:
    dr, dg, db = dot_rgb
    half = spacing / 2.0
    for y in range(h):
        if y_fade_mode == "top":
            fade = max(0.0, 1.0 - (y / max(1, h * 0.85)))
        elif y_fade_mode == "uniform":
            fade = 1.0
        else:
            fade = 0.6
        if fade <= 0.01:
            continue
        row_idx = y // spacing
        x_shift = half if (row_idx % 2 == 1) else 0.0
        cy = (row_idx + 0.5) * spacing
        dy = y - cy
        radius = max_radius * (0.35 + 0.65 * fade)
        alpha = max_alpha * fade

        for x in range(w):
            gx = (x + x_shift) % w
            col_idx = int(gx // spacing)
            cx = (col_idx + 0.5) * spacing
            dx = gx - cx
            dist = math.hypot(dx, dy)
            if dist < radius + 0.75:
                cov = min(1.0, max(0.0, radius + 0.5 - dist))
                blend_pixel(buf, (y * w + x) * 4, dr, dg, db, alpha * cov)


def generate_frame_texture(
    filename: str,
    base_top: tuple[int, int, int],
    base_bot: tuple[int, int, int],
    dot_rgb: tuple[int, int, int],
    dot_alpha: float,
    accent_primary: tuple[int, int, int],
    accent_secondary: tuple[int, int, int],
    accent_alpha: float,
    w: int = 1920,
    h: int = 120,
) -> None:
    buf = bytearray(w * h * 4)
    for y in range(h):
        t = y / max(1, h - 1)
        r = base_top[0] * (1 - t) + base_bot[0] * t
        g = base_top[1] * (1 - t) + base_bot[1] * t
        b = base_top[2] * (1 - t) + base_bot[2] * t
        row = bytes([clamp(r), clamp(g), clamp(b), 255]) * w
        buf[y * w * 4 : (y + 1) * w * 4] = row

    add_benday_halftone(buf, w, h, spacing=12, max_radius=2.5, dot_rgb=dot_rgb, max_alpha=dot_alpha, y_fade_mode="top")

    # Seamless periodic Mirror Dimension diamond facets + mystic rune ticks (1920 / 240 = 8)
    period = 240
    pr, pg, pb = accent_primary
    sr, sg, sb = accent_secondary

    for x in range(w):
        px = x % period
        # Comic ink top edge & Eldritch gold/violet accent line
        blend_pixel(buf, x * 4, 8, 7, 15, 0.9)
        blend_pixel(buf, (w + x) * 4, pr, pg, pb, accent_alpha * 0.65)

        # Subtle Mirror Dimension crystal facet chevrons
        if 40 <= px <= 100:
            dy = abs(px - 70) // 2
            ty = 22 + dy
            if 0 <= ty < h:
                blend_pixel(buf, (ty * w + x) * 4, sr, sg, sb, accent_alpha * 0.30)
                blend_pixel(buf, ((ty + 1) * w + x) * 4, pr, pg, pb, accent_alpha * 0.14)

        # Delicate mystic scale marks along top
        if px % 30 == 0:
            tick_h = 6 if (px % 60 == 0) else 3
            for ty in range(3, 3 + tick_h):
                blend_pixel(buf, (ty * w + x) * 4, sr, sg, sb, accent_alpha * 0.40)

        # Bottom horizon hairline meeting the tab strip
        blend_pixel(buf, ((h - 2) * w + x) * 4, pr, pg, pb, accent_alpha * 0.45)
        blend_pixel(buf, ((h - 1) * w + x) * 4, 8, 7, 15, 0.85)

    write_png(os.path.join(IMAGES_DIR, filename), w, h, buf)


def generate_frame_overlay(
    filename: str,
    primary_rgb: tuple[int, int, int],
    secondary_rgb: tuple[int, int, int],
    w: int = 520,
    h: int = 80,
) -> None:
    """Transparent top-left Eldritch mystic sigil & arc overlay.
    Leaves x=0..85 completely clear for macOS window controls.
    """
    buf = bytearray(w * h * 4)
    pr, pg, pb = primary_rgb
    sr, sg, sb = secondary_rgb

    # Sweeping mystic energy filament along top-left frame
    for x in range(96, 460):
        fade = 1.0 if x < 310 else max(0.0, 1.0 - (x - 310) / 150.0)
        blend_pixel(buf, (4 * w + x) * 4, pr, pg, pb, 0.55 * fade)
        wave_y = int(10 + 3 * math.sin((x - 96) * 0.045))
        blend_pixel(buf, (wave_y * w + x) * 4, sr, sg, sb, 0.35 * fade)

    # Mini Seal of the Vishanti sigil at (116, 24)
    cx, cy = 116, 24
    for y in range(10, 39):
        for x in range(102, 131):
            dx, dy = x - cx, y - cy
            d = math.hypot(dx, dy)
            if 9.5 <= d <= 11.2:
                cov = 1.0 - abs(d - 10.35)
                blend_pixel(buf, (y * w + x) * 4, pr, pg, pb, 0.75 * max(0.0, cov))
            elif 4.8 <= d <= 6.2:
                cov = 1.0 - abs(d - 5.5)
                blend_pixel(buf, (y * w + x) * 4, sr, sg, sb, 0.65 * max(0.0, cov))
            elif d <= 2.2:
                blend_pixel(buf, (y * w + x) * 4, sr, sg, sb, 0.85)

    write_png(os.path.join(IMAGES_DIR, filename), w, h, buf)


def generate_toolbar_texture(w: int = 1920, h: int = 140) -> None:
    """Cloak-Crimson & Astral-Void toolbar with comic halftone + Eldritch Gold / Agamotto Emerald trims."""
    buf = bytearray(w * h * 4)
    top = (34, 18, 28)   # Deep blend of Astral Void + Cloak Crimson
    bot = (20, 14, 28)   # Deep Astral Void
    for y in range(h):
        t = y / max(1, h - 1)
        r = top[0] * (1 - t) + bot[0] * t
        g = top[1] * (1 - t) + bot[1] * t
        b = top[2] * (1 - t) + bot[2] * t
        row = bytes([clamp(r), clamp(g), clamp(b), 255]) * w
        buf[y * w * 4 : (y + 1) * w * 4] = row

    add_benday_halftone(
        buf, w, h, spacing=12, max_radius=1.9, dot_rgb=CLOAK_CRIMSON, max_alpha=0.13, y_fade_mode="uniform"
    )

    for x in range(w):
        blend_pixel(buf, x * 4, *ELDRITCH_GOLD, 0.60)
        blend_pixel(buf, (w + x) * 4, *CLOAK_CRIMSON, 0.45)
        blend_pixel(buf, ((h - 2) * w + x) * 4, *AGAMOTTO_EMERALD, 0.30)
        blend_pixel(buf, ((h - 1) * w + x) * 4, 8, 7, 15, 0.90)

    write_png(os.path.join(IMAGES_DIR, "theme_toolbar.png"), w, h, buf)


def generate_tab_texture(
    filename: str,
    top_rgb: tuple[int, int, int],
    bot_rgb: tuple[int, int, int],
    dot_rgb: tuple[int, int, int],
    dot_alpha: float,
    highlight_rgb: tuple[int, int, int],
    highlight_alpha: float,
    w: int = 600,
    h: int = 80,
) -> None:
    buf = bytearray(w * h * 4)
    for y in range(h):
        t = y / max(1, h - 1)
        r = top_rgb[0] * (1 - t) + bot_rgb[0] * t
        g = top_rgb[1] * (1 - t) + bot_rgb[1] * t
        b = top_rgb[2] * (1 - t) + bot_rgb[2] * t
        row = bytes([clamp(r), clamp(g), clamp(b), 255]) * w
        buf[y * w * 4 : (y + 1) * w * 4] = row

    add_benday_halftone(
        buf, w, h, spacing=10, max_radius=1.8, dot_rgb=dot_rgb, max_alpha=dot_alpha, y_fade_mode="top"
    )

    hr, hg, hb = highlight_rgb
    for x in range(w):
        blend_pixel(buf, x * 4, hr, hg, hb, highlight_alpha)

    write_png(os.path.join(IMAGES_DIR, filename), w, h, buf)


def generate_window_control_bg(w: int = 120, h: int = 40) -> None:
    buf = bytearray(w * h * 4)
    for y in range(h):
        for x in range(w):
            dx = max(0.0, abs(x - w / 2) - (w / 2 - 14))
            dy = abs(y - h / 2)
            d = math.hypot(dx, dy)
            if d <= 13:
                blend_pixel(buf, (y * w + x) * 4, *ASTRAL_VOID, 0.65)
            elif d <= 14.5:
                blend_pixel(buf, (y * w + x) * 4, *ELDRITCH_GOLD, 0.40)
    write_png(os.path.join(IMAGES_DIR, "theme_window_control_background.png"), w, h, buf)


FONT_5X7 = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "C": ["01111", "10000", "10000", "10000", "10000", "10000", "01111"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "6": ["01110", "10000", "10000", "11110", "10001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "-": ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
    " ": ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
}


def draw_text(
    buf: bytearray, w: int, text: str, start_x: int, start_y: int, scale: int, rgb: tuple[int, int, int], alpha: float = 1.0
) -> None:
    r, g, b = rgb
    cx = start_x
    for ch in text:
        glyph = FONT_5X7.get(ch.upper(), FONT_5X7[" "])
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == "1":
                    for sy in range(scale):
                        for sx in range(scale):
                            px = cx + gx * scale + sx
                            py = start_y + gy * scale + sy
                            blend_pixel(buf, (py * w + px) * 4, r, g, b, alpha)
        cx += 6 * scale


def draw_sanctum_seal(buf: bytearray, w: int, cx: float, cy: float, radius: float, ring_rgb, eye_rgb) -> None:
    """Draw the iconic Sanctum Sanctorum Window of the Worlds / Vishanti seal."""
    rr, rg, rb = ring_rgb
    er, eg, eb = eye_rgb
    r_int = int(radius + 2)
    for y in range(int(cy - r_int), int(cy + r_int + 1)):
        for x in range(int(cx - r_int), int(cx + r_int + 1)):
            dx, dy = x - cx, y - cy
            d = math.hypot(dx, dy)
            # Outer ring
            if abs(d - radius) <= 1.2:
                blend_pixel(buf, (y * w + x) * 4, rr, rg, rb, 0.95)
            elif d < radius:
                # 4 curved hyperbolic spokes approximated via rotated hyperbolic curves |u*v|
                u = (dx + dy) / math.sqrt(2.0)
                v = (-dx + dy) / math.sqrt(2.0)
                band = radius * 0.22
                if abs(abs(u) - band) <= 0.85 or abs(abs(v) - band) <= 0.85:
                    blend_pixel(buf, (y * w + x) * 4, rr, rg, rb, 0.85)
                if d <= radius * 0.22:
                    blend_pixel(buf, (y * w + x) * 4, er, eg, eb, 0.9)


def generate_ntp_attribution(w: int = 264, h: int = 44) -> None:
    """Classic Marvel comic corner-box badge: SANCTUM // EARTH-616."""
    buf = bytearray(w * h * 4)

    for y in range(4, 40):
        for x in range(4, 260):
            if x < 44:
                blend_pixel(buf, (y * w + x) * 4, *CLOAK_CRIMSON, 0.96)
            else:
                blend_pixel(buf, (y * w + x) * 4, *ASTRAL_VOID, 0.92)

    for x in range(4, 260):
        for y in (4, 5, 38, 39):
            blend_pixel(buf, (y * w + x) * 4, 8, 7, 15, 1.0)
        blend_pixel(buf, (6 * w + x) * 4, *ELDRITCH_GOLD, 0.80)
        blend_pixel(buf, (37 * w + x) * 4, *ELDRITCH_GOLD, 0.80)
    for y in range(4, 40):
        for x in (4, 5, 43, 44, 258, 259):
            blend_pixel(buf, (y * w + x) * 4, 8, 7, 15, 1.0)

    draw_sanctum_seal(buf, w, 24, 22, 11.5, ELDRITCH_GOLD, AGAMOTTO_EMERALD)

    draw_text(buf, w, "SANCTUM", 56, 11, scale=2, rgb=(246, 232, 198), alpha=0.98)
    draw_text(buf, w, "EARTH-616", 56, 28, scale=1, rgb=AGAMOTTO_EMERALD, alpha=0.94)

    write_png(os.path.join(IMAGES_DIR, "theme_ntp_attribution.png"), w, h, buf)


def generate_extension_icon(size: int) -> None:
    """Generate Sorcerer Supreme Seal of the Vishanti + Eye of Agamotto emblem."""
    buf = bytearray(size * size * 4)
    c = (size - 1) / 2.0
    r_outer = size * 0.45

    for y in range(size):
        for x in range(size):
            dx = x - c
            dy = y - c
            d = math.hypot(dx, dy)
            if d > r_outer + 0.8:
                continue

            edge_cov = min(1.0, max(0.0, r_outer + 0.5 - d))
            norm = d / r_outer

            if norm > 0.90:
                r, g, b = (8, 7, 15)
            elif norm > 0.78:
                r, g, b = ELDRITCH_GOLD
            elif norm > 0.66:
                r, g, b = CLOAK_CRIMSON
            elif norm > 0.58:
                r, g, b = ELDRITCH_GOLD
            else:
                # Inner Astral Void with Sanctum Seal lines + Agamotto Emerald center
                r, g, b = ASTRAL_VOID
                # Four curved-looking inner cross bands
                u = abs(dx + dy) / math.sqrt(2.0)
                v = abs(-dx + dy) / math.sqrt(2.0)
                band = r_outer * 0.16
                thick = max(1.0, size * 0.032)
                if abs(u - band) <= thick or abs(v - band) <= thick:
                    r, g, b = ELDRITCH_GOLD
                if norm < 0.16:
                    r, g, b = AGAMOTTO_EMERALD

            blend_pixel(buf, (y * size + x) * 4, r, g, b, edge_cov)

    write_png(os.path.join(ICONS_DIR, f"icon{size}.png"), size, size, buf)


def main() -> None:
    print("Generating Sorcerer Supreme: Mystic Arts & Comics Chrome assets...")
    # 1. Window Frames
    generate_frame_texture(
        "theme_frame.png",
        base_top=ASTRAL_VOID,
        base_bot=ASTRAL_SLATE,
        dot_rgb=CLOAK_CRIMSON,
        dot_alpha=0.22,
        accent_primary=ELDRITCH_GOLD,
        accent_secondary=AGAMOTTO_EMERALD,
        accent_alpha=0.80,
    )
    generate_frame_texture(
        "theme_frame_inactive.png",
        base_top=(22, 21, 35),
        base_bot=(26, 25, 40),
        dot_rgb=MIRROR_CRYSTAL,
        dot_alpha=0.13,
        accent_primary=MIRROR_CRYSTAL,
        accent_secondary=ASTRAL_SLATE,
        accent_alpha=0.32,
    )
    generate_frame_texture(
        "theme_frame_incognito.png",
        base_top=(20, 12, 32),
        base_bot=(28, 16, 44),
        dot_rgb=DARK_DIM_VIOLET,
        dot_alpha=0.28,
        accent_primary=DARK_DIM_VIOLET,
        accent_secondary=AGAMOTTO_EMERALD,
        accent_alpha=0.85,
    )
    generate_frame_texture(
        "theme_frame_incognito_inactive.png",
        base_top=(26, 20, 36),
        base_bot=(30, 24, 42),
        dot_rgb=MIRROR_CRYSTAL,
        dot_alpha=0.12,
        accent_primary=DARK_DIM_VIOLET,
        accent_secondary=MIRROR_CRYSTAL,
        accent_alpha=0.32,
    )

    # 2. Frame Overlays
    generate_frame_overlay(
        "theme_frame_overlay.png",
        primary_rgb=ELDRITCH_GOLD,
        secondary_rgb=AGAMOTTO_EMERALD,
    )
    generate_frame_overlay(
        "theme_frame_overlay_incognito.png",
        primary_rgb=DARK_DIM_VIOLET,
        secondary_rgb=AGAMOTTO_EMERALD,
    )

    # 3. Toolbar
    generate_toolbar_texture()

    # 4. Background Tabs
    generate_tab_texture(
        "theme_tab_background.png",
        top_rgb=(18, 17, 32),
        bot_rgb=ASTRAL_SLATE,
        dot_rgb=AGAMOTTO_EMERALD,
        dot_alpha=0.11,
        highlight_rgb=CLOAK_CRIMSON,
        highlight_alpha=0.50,
    )
    generate_tab_texture(
        "theme_tab_background_inactive.png",
        top_rgb=(24, 23, 38),
        bot_rgb=(28, 27, 42),
        dot_rgb=MIRROR_CRYSTAL,
        dot_alpha=0.08,
        highlight_rgb=MIRROR_CRYSTAL,
        highlight_alpha=0.25,
    )
    generate_tab_texture(
        "theme_tab_background_incognito.png",
        top_rgb=(24, 15, 38),
        bot_rgb=(32, 19, 48),
        dot_rgb=DARK_DIM_VIOLET,
        dot_alpha=0.18,
        highlight_rgb=DARK_DIM_VIOLET,
        highlight_alpha=0.55,
    )
    generate_tab_texture(
        "theme_tab_background_incognito_inactive.png",
        top_rgb=(28, 22, 40),
        bot_rgb=(32, 26, 44),
        dot_rgb=MIRROR_CRYSTAL,
        dot_alpha=0.08,
        highlight_rgb=DARK_DIM_VIOLET,
        highlight_alpha=0.28,
    )

    # 5. Window control bg & NTP attribution badge
    generate_window_control_bg()
    generate_ntp_attribution()

    # 6. Extension icons (sync to both theme and newtab-extension)
    newtab_icons = os.path.join(NEWTAB_DIR, "icons")
    os.makedirs(newtab_icons, exist_ok=True)
    for sz in (16, 48, 128):
        generate_extension_icon(sz)
        shutil.copy2(
            os.path.join(ICONS_DIR, f"icon{sz}.png"),
            os.path.join(newtab_icons, f"icon{sz}.png"),
        )

    # Sync ntp_background.png into newtab-extension/assets/ if present
    src_bg = os.path.join(IMAGES_DIR, "ntp_background.png")
    dst_bg = os.path.join(NEWTAB_DIR, "assets", "ntp_background.png")
    if os.path.isfile(src_bg):
        os.makedirs(os.path.dirname(dst_bg), exist_ok=True)
        shutil.copy2(src_bg, dst_bg)

    print("Sorcerer Supreme theme assets generated and synced!")


if __name__ == "__main__":
    main()
