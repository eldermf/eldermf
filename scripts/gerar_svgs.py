#!/usr/bin/env python3
# ==============================================================================
#  File        : scripts/gerar_svgs.py
#  Project     : eldermf/eldermf — GitHub profile README
#  Author      : Elder M. Fouraux (eldermf)
#  Description : Generates the animated SVG artwork used in the profile README
#                (header, fastfetch card, timeline and footer), each in a
#                Catppuccin Frappé (dark) and Latte (light) variant.
#  Usage       : python3 scripts/gerar_svgs.py   (writes into ./assets)
#  Licence     : MIT
# ==============================================================================

import math
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "assets"

# ── Catppuccin palettes ──────────────────────────────────────────────────────
FRAPPE = dict(
    rosewater="#f2d5cf", flamingo="#eebebe", pink="#f4b8e4", mauve="#ca9ee6",
    red="#e78284", maroon="#ea999c", peach="#ef9f76", yellow="#e5c890",
    green="#a6d189", teal="#81c8be", sky="#99d1db", sapphire="#85c1dc",
    blue="#8caaee", lavender="#babbf1", text="#c6d0f5", subtext1="#b5bfe2",
    subtext0="#a5adce", overlay2="#949cbb", overlay1="#838ba7",
    overlay0="#737994", surface2="#626880", surface1="#51576d",
    surface0="#414559", base="#303446", mantle="#292c3c", crust="#232634",
)
LATTE = dict(
    rosewater="#dc8a78", flamingo="#dd7878", pink="#ea76cb", mauve="#8839ef",
    red="#d20f39", maroon="#e64553", peach="#fe640b", yellow="#df8e1d",
    green="#40a02b", teal="#179299", sky="#04a5e5", sapphire="#209fb5",
    blue="#1e66f5", lavender="#7287fd", text="#4c4f69", subtext1="#5c5f77",
    subtext0="#6c6f85", overlay2="#7c7f93", overlay1="#8c8fa1",
    overlay0="#9ca0b0", surface2="#acb0be", surface1="#bcc0cc",
    surface0="#ccd0da", base="#eff1f5", mantle="#e6e9ef", crust="#dce0e8",
)
THEMES = {"dark": FRAPPE, "light": LATTE}

MONO = ("'JetBrains Mono','JetBrainsMono Nerd Font','Fira Code','Cascadia Code',"
        "'SF Mono',Consolas,'DejaVu Sans Mono','Liberation Mono',monospace")
CW = 0.6  # average monospace glyph width (em)


def t(s: str) -> str:
    return escape(s)


def svg_open(w: int, h: int, title: str) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img" aria-label="{t(title)}">'
            f'<title>{t(title)}</title>')


def window(c, w, h, title):
    """Terminal window frame (kitty-like)."""
    return f'''
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="16" fill="{c['crust']}" stroke="{c['surface0']}" stroke-width="2"/>
  <path d="M1 17 a16 16 0 0 1 16 -16 H{w-17} a16 16 0 0 1 16 16 V40 H1 Z" fill="{c['mantle']}"/>
  <line x1="1" y1="40" x2="{w-1}" y2="40" stroke="{c['surface0']}" stroke-width="1.5"/>
  <circle cx="26" cy="21" r="6.5" fill="{c['red']}"/>
  <circle cx="48" cy="21" r="6.5" fill="{c['yellow']}"/>
  <circle cx="70" cy="21" r="6.5" fill="{c['green']}"/>
  <text x="{w/2}" y="26" text-anchor="middle" font-family="{MONO}" font-size="14" fill="{c['overlay1']}">{t(title)}</text>'''


def typing_anim(n_chars, x0, fs, dur, hold=0.45, erase_at=0.85):
    """Discrete keyframes for a typewriter effect: returns (values, keyTimes)."""
    cw = fs * CW
    type_end = hold * 0.8
    vals, kts = [], []
    for i in range(n_chars + 1):
        vals.append(i * cw)
        kts.append(type_end * i / n_chars)
    # hold full, then erase in a few steps
    erase_steps = 8
    for j in range(1, erase_steps + 1):
        vals.append(n_chars * cw * (1 - j / erase_steps))
        kts.append(erase_at + (0.97 - erase_at) * j / erase_steps)
    vals.append(0)
    kts.append(1)
    return vals, kts


# ── 1. Header ────────────────────────────────────────────────────────────────
def header(c, mode):
    W, H = 1300, 330
    o = [svg_open(W, H, "Elder M. Fouraux — Ciência, Linux & Código")]
    o.append(f'''<defs>
  <linearGradient id="nameGrad" x1="0" x2="1">
    <stop offset="0" stop-color="{c['mauve']}"/>
    <stop offset="0.5" stop-color="{c['blue']}"/>
    <stop offset="1" stop-color="{c['teal']}"/>
    <animate attributeName="x1" values="0;-1;0" dur="10s" repeatCount="indefinite"/>
    <animate attributeName="x2" values="1;0;1" dur="10s" repeatCount="indefinite"/>
  </linearGradient>
  <linearGradient id="sigGrad" x1="0" x2="1">
    <stop offset="0" stop-color="{c['sky']}"/>
    <stop offset="1" stop-color="{c['mauve']}"/>
  </linearGradient>
  <clipPath id="scope"><rect x="830" y="76" width="420" height="104" rx="6"/></clipPath>
  <pattern id="grid" width="21" height="21" patternUnits="userSpaceOnUse" x="830" y="76">
    <path d="M21 0 H0 V21" fill="none" stroke="{c['surface0']}" stroke-width="1"/>
  </pattern>
</defs>''')
    o.append(window(c, W, H, "elder@jarwis: ~ — fish"))

    # left: prompt + name + subtitle
    o.append(f'''
  <g font-family="{MONO}">
    <text x="48" y="92" font-size="20"><tspan fill="{c['green']}">❯</tspan><tspan fill="{c['text']}"> whoami</tspan></text>
    <text x="46" y="158" font-size="54" font-weight="800" fill="url(#nameGrad)">Elder M. Fouraux</text>
    <text x="48" y="198" font-size="19" fill="{c['subtext1']}">Químico <tspan fill="{c['overlay0']}">·</tspan> Instrumentação de Ensaios em Voo <tspan fill="{c['overlay0']}">·</tspan> Dev em formação</text>
    <text x="48" y="226" font-size="15" fill="{c['overlay1']}">B.Sc. Química (UFRJ) · Ciência da Computação + Bacharelado em Matemática (UNINTER)</text>
  </g>''')

    # typing line
    line = "echo $ROTA → química → eletrônica → aviação → código"
    fs = 18
    n = len(line)
    vals, kts = typing_anim(n, 72, fs, 9)
    tl = n * fs * CW
    v = ";".join(f"{x:.1f}" for x in vals)
    k = ";".join(f"{x:.4f}" for x in kts)
    vx = ";".join(f"{72 + x:.1f}" for x in vals)
    o.append(f'''
  <clipPath id="typeClip"><rect x="72" y="258" width="0" height="34">
    <animate attributeName="width" values="{v}" keyTimes="{k}" calcMode="discrete" dur="9s" repeatCount="indefinite"/>
  </rect></clipPath>
  <text x="48" y="282" font-family="{MONO}" font-size="{fs}" fill="{c['green']}">❯</text>
  <text x="72" y="282" font-family="{MONO}" font-size="{fs}" fill="{c['peach']}" textLength="{tl:.1f}" lengthAdjust="spacing" clip-path="url(#typeClip)">{t(line)}</text>
  <rect x="72" y="265" width="{fs*CW:.1f}" height="22" fill="{c['rosewater']}">
    <animate attributeName="x" values="{vx}" keyTimes="{k}" calcMode="discrete" dur="9s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/>
  </rect>''')

    # right: oscilloscope x(t)
    x0, w, yc, amp = 830, 420, 128, 26
    pts = []
    for i in range(0, 2 * w + 1, 2):
        u = i / w
        y = (math.sin(2 * math.pi * 2 * u) + 0.5 * math.sin(2 * math.pi * 6 * u)
             + math.sin(2 * math.pi * 10 * u) / 3)
        pts.append(f"{x0 + i:.0f},{yc - amp * y:.1f}")
    path = "M" + " L".join(pts)
    o.append(f'''
  <g font-family="{MONO}">
    <rect x="830" y="76" width="420" height="104" rx="6" fill="{c['base']}"/>
    <rect x="830" y="76" width="420" height="104" rx="6" fill="url(#grid)" opacity="0.7"/>
    <line x1="830" y1="{yc}" x2="1250" y2="{yc}" stroke="{c['surface1']}" stroke-dasharray="4 4"/>
    <g clip-path="url(#scope)">
      <path d="{path}" fill="none" stroke="url(#sigGrad)" stroke-width="2.6" stroke-linejoin="round">
        <animateTransform attributeName="transform" type="translate" from="0 0" to="-{w} 0" dur="5s" repeatCount="indefinite"/>
      </path>
    </g>
    <text x="838" y="70" font-size="13" fill="{c['overlay1']}">x(t) = sin 2πf₀t + ½ sin 6πf₀t + ⅓ sin 10πf₀t</text>
  </g>''')

    # spectrum |X(f)|
    sx0, sy, sw = 830, 290, 420
    o.append(f'''
  <g font-family="{MONO}">
    <rect x="830" y="196" width="420" height="104" rx="6" fill="{c['base']}"/>
    <line x1="842" y1="{sy}" x2="1240" y2="{sy}" stroke="{c['surface2']}" stroke-width="1.5"/>
    <text x="1242" y="216" text-anchor="end" font-size="13" fill="{c['overlay1']}">|X(f)|  ·  FFT</text>''')
    bins = 32
    bw = (sw - 30) / bins
    peaks = {4: (66, c['sky']), 12: (42, c['blue']), 20: (26, c['mauve'])}
    for b in range(bins):
        bx = 845 + b * bw
        if b in peaks:
            hgt, col = peaks[b]
            lo = hgt * 0.82
            o.append(f'''    <rect x="{bx:.1f}" width="{bw-3:.1f}" rx="2" fill="{col}" y="{sy-hgt}" height="{hgt}">
      <animate attributeName="height" values="{hgt};{lo:.1f};{hgt}" dur="{1.6 + b/40:.2f}s" repeatCount="indefinite"/>
      <animate attributeName="y" values="{sy-hgt};{sy-lo:.1f};{sy-hgt}" dur="{1.6 + b/40:.2f}s" repeatCount="indefinite"/>
    </rect>''')
        else:
            hgt = 3 + 4 * abs(math.sin(b * 1.7))
            o.append(f'    <rect x="{bx:.1f}" width="{bw-3:.1f}" rx="1.5" fill="{c["surface1"]}" y="{sy-hgt:.1f}" height="{hgt:.1f}">'
                     f'<animate attributeName="height" values="{hgt:.1f};{hgt*2:.1f};{hgt:.1f}" dur="{0.9 + (b % 5)/5:.1f}s" repeatCount="indefinite"/>'
                     f'<animate attributeName="y" values="{sy-hgt:.1f};{sy-2*hgt:.1f};{sy-hgt:.1f}" dur="{0.9 + (b % 5)/5:.1f}s" repeatCount="indefinite"/></rect>')
    o.append(f'''    <text x="{845 + 4*bw:.1f}" y="{sy-72}" font-size="11" fill="{c['sky']}">f₀</text>
    <text x="{845 + 12*bw - 4:.1f}" y="{sy-48}" font-size="11" fill="{c['blue']}">3f₀</text>
    <text x="{845 + 20*bw - 4:.1f}" y="{sy-32}" font-size="11" fill="{c['mauve']}">5f₀</text>
  </g>''')
    o.append("</svg>")
    (OUT / f"header-{mode}.svg").write_text("\n".join(o), encoding="utf-8")


# ── 2. fastfetch card ────────────────────────────────────────────────────────
INFO = [
    ("OS", "CachyOS · Arch Linux · Artix"),
    ("WM", "Hyprland · MangoWM · bspwm · Wayfire"),
    ("Shell", "fish + Starship"),
    ("Terminal", "kitty"),
    ("Editor", "Neovim · Vim (a IDE preferida)"),
    ("Tema", "Catppuccin Frappé / Latte"),
    ("Formação", "Bacharel em Química c/ Atribuições Tecnológicas — UFRJ"),
    ("Cursando", "Ciência da Computação + Bacharelado em Matemática — UNINTER"),
    ("Ofício", "Instrumentação de Ensaios em Voo — IPEV/DCTA"),
    ("Linguagens", "Python · Bash · fish · Lua · JavaScript · SQL · LaTeX"),
    ("Web/Dados", "Supabase · PostgreSQL · MySQL · Vercel · GitHub Pages"),
    ("Ciência", "Fourier/DSP · RF/EMI · Química Quântica · Pesq. Operacional"),
    ("Hobbies", "aviação · patins inline"),
    ("Uptime", "35 anos de ciência · 23 de GNU/Linux"),
]


def fastfetch(c, mode):
    W, H = 1300, 600
    o = [svg_open(W, H, "fastfetch — elder@jarwis")]
    keycols = [c['mauve'], c['blue'], c['sapphire'], c['teal'], c['green'],
               c['yellow'], c['peach'], c['red'], c['pink'], c['lavender'],
               c['sky'], c['flamingo'], c['rosewater']]
    o.append(f'''<defs>
  <linearGradient id="ring" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{c['mauve']}"/>
    <stop offset="0.5" stop-color="{c['blue']}"/>
    <stop offset="1" stop-color="{c['teal']}"/>
  </linearGradient>
  <radialGradient id="glow">
    <stop offset="0" stop-color="{c['sky']}" stop-opacity="1"/>
    <stop offset="1" stop-color="{c['sky']}" stop-opacity="0"/>
  </radialGradient>
</defs>''')
    o.append(window(c, W, H, "fastfetch — elder@jarwis"))

    # benzene ring
    cx, cy, R = 210, 300, 112
    v = [(cx + R * math.cos(math.radians(90 + 60 * i)),
          cy - R * math.sin(math.radians(90 + 60 * i))) for i in range(6)]
    hexpath = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in v) + " Z"
    o.append(f'  <path d="{hexpath}" fill="none" stroke="url(#ring)" stroke-width="5" stroke-linejoin="round"/>')
    # Kekulé double bonds (inner offset lines on alternate edges)
    for i in (0, 2, 4):
        (x1, y1), (x2, y2) = v[i], v[(i + 1) % 6]
        k = 0.78
        ix1, iy1 = cx + (x1 - cx) * k, cy + (y1 - cy) * k
        ix2, iy2 = cx + (x2 - cx) * k, cy + (y2 - cy) * k
        # shorten
        sx = (ix2 - ix1) * 0.12
        sy = (iy2 - iy1) * 0.12
        o.append(f'  <line x1="{ix1+sx:.1f}" y1="{iy1+sy:.1f}" x2="{ix2-sx:.1f}" y2="{iy2-sy:.1f}" stroke="{c["lavender"]}" stroke-width="4" stroke-linecap="round">'
                 f'<animate attributeName="opacity" values="1;0.15;1" dur="4s" repeatCount="indefinite"/></line>')
    # resonance: the alternate set fades in when the first fades out
    for i in (1, 3, 5):
        (x1, y1), (x2, y2) = v[i], v[(i + 1) % 6]
        k = 0.78
        ix1, iy1 = cx + (x1 - cx) * k, cy + (y1 - cy) * k
        ix2, iy2 = cx + (x2 - cx) * k, cy + (y2 - cy) * k
        sx = (ix2 - ix1) * 0.12
        sy = (iy2 - iy1) * 0.12
        o.append(f'  <line x1="{ix1+sx:.1f}" y1="{iy1+sy:.1f}" x2="{ix2-sx:.1f}" y2="{iy2-sy:.1f}" stroke="{c["lavender"]}" stroke-width="4" stroke-linecap="round" opacity="0.15">'
                 f'<animate attributeName="opacity" values="0.15;1;0.15" dur="4s" repeatCount="indefinite"/></line>')
    # C–H bonds and H labels
    for i, (x, y) in enumerate(v):
        dx, dy = (x - cx) / R, (y - cy) / R
        hx, hy = x + dx * 34, y + dy * 34
        o.append(f'  <line x1="{x+dx*8:.1f}" y1="{y+dy*8:.1f}" x2="{hx-dx*12:.1f}" y2="{hy-dy*12:.1f}" stroke="{c["overlay1"]}" stroke-width="2.5" stroke-linecap="round"/>')
        o.append(f'  <text x="{hx:.1f}" y="{hy+6:.1f}" text-anchor="middle" font-family="{MONO}" font-size="17" font-weight="700" fill="{c["subtext0"]}">H</text>')
    # π cloud
    o.append(f'''  <circle cx="{cx}" cy="{cy}" r="48" fill="none" stroke="{c['surface2']}" stroke-width="2" stroke-dasharray="6 8">
    <animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="18s" repeatCount="indefinite"/>
  </circle>''')
    orbit = f"M{cx+48},{cy} a48,48 0 1,1 -96,0 a48,48 0 1,1 96,0"
    for i, col in enumerate((c['sky'], c['mauve'], c['teal'])):
        o.append(f'''  <g>
    <circle r="14" fill="url(#glow)" opacity="0.45"/>
    <circle r="5" fill="{col}"/>
    <animateMotion path="{orbit}" dur="3.6s" begin="-{i*1.2:.1f}s" repeatCount="indefinite"/>
  </g>''')
    o.append(f'  <text x="{cx}" y="{cy+180}" text-anchor="middle" font-family="{MONO}" font-size="14" fill="{c["overlay1"]}">C₆H₆ · elétrons π deslocalizados</text>')

    # info block
    x, y0, step = 420, 92, 30
    o.append(f'''  <g font-family="{MONO}">
    <text x="{x}" y="{y0}" font-size="20" font-weight="700"><tspan fill="{c['mauve']}">elder</tspan><tspan fill="{c['text']}">@</tspan><tspan fill="{c['blue']}">jarwis</tspan></text>
    <text x="{x}" y="{y0+20}" font-size="16" fill="{c['surface2']}">{'─'*12}</text>''')
    for i, (k, val) in enumerate(INFO):
        yy = y0 + 50 + i * step
        o.append(f'''    <text x="{x}" y="{yy}" font-size="16"><tspan fill="{keycols[i % len(keycols)]}" font-weight="700">{t(k)}</tspan><tspan x="{x+130}" fill="{c['text']}">{t(val)}</tspan>
    </text>''')
    # colour blocks
    yb = y0 + 50 + len(INFO) * step + 2
    cols = [c['red'], c['peach'], c['yellow'], c['green'], c['teal'], c['sky'],
            c['blue'], c['lavender'], c['mauve'], c['pink'], c['flamingo'], c['rosewater']]
    for i, col in enumerate(cols):
        o.append(f'    <rect x="{x + i*38}" y="{yb}" width="32" height="18" rx="4" fill="{col}"/>')
    o.append("  </g>")
    o.append("</svg>")
    (OUT / f"fastfetch-{mode}.svg").write_text("\n".join(o), encoding="utf-8")


# ── 3. Timeline ──────────────────────────────────────────────────────────────
EVENTS = [
    ("1991", "Bacharelado em Química", "UFRJ · Atrib. Tecnológicas", "mauve"),
    ("1993", "Iniciação Científica", "Química Teórica · UFRJ", "pink"),
    ("1995", "VIII Simpósio Brasileiro", "de Química Teórica", "red"),
    ("1999", "Sargento Especialista", "em Eletrônica · EEAR", "peach"),
    ("2003", "Primeiro contato", "com GNU/Linux 🐧", "yellow"),
    ("2006", "Instrumentação de", "Ensaios em Voo · IPEV", "green"),
    ("2024", "Ciência da Computação", "UNINTER", "sapphire"),
    ("2025", "Bacharelado em Matemática", "UNINTER · monitor em 2026", "blue"),
]


def timeline(c, mode):
    W, H = 1300, 380
    o = [svg_open(W, H, "Trajetória de Elder M. Fouraux")]
    o.append(window(c, W, H, "history | trajetória"))
    ax_y, x0, x1 = 215, 135, 1165
    o.append(f'''  <defs>
    <linearGradient id="axis" gradientUnits="userSpaceOnUse" x1="{x0-30}" y1="0" x2="{x1+30}" y2="0">
      <stop offset="0" stop-color="{c['mauve']}"/>
      <stop offset="0.5" stop-color="{c['green']}"/>
      <stop offset="1" stop-color="{c['blue']}"/>
    </linearGradient>
  </defs>
  <line x1="{x0-30}" y1="{ax_y}" x2="{x1+30}" y2="{ax_y}" stroke="url(#axis)" stroke-width="4" stroke-linecap="round"/>''')
    n = len(EVENTS)
    gap = (x1 - x0) / (n - 1)
    for i, (yr, l1, l2, col) in enumerate(EVENTS):
        x = x0 + i * gap
        colr = c[col]
        up = i % 2 == 0
        ty = ax_y - 92 if up else ax_y + 62
        stem_y = ax_y - 26 if up else ax_y + 26
        o.append(f'''  <g font-family="{MONO}" text-anchor="middle">
    <line x1="{x:.1f}" y1="{ax_y}" x2="{x:.1f}" y2="{stem_y}" stroke="{colr}" stroke-width="2" stroke-dasharray="3 3"/>
    <circle cx="{x:.1f}" cy="{ax_y}" r="13" fill="{c['crust']}" stroke="{colr}" stroke-width="3"/>
    <circle cx="{x:.1f}" cy="{ax_y}" r="5" fill="{colr}">
      <animate attributeName="r" values="5;7;5" dur="2s" begin="{i*0.25:.2f}s" repeatCount="indefinite"/>
    </circle>
    <text x="{x:.1f}" y="{ty}" font-size="22" font-weight="800" fill="{colr}">{yr}</text>
    <text x="{x:.1f}" y="{ty+24}" font-size="13.5" fill="{c['text']}">{t(l1)}</text>
    <text x="{x:.1f}" y="{ty+42}" font-size="12.5" fill="{c['subtext0']}">{t(l2)}</text>
  </g>''')
    # paper plane flying along the axis
    o.append(f'''  <g>
    <path d="M-14,-9 L16,0 L-14,9 L-8,0 Z" fill="{c['text']}"/>
    <path d="M-8,0 L16,0" stroke="{c['crust']}" stroke-width="1.2"/>
    <animateMotion path="M{x0-30},{ax_y-14} C{x0+300},{ax_y-44} {x1-300},{ax_y+16} {x1+30},{ax_y-14}" dur="9s" rotate="auto" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.08;0.9;1" dur="9s" repeatCount="indefinite"/>
  </g>
  <text x="{W-30}" y="{H-22}" text-anchor="end" font-family="{MONO}" font-size="13" fill="{c['overlay0']}">❯ próximo: trabalhar com software, ciência e Linux_</text>''')
    o.append("</svg>")
    (OUT / f"timeline-{mode}.svg").write_text("\n".join(o), encoding="utf-8")


# ── 4. Footer ────────────────────────────────────────────────────────────────
def footer(c, mode):
    W, H = 1300, 140
    o = [svg_open(W, H, "Obrigado pela visita")]
    o.append(f'''<defs>
  <linearGradient id="wg" x1="0" x2="1">
    <stop offset="0" stop-color="{c['mauve']}"/>
    <stop offset="0.33" stop-color="{c['blue']}"/>
    <stop offset="0.66" stop-color="{c['teal']}"/>
    <stop offset="1" stop-color="{c['mauve']}"/>
  </linearGradient>
  <clipPath id="fc"><rect x="0" y="0" width="{W}" height="{H}"/></clipPath>
</defs>''')
    o.append(f'<g clip-path="url(#fc)">')
    for j, (amp, per, op, dur) in enumerate([(18, 650, 0.9, 7), (12, 433, 0.55, 5), (8, 325, 0.35, 4)]):
        pts = []
        for xx in range(0, 2 * W + 1, 4):
            pts.append(f"{xx},{70 + amp * math.sin(2 * math.pi * xx / per):.1f}")
        o.append(f'''  <path d="M{' L'.join(pts)}" fill="none" stroke="url(#wg)" stroke-width="{3 - j*0.7:.1f}" opacity="{op}">
    <animateTransform attributeName="transform" type="translate" from="0 0" to="-{W} 0" dur="{dur}s" repeatCount="indefinite"/>
  </path>''')
    o.append("</g>")
    o.append(f'''  <rect x="{W/2-230}" y="50" width="460" height="40" rx="20" fill="{c['base']}" stroke="{c['surface1']}"/>
  <text x="{W/2}" y="76" text-anchor="middle" font-family="{MONO}" font-size="16" fill="{c['text']}"><tspan fill="{c['green']}">❯</tspan> exit <tspan fill="{c['overlay0']}">#</tspan> <tspan fill="{c['subtext0']}">obrigado pela visita!</tspan></text>''')
    o.append("</svg>")
    (OUT / f"footer-{mode}.svg").write_text("\n".join(o), encoding="utf-8")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for mode, pal in THEMES.items():
        header(pal, mode)
        fastfetch(pal, mode)
        timeline(pal, mode)
        footer(pal, mode)
    print("SVGs gerados em", OUT)
