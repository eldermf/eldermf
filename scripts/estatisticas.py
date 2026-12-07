#!/usr/bin/env python3
# ==============================================================================
#  File        : scripts/estatisticas.py
#  Project     : eldermf/eldermf — GitHub profile README
#  Author      : Elder M. Fouraux (eldermf)
#  Description : Self-hosted replacement for github-readme-stats & friends.
#                Queries the GitHub GraphQL API and renders four animated
#                Catppuccin cards (stats, languages, streak, activity) in a
#                Frappé (dark) and a Latte (light) variant.
#  Usage       : GITHUB_TOKEN=... python3 scripts/estatisticas.py <user> <outdir>
#                python3 scripts/estatisticas.py --mock dados.json <outdir>
#  Licence     : MIT
# ==============================================================================

import datetime as dt
import json
import os
import sys
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

sys.path.insert(0, str(Path(__file__).parent))
from gerar_svgs import FRAPPE, LATTE, MONO  # noqa: E402

QUERY = """
query($login: String!) {
  user(login: $login) {
    name login
    followers { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
      totalCount
      nodes {
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name } }
        }
      }
    }
    contributionsCollection {
      totalCommitContributions
      restrictedContributionsCount
      totalPullRequestContributions
      totalIssueContributions
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}"""

# languages hidden from the card (editor/config files, not projects)
IGNORAR = {"Vim Script", "Vim script", "VimL", "Vim Snippet", "Emacs Lisp"}

MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]


def fetch(login, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json",
                 "User-Agent": "eldermf-profile-stats"},
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        data = json.load(r)
    if "errors" in data:
        raise SystemExit(f"GraphQL: {data['errors']}")
    return data["data"]["user"]


# ── data processing ──────────────────────────────────────────────────────────
def process(u):
    cc = u["contributionsCollection"]
    days = [(d["date"], d["contributionCount"])
            for w in cc["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    days.sort()
    # streaks
    longest = run = 0
    for _, n in days:
        run = run + 1 if n > 0 else 0
        longest = max(longest, run)
    cur = 0
    i = len(days) - 1
    if i >= 0 and days[i][1] == 0:   # today without contributions yet
        i -= 1
    while i >= 0 and days[i][1] > 0:
        cur += 1
        i -= 1
    langs = {}
    stars = 0
    for r in u["repositories"]["nodes"]:
        stars += r["stargazerCount"]
        for e in r["languages"]["edges"]:
            if e["node"]["name"] in IGNORAR:
                continue
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    total = sum(langs.values()) or 1
    top = sorted(langs.items(), key=lambda x: -x[1])[:8]
    return dict(
        stars=stars,
        commits=cc["totalCommitContributions"] + cc["restrictedContributionsCount"],
        prs=cc["totalPullRequestContributions"],
        issues=cc["totalIssueContributions"],
        repos=u["repositories"]["totalCount"],
        followers=u["followers"]["totalCount"],
        contribs=cc["contributionCalendar"]["totalContributions"],
        days=days, cur=cur, longest=longest,
        langs=[(n, s / total) for n, s in top],
        since=days[0][0] if days else "",
        active=sum(1 for _, n in days if n > 0),
    )


def fmt(n):
    return f"{n:,}".replace(",", ".")


def br_date(iso):
    d = dt.date.fromisoformat(iso)
    return f"{d.day:02d} {MESES[d.month-1]} {d.year}"


# ── shared frame ─────────────────────────────────────────────────────────────
def frame(c, W, H, title):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(title)}">
<title>{escape(title)}</title>
<style>
  .t {{ font-family: {MONO}; }}
</style>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="{c['crust']}" stroke="{c['surface0']}" stroke-width="2"/>
<path d="M1 15 a14 14 0 0 1 14 -14 H{W-15} a14 14 0 0 1 14 14 V36 H1 Z" fill="{c['mantle']}"/>
<line x1="1" y1="36" x2="{W-1}" y2="36" stroke="{c['surface0']}" stroke-width="1.5"/>
<circle cx="22" cy="19" r="5.5" fill="{c['red']}"/><circle cx="40" cy="19" r="5.5" fill="{c['yellow']}"/><circle cx="58" cy="19" r="5.5" fill="{c['green']}"/>
<text class="t" x="{W/2}" y="24" text-anchor="middle" font-size="13" fill="{c['overlay1']}">{escape(title)}</text>'''


def accents(c):
    return [c['mauve'], c['blue'], c['teal'], c['peach'], c['pink'], c['yellow'], c['sky'], c['green']]


# ── 1. stats card ────────────────────────────────────────────────────────────
def card_stats(c, s):
    W, H = 640, 260
    o = [frame(c, W, H, "gh api users/eldermf")]
    rows = [("★", "Estrelas recebidas", s['stars'], c['yellow']),
            ("◆", "Commits (12 meses)", s['commits'], c['mauve']),
            ("⇅", "Pull requests", s['prs'], c['blue']),
            ("●", "Issues", s['issues'], c['peach']),
            ("▣", "Repositórios públicos", s['repos'], c['teal']),
            ("♥", "Seguidores", s['followers'], c['pink'])]
    for i, (ic, label, val, col) in enumerate(rows):
        y = 74 + i * 30
        o.append(f'''<g class="t fade">
  <text x="30" y="{y}" font-size="15" fill="{col}">{ic}</text>
  <text x="54" y="{y}" font-size="15" fill="{c['subtext1']}">{escape(label)}</text>
  <text x="370" y="{y}" font-size="15" font-weight="700" text-anchor="end" fill="{c['text']}">{fmt(val)}</text>
</g>''')
    # ring
    cx, cy, r = 515, 148, 70
    circ = 2 * 3.14159 * r
    frac = s['active'] / max(len(s['days']), 1)
    off = circ * (1 - frac)
    o.append(f'''<defs><linearGradient id="rg" x1="0" y1="0" x2="1" y2="1">
  <stop offset="0" stop-color="{c['mauve']}"/><stop offset="1" stop-color="{c['blue']}"/></linearGradient></defs>
<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{c['surface0']}" stroke-width="10"/>
<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="url(#rg)" stroke-width="10" stroke-linecap="round"
  stroke-dasharray="{circ:.1f}" stroke-dashoffset="{off:.1f}" transform="rotate(-90 {cx} {cy})">
  <animate attributeName="stroke-dashoffset" from="{circ:.1f}" to="{off:.1f}" dur="1.6s" fill="freeze" calcMode="spline" keySplines="0.3 0 0.2 1"/>
</circle>
<text class="t" x="{cx}" y="{cy+6}" text-anchor="middle" font-size="30" font-weight="800" fill="{c['text']}">{fmt(s['contribs'])}</text>
<text class="t" x="{cx}" y="{cy+30}" text-anchor="middle" font-size="12" fill="{c['subtext0']}">contribuições</text>
<text class="t" x="{cx}" y="{cy+46}" text-anchor="middle" font-size="12" fill="{c['subtext0']}">no último ano</text>
<text class="t" x="{cx}" y="{cy+96}" text-anchor="middle" font-size="11" fill="{c['overlay1']}">anel: {s['active']} dias ativos</text>
</svg>''')
    return "\n".join(o)


# ── 2. languages card ────────────────────────────────────────────────────────
def card_langs(c, s):
    W, H = 640, 260
    o = [frame(c, W, H, "linguagens --top")]
    cols = accents(c)
    langs = s['langs'] or [("—", 1.0)]
    x0, bw, by = 30, 580, 62
    o.append(f'<clipPath id="bar"><rect x="{x0}" y="{by}" width="{bw}" height="14" rx="7"/></clipPath><g clip-path="url(#bar)">'
             f'<rect x="{x0}" y="{by}" width="{bw}" height="14" fill="{c["surface0"]}"/>')
    x = x0
    for i, (n, p) in enumerate(langs):
        w = bw * p
        d = i * 0.15
        o.append(f'<rect x="{x:.1f}" y="{by}" width="{w:.1f}" height="14" fill="{cols[i % 8]}">'
                 f'<animate attributeName="width" values="0;0;{w:.1f}" keyTimes="0;{d/(d+0.6):.3f};1" dur="{d+0.6:.2f}s" fill="freeze"/></rect>')
        x += w
    o.append("</g>")
    for i, (n, p) in enumerate(langs):
        col, row = i % 2, i // 2
        lx, ly = 34 + col * 300, 112 + row * 34
        o.append(f'''<g class="t fade">
  <circle cx="{lx+6}" cy="{ly-5}" r="6" fill="{cols[i % 8]}"/>
  <text x="{lx+22}" y="{ly}" font-size="15" fill="{c['text']}">{escape(n)}</text>
  <text x="{lx+260}" y="{ly}" font-size="14" text-anchor="end" fill="{c['subtext0']}">{p*100:.1f}%</text>
</g>''')
    o.append("</svg>")
    return "\n".join(o)


# ── 3. streak card ───────────────────────────────────────────────────────────
def card_streak(c, s):
    W, H = 1300, 210
    o = [frame(c, W, H, "streak — sequência de contribuições")]
    hoje = s['days'][-1][0] if s['days'] else dt.date.today().isoformat()
    cols = [(W * 1 / 6, fmt(s['contribs']), "Contribuições", f"{br_date(s['since'])} – hoje" if s['since'] else "", c['blue']),
            (W / 2, str(s['cur']), "Sequência atual", "dias seguidos", c['peach']),
            (W * 5 / 6, str(s['longest']), "Maior sequência", "no último ano", c['mauve'])]
    for i, (x, big, label, sub, col) in enumerate(cols):
        o.append(f'''<g class="t fade" text-anchor="middle">
  <text x="{x:.0f}" y="112" font-size="44" font-weight="800" fill="{c['text']}">{big}</text>
  <text x="{x:.0f}" y="146" font-size="16" font-weight="700" fill="{col}">{label}</text>
  <text x="{x:.0f}" y="170" font-size="13" fill="{c['subtext0']}">{escape(sub)}</text>
</g>''')
    # flame over the middle column
    fx = W / 2
    o.append(f'''<g transform="translate({fx-11:.0f} 44)">
  <path d="M11 0 C14 7 22 10 22 19 a11 11 0 0 1 -22 0 C0 12 6 9 7 3 C9 7 10 9 11 0 Z" fill="{c['peach']}">
    <animateTransform attributeName="transform" type="scale" values="1 1;1.04 0.96;1 1" dur="1.2s" repeatCount="indefinite"/>
  </path>
  <path d="M11 11 C13 15 16 17 16 21 a5 5 0 0 1 -10 0 C6 18 9 16 11 11 Z" fill="{c['yellow']}"/>
</g>
<line x1="{W/3:.0f}" y1="70" x2="{W/3:.0f}" y2="176" stroke="{c['surface0']}" stroke-width="2"/>
<line x1="{2*W/3:.0f}" y1="70" x2="{2*W/3:.0f}" y2="176" stroke="{c['surface0']}" stroke-width="2"/>
</svg>''')
    _ = hoje
    return "\n".join(o)


# ── 4. activity graph (last 31 days) ─────────────────────────────────────────
def card_activity(c, s):
    W, H = 1300, 340
    o = [frame(c, W, H, "git log --since='31 days ago' | contribuições por dia")]
    days = s['days'][-31:] or [(dt.date.today().isoformat(), 0)]
    mx = max(max(n for _, n in days), 4)
    x0, x1, y0, y1 = 70, 1260, 290, 70
    n = len(days)
    pts = []
    for i, (d, v) in enumerate(days):
        x = x0 + (x1 - x0) * i / max(n - 1, 1)
        y = y0 - (y0 - y1) * v / mx
        pts.append((x, y, d, v))
    # grid + y labels
    for k in range(5):
        val = mx * k / 4
        y = y0 - (y0 - y1) * k / 4
        o.append(f'<line x1="{x0}" y1="{y:.1f}" x2="{x1}" y2="{y:.1f}" stroke="{c["surface0"]}" stroke-dasharray="4 6"/>'
                 f'<text class="t" x="{x0-12}" y="{y+4:.1f}" text-anchor="end" font-size="12" fill="{c["overlay1"]}">{round(val)}</text>')
    line = " L".join(f"{x:.1f},{y:.1f}" for x, y, _, _ in pts)
    area = f"M{x0},{y0} L{line} L{x1},{y0} Z"
    o.append(f'''<defs>
  <linearGradient id="ag" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{c['blue']}" stop-opacity="0.45"/><stop offset="1" stop-color="{c['blue']}" stop-opacity="0"/>
  </linearGradient>
  <linearGradient id="lg" gradientUnits="userSpaceOnUse" x1="{x0}" y1="0" x2="{x1}" y2="0">
    <stop offset="0" stop-color="{c['teal']}"/><stop offset="0.5" stop-color="{c['blue']}"/><stop offset="1" stop-color="{c['mauve']}"/>
  </linearGradient>
  <clipPath id="reveal"><rect x="{x0-10}" y="40" width="{x1-x0+30}" height="{H}"><animate attributeName="width" from="0" to="{x1-x0+30}" dur="2s" fill="freeze"/></rect></clipPath>
</defs>
<g clip-path="url(#reveal)">
  <path d="{area}" fill="url(#ag)"/>
  <path d="M{line}" fill="none" stroke="url(#lg)" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/>''')
    for x, y, d, v in pts:
        o.append(f'  <circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="{c["crust"]}" stroke="{c["mauve"] if v else c["surface2"]}" stroke-width="2.5"><title>{br_date(d)}: {v}</title></circle>')
    o.append("</g>")
    for i, (x, _, d, _) in enumerate(pts):
        if i % 3 == 0 or i == n - 1:
            dd = dt.date.fromisoformat(d)
            o.append(f'<text class="t" x="{x:.1f}" y="{y0+24}" text-anchor="middle" font-size="12" fill="{c["overlay1"]}">{dd.day:02d}/{dd.month:02d}</text>')
    o.append("</svg>")
    return "\n".join(o)


def main():
    args = sys.argv[1:]
    if args and args[0] == "--mock":
        user = json.loads(Path(args[1]).read_text())
        out = Path(args[2])
    else:
        login, out = args[0], Path(args[1])
        user = fetch(login, os.environ["GITHUB_TOKEN"])
    s = process(user)
    out.mkdir(parents=True, exist_ok=True)
    for mode, pal in (("dark", FRAPPE), ("light", LATTE)):
        (out / f"stats-{mode}.svg").write_text(card_stats(pal, s), encoding="utf-8")
        (out / f"langs-{mode}.svg").write_text(card_langs(pal, s), encoding="utf-8")
        (out / f"streak-{mode}.svg").write_text(card_streak(pal, s), encoding="utf-8")
        (out / f"activity-{mode}.svg").write_text(card_activity(pal, s), encoding="utf-8")
    print(json.dumps({k: v for k, v in s.items() if k != "days"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
