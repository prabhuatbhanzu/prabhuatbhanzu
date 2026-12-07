#!/usr/bin/env python3
"""Build the animated Stack card (icons only) for light and dark themes.

Icon shapes come from scripts/stack_icons.json (Simple Icons, CC0). The shapes are
inlined, because GitHub does not load external images inside an SVG served via <img>.
Animations are SMIL, which GitHub renders the same way as the header's moving gradient.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "v3"
ICONS = json.loads((ROOT / "scripts" / "stack_icons.json").read_text())["icons"]

W = 2000
FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
THEMES = {
    "light": dict(panel="#FFFFFF", tile="#F3F7FC", border="#C9D4E3", text="#0A0F18", accent="#0B5FFF"),
    "dark": dict(panel="#0E1520", tile="#141C28", border="#2A3648", text="#FFFFFF", accent="#5EB1FF"),
}
COLS, TILE, GAP, ICON = 12, 128, 26, 60
TOP = 136


def _lum(hex_: str) -> float:
    def ch(v: int) -> float:
        c = v / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = (int(hex_[i : i + 2], 16) for i in (0, 2, 4))
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def _contrast(a: str, b: str) -> float:
    la, lb = sorted((_lum(a), _lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def _shade(hex_: str, f: float) -> str:
    return "".join(f"{max(0, min(255, round(int(hex_[i:i+2], 16) * f))):02X}" for i in (0, 2, 4))


def icon_color(hex_: str, theme: str, p: dict) -> str:
    bg = p["tile"].lstrip("#")
    if theme == "dark" and _contrast(hex_, bg) < 2.2:
        return "#E8EEF6"
    color = hex_
    while theme == "light" and _contrast(color, bg) < 1.9:
        color = _shade(color, 0.85)
    return "#" + color


def stack_svg(theme: str) -> str:
    p = THEMES[theme]
    rows = -(-len(ICONS) // COLS)
    grid_w = COLS * TILE + (COLS - 1) * GAP
    left = (W - grid_w) // 2
    h = TOP + rows * TILE + (rows - 1) * GAP + 56
    names = ", ".join(i["title"] for i in ICONS)
    s = ICON / 24
    off = (TILE - ICON) / 2
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" role="img" '
        f'aria-label="Stack: {names}" text-rendering="geometricPrecision" shape-rendering="geometricPrecision">',
        "<defs>",
        '<linearGradient id="sweep" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="{p["accent"]}" stop-opacity="0"/>'
        f'<stop offset="50%" stop-color="{p["accent"]}" stop-opacity="0.10"/>'
        f'<stop offset="100%" stop-color="{p["accent"]}" stop-opacity="0"/>'
        '<animateTransform attributeName="gradientTransform" type="translate" from="-1 0" to="1 0" dur="9s" repeatCount="indefinite"/>'
        "</linearGradient>",
        "</defs>",
        f'<rect width="{W}" height="{h}" rx="28" fill="{p["panel"]}" stroke="{p["border"]}"/>',
        f'<rect width="{W}" height="{h}" rx="28" fill="url(#sweep)"/>',
        f'<text x="64" y="72" fill="{p["text"]}" font-family="{FONT}" font-size="36" font-weight="600">Stack</text>',
        f'<rect x="64" y="92" width="84" height="6" rx="3" fill="{p["accent"]}">'
        '<animate attributeName="width" values="84;140;84" dur="6s" repeatCount="indefinite"/></rect>',
    ]
    for i, icon in enumerate(ICONS):
        r, c = divmod(i, COLS)
        x = left + c * (TILE + GAP)
        y = TOP + r * (TILE + GAP)
        color = icon_color(icon["hex"], theme, p)
        enter = 0.15 + i * 0.06  # staggered entrance
        wave = round((c * 0.18 + r * 0.35) % 3.6, 2)  # left-to-right float wave
        glow = round(i * 0.5, 2)  # highlight travels across the tiles
        parts += [
            f'<g opacity="0" transform="translate({x},{y})">',
            f'<animate attributeName="opacity" from="0" to="1" begin="{enter:.2f}s" dur="0.5s" fill="freeze"/>',
            f'<animateTransform attributeName="transform" type="translate" from="{x} {y + 28}" to="{x} {y}" '
            f'begin="{enter:.2f}s" dur="0.6s" calcMode="spline" keySplines="0.2 0.8 0.2 1" keyTimes="0;1" fill="freeze"/>',
            f'<rect width="{TILE}" height="{TILE}" rx="30" fill="{p["tile"]}" stroke="{p["border"]}" stroke-width="2">'
            f'<animate attributeName="stroke" values="{p["border"]};{color};{p["border"]};{p["border"]}" '
            f'keyTimes="0;0.06;0.14;1" dur="12s" begin="{glow}s" repeatCount="indefinite"/></rect>',
            f'<rect width="{TILE}" height="{TILE}" rx="30" fill="{color}" opacity="0">'
            f'<animate attributeName="opacity" values="0;0.12;0;0" keyTimes="0;0.06;0.14;1" '
            f'dur="12s" begin="{glow}s" repeatCount="indefinite"/></rect>',
            f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -7;0 0" '
            f'dur="3.6s" begin="{wave}s" repeatCount="indefinite" calcMode="spline" '
            f'keySplines="0.45 0 0.55 1;0.45 0 0.55 1" keyTimes="0;0.5;1"/>',
            f'<path transform="translate({off},{off}) scale({s:.4f})" fill="{color}" d="{icon["path"]}"/>',
            "</g>",
            "</g>",
        ]
    parts.append("</svg>")
    return "\n".join(parts)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for theme in THEMES:
        (OUT / f"stack-{theme}.svg").write_text(stack_svg(theme), encoding="utf-8")
    print("stack", len(ICONS), "icons")


if __name__ == "__main__":
    main()
