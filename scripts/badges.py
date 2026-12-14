#!/usr/bin/env python3
# ==============================================================================
#  File        : scripts/badges.py
#  Project     : eldermf/eldermf — GitHub profile README
#  Author      : Elder M. Fouraux (eldermf)
#  Description : Generates self-hosted Catppuccin badges (no dependency on
#                img.shields.io). Icons come from Simple Icons (CC0), cached
#                in scripts/icones.json.
#  Usage       : python3 scripts/badges.py   (writes into ./assets/badges)
#  Requires    : Pillow + DejaVu fonts (only to measure text widths)
#  Licence     : MIT
# ==============================================================================

import json
import re
import unicodedata
from pathlib import Path
from xml.sax.saxutils import escape

from PIL import ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "badges"
ICONS = json.loads((Path(__file__).parent / "icones.json").read_text())

FONT = "Verdana,'DejaVu Sans',Geneva,sans-serif"
_REG = ImageFont.truetype("DejaVuSans.ttf", 110)
_BOLD = ImageFont.truetype("DejaVuSans-Bold.ttf", 110)

BASE, TEXT = "#303446", "#c6d0f5"


def width(s, size, bold=False, spacing=0.0):
    f = _BOLD if bold else _REG
    return f.getlength(s) * size / 110 + spacing * len(s)


def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def icon(name, x, y, size, color):
    if name == "linkedin":
        return (f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="2.5" fill="{color}"/>'
                f'<text x="{x+size/2}" y="{y+size*0.8}" text-anchor="middle" font-family="{FONT}" '
                f'font-weight="700" font-size="{size*0.72:.1f}" fill="{BASE}">in</text>')
    if name == "mail":
        return (f'<g fill="none" stroke="{color}" stroke-width="1.6" stroke-linejoin="round">'
                f'<rect x="{x}" y="{y+2}" width="{size}" height="{size-4}" rx="1.5"/>'
                f'<path d="M{x} {y+2.5} L{x+size/2} {y+size/2+1} L{x+size} {y+2.5}"/></g>')
    if name == "globe":
        r = size / 2
        cx, cy = x + r, y + r
        return (f'<g fill="none" stroke="{color}" stroke-width="1.4"><circle cx="{cx}" cy="{cy}" r="{r-0.7}"/>'
                f'<ellipse cx="{cx}" cy="{cy}" rx="{r*0.45}" ry="{r-0.7}"/>'
                f'<path d="M{x+0.7} {cy} H{x+size-0.7}"/></g>')
    path = ICONS.get(name)
    if not path:
        return ""
    s = size / 24
    return f'<path transform="translate({x} {y}) scale({s:.4f})" fill="{color}" d="{path}"/>'


def big(label, message, color, logo=None):
    """'for-the-badge' style: dark label + coloured message, 28 px high."""
    h, fs, sp = 28, 10.5, 1.1
    label, message = label.upper(), message.upper()
    lw_text = width(label, fs, True, sp)
    mw_text = width(message, fs, True, sp)
    ico = 16 if logo else 0
    lw = 12 + ico + (7 if logo else 0) + lw_text + 12
    mw = 12 + mw_text + 12
    W = lw + mw
    ty = 18.3
    tx = 12 + ico + (7 if logo else 0)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{h}" viewBox="0 0 {W:.1f} {h}" role="img" aria-label="{escape(label)}: {escape(message)}">
<title>{escape(label)}: {escape(message)}</title>
<clipPath id="r"><rect width="{W:.1f}" height="{h}" rx="6"/></clipPath>
<g clip-path="url(#r)"><rect width="{lw:.1f}" height="{h}" fill="{BASE}"/><rect x="{lw:.1f}" width="{mw:.1f}" height="{h}" fill="{color}"/></g>
{icon(logo, 12, 6, 16, color) if logo else ""}
<g font-family="{FONT}" font-weight="700" font-size="{fs}" letter-spacing="{sp}">
<text x="{tx:.1f}" y="{ty}" fill="{TEXT}" textLength="{lw_text:.1f}">{escape(label)}</text>
<text x="{lw+12:.1f}" y="{ty}" fill="{BASE}" textLength="{mw_text:.1f}">{escape(message)}</text>
</g></svg>'''


def small(label, color, logo=None, message=None, label_bg=None):
    """Flat 22 px pill; one part (coloured) or two parts (dark label + colour)."""
    h, fs = 22, 11.5
    ico = 14 if logo else 0
    if message is None:
        tw = width(label, fs, True)
        W = 9 + ico + (5 if logo else 0) + tw + 9
        tx = 9 + ico + (5 if logo else 0)
        return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{h}" viewBox="0 0 {W:.1f} {h}" role="img" aria-label="{escape(label)}">
<title>{escape(label)}</title>
<rect width="{W:.1f}" height="{h}" rx="6" fill="{color}"/>
{icon(logo, 9, 4, 14, BASE) if logo else ""}
<text x="{tx:.1f}" y="15.2" font-family="{FONT}" font-weight="700" font-size="{fs}" fill="{BASE}" textLength="{tw:.1f}">{escape(label)}</text>
</svg>'''
    lt, mt = width(label, fs, True), width(message, fs)
    lw = 9 + ico + (5 if logo else 0) + lt + 8
    mw = 8 + mt + 9
    W = lw + mw
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{h}" viewBox="0 0 {W:.1f} {h}" role="img" aria-label="{escape(label)}: {escape(message)}">
<title>{escape(label)}: {escape(message)}</title>
<clipPath id="r"><rect width="{W:.1f}" height="{h}" rx="6"/></clipPath>
<g clip-path="url(#r)"><rect width="{lw:.1f}" height="{h}" fill="{label_bg or BASE}"/><rect x="{lw:.1f}" width="{mw:.1f}" height="{h}" fill="{color}"/></g>
{icon(logo, 9, 4, 14, color) if logo else ""}
<g font-family="{FONT}" font-size="{fs}">
<text x="{9 + ico + (5 if logo else 0):.1f}" y="15.2" fill="{TEXT}" font-weight="700" textLength="{lt:.1f}">{escape(label)}</text>
<text x="{lw+8:.1f}" y="15.2" fill="{BASE}" textLength="{mt:.1f}">{escape(message)}</text>
</g></svg>'''


# ── badge catalogue ──────────────────────────────────────────────────────────
BIG = [
    ("portfolio", "❯ portfólio", "eldermf.github.io", "#8caaee", "globe"),
    ("linkedin", "LinkedIn", "elder-m-fouraux", "#85c1dc", "linkedin"),
    ("email", "e-mail", "eldermf@bsd.com.br", "#ca9ee6", "mail"),
]
INFO = [
    ("status", "status", "disponível para projetos, estágios e freelas", "#a6d189", None),
    ("local", "Brasil", "remoto ou híbrido", "#ef9f76", None),
]
TECH = [
    ("Neovim", "#a6d189", "neovim"), ("Vim", "#81c8be", "vim"),
    ("fish shell", "#81c8be", "fish"), ("Starship", "#e78284", "starship"),
    ("Hyprland", "#99d1db", "hyprland"), ("CachyOS", "#a6d189", "archlinux"),
    ("kitty", "#e5c890", "gnometerminal"), ("NumPy", "#8caaee", "numpy"),
    ("SciPy", "#85c1dc", "scipy"), ("GNU Octave", "#ef9f76", "octave"),
    ("Scilab", "#babbf1", None), ("GeoGebra", "#ca9ee6", None),
    ("Chart.js", "#f4b8e4", "chartdotjs"),
    # project tags
    ("JS puro", "#e5c890", "javascript"), ("Supabase", "#a6d189", "supabase"),
    ("Edge Functions", "#ca9ee6", "deno"), ("HTML/CSS/JS", "#e78284", "html5"),
    ("Vercel", "#c6d0f5", "vercel"), ("Python", "#8caaee", "python"),
    ("NumPy/SciPy", "#85c1dc", "scipy"), ("DSP", "#99d1db", None),
    ("JavaScript", "#e5c890", "javascript"), ("Lua", "#babbf1", "lua"),
    ("Shell", "#81c8be", "gnubash"), ("Catppuccin", "#f4b8e4", None),
    ("Piper TTS", "#ef9f76", None),
]

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, l, m, c, logo in BIG:
        (OUT / f"{name}.svg").write_text(big(l, m, c, logo), encoding="utf-8")
    for name, l, m, c, logo in INFO:
        (OUT / f"{name}.svg").write_text(small(l, c, logo, m), encoding="utf-8")
    (OUT / "catppuccin-frappe.svg").write_text(small("Catppuccin", "#eebebe", None, "Frappé"), encoding="utf-8")
    for l, c, logo in TECH:
        (OUT / f"{slug(l)}.svg").write_text(small(l, c, logo), encoding="utf-8")
    print(len(list(OUT.glob('*.svg'))), "badges em", OUT)
