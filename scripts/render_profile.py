#!/usr/bin/env python3
"""Render the profile README panels as SVGs from live GitHub data.

Usage:  GITHUB_TOKEN=... python3 scripts/render_profile.py [out_dir]

Every panel is written twice: `<name>.svg` (night, the default) and
`<name>-light.svg` (for GitHub's light theme, picked by <picture> in the README).

Only public, non-fork repositories are read, so private repo names never
appear in the output. Standard library only.

For an offline preview, set PROFILE_FIXTURE to a JSON file shaped like the
GraphQL `user` object instead of setting GITHUB_TOKEN.
"""
from __future__ import annotations

import base64
import datetime as dt
import http.client
import json
import os
import re
import sys
import urllib.request
from html import escape
from pathlib import Path

USER = os.environ.get("PROFILE_USER", "HozaifaMoustafa")
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "dist")
ROOT = Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------- identity
NAME = "Hozaifa Moustafa"
TAGLINE = "Data, from pipeline to production."
PITCH = [
    "I build data pipelines, machine-learning models and the",
    "web apps that put them in front of people.",
]
LOCATION = "Alexandria · raised in KSA"
STATUS = "open to collaboration"
FOCUS = "data · ml · web"

STACK_ROWS = [
    ["Python", "SQL", "Pandas", "NumPy", "scikit-learn", "Jupyter", "PySpark",
     "Airflow", "dbt", "Databricks", "Kafka", "PostgreSQL", "Docker"],
    ["TypeScript", "JavaScript", "React", "Node.js", "Express", "Django",
     "Spring Boot", "MongoDB", "MySQL", "Linux", "LaTeX", "Claude Code"],
]

CHIPS = [  # (file, label, primary)
    ("chip-portfolio", "Portfolio", True),
    ("chip-linkedin", "LinkedIn", False),
    ("chip-email", "Email", False),
    ("chip-resume", "Resume", False),
]

FEATURED = [  # (repo, category, display title, tech line)
    ("nyc-taxi-weather-pipeline", "Data engineering", "NYC Taxi × Weather",
     "Airflow · dbt · Databricks"),
    ("personal-os", "Tooling", "personal-os",
     "Python · Claude Code · 396 tests"),
    ("hozaifamoustafa-resume-latex", "Open source", "LaTeX Resume",
     "LaTeX · template"),
]
FEATURED_DESC = {
    "nyc-taxi-weather-pipeline": ["Taxi demand vs weather, from raw",
                                  "files to a public dashboard."],
    "personal-os": ["A lane-based operating system for",
                    "students, run with Claude Code."],
    "hozaifamoustafa-resume-latex": ["The template behind my resume.",
                                     "Fork it and build yours."],
}

# ---------------------------------------------------------------- palette
# Desert Night (see brand/README.md). One accent: feather blue.
THEMES = {
    "": dict(  # night
        PANEL="#13162e", LINE="#2a2f57", TEXT="#f4efe2", MUTED="#a3a5c6", DIM="#6f72a0",
        ACCENT="#6f9bea", CHIP="#181c3a", DUST="#5c5f8f", MARK="mark-night.svg", MARK_SMALL="mark-small-night.svg",
        # contribution stars by level: (radius, color, opacity)
        STARS=[(1.3, "#6f72a0", .55), (2.2, "#4f86e0", .7), (3.0, "#4f86e0", 1),
               (3.8, "#9ec0f5", 1), (4.8, "#f4efe2", 1)],
        LANG=["#4f86e0", "#d9c7a0", "#a3a5c6", "#6f72a0", "#454a80", "#2f3462"],
    ),
    "-light": dict(
        PANEL="#f4efe2", LINE="#e2dccd", TEXT="#13162e", MUTED="#5f6283", DIM="#9a9cb5",
        ACCENT="#2f62b8", CHIP="#ede7da", DUST="#c9c4d6", MARK="mark-light.svg", MARK_SMALL="mark-small-light.svg",
        STARS=[(1.3, "#b9b4c9", .8), (2.2, "#9db6e3", 1), (3.0, "#5f88d0", 1),
               (3.8, "#2f62b8", 1), (4.8, "#13162e", 1)],
        LANG=["#2f62b8", "#a8895a", "#5f6283", "#9a9cb5", "#c9c4d6", "#dcd6c8"],
    ),
}
T: dict = {}
LANG_SKIP = {"Jupyter Notebook"}  # saved outputs inflate byte counts

MONO = "'JetBrains Mono','SF Mono',SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"
SANS = "'Inter','Segoe UI','Helvetica Neue',Helvetica,Arial,sans-serif"
SERIF = "FrauncesD,'Iowan Old Style',Georgia,serif"
FONT = base64.b64encode((ROOT / "scripts/fonts/Fraunces-Display-subset.woff2").read_bytes()).decode()

W = 840          # full panel width
HALF = 412       # half panel width (two per row)
THIRD = 272      # project card width (three per row)


# ---------------------------------------------------------------- data
def gql(query: str, variables: dict) -> dict:
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        sys.exit("GITHUB_TOKEN is not set")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {token}",
                 "User-Agent": "profile-readme-renderer"},
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        body = json.load(r)
    if body.get("errors"):
        sys.exit(f"GraphQL error: {body['errors']}")
    return body["data"]


QUERY = """
query($login: String!) {
  user(login: $login) {
    createdAt
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount weekday } }
      }
    }
    repositories(first: 100, privacy: PUBLIC, isFork: false,
                 ownerAffiliations: OWNER,
                 orderBy: {field: PUSHED_AT, direction: DESC}) {
      totalCount
      nodes {
        name description pushedAt stargazerCount
        primaryLanguage { name }
        languages(first: 20, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name } }
        }
      }
    }
  }
}
"""


def fetch() -> dict:
    fixture = os.environ.get("PROFILE_FIXTURE")
    if fixture:
        return json.loads(Path(fixture).read_text())
    return gql(QUERY, {"login": USER})["user"]


# ---------------------------------------------------------------- GitRanks
# gitranks.com publishes the ranks only as a badge image whose text is drawn as outlines. We take those
# outlines (ranks and labels) and set them in our own panel, so the numbers are always GitRanks' own.
# The badge's avatar and logo are left out. No numbers are stored or guessed here.
RANKS_BADGE = f"https://gitranks.com/badge/user/{USER}/profile-card.svg"
RANKS_PUBLISHED = f"https://raw.githubusercontent.com/{USER}/{USER}/identity/"
UA = {"User-Agent": "profile-readme-renderer"}


def get_text(url: str) -> str:
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return r.read(1_000_000).decode("utf-8")


def parse_ranks(badge: str) -> list[tuple[str, str]]:
    """[(rank outline, label outline), ...] from the badge's dark half: worldwide first, then the rest."""
    start = badge.index('<g class="d">')
    paths = re.findall(r'<path fill="#[0-9a-f]{6}" d="([MLQCHVZ0-9 .,-]+)"', badge[start:])
    # site name, login, then rank/label pairs
    texts = paths[2:]
    if not 2 <= len(texts) <= 8 or len(texts) % 2:
        raise ValueError(f"unexpected badge layout: {len(paths)} text outlines")
    return list(zip(texts[::2], texts[1::2]))


def fetch_ranks() -> list[tuple[str, str]] | None:
    fixture = os.environ.get("RANKS_FIXTURE")
    try:
        return parse_ranks(Path(fixture).read_text() if fixture else get_text(RANKS_BADGE))
    except (OSError, ValueError, http.client.HTTPException) as e:  # URLError is an OSError
        print(f"::warning::GitRanks badge not read ({e}); keeping the last published panel")
        return None


def bounds(d: str) -> tuple[float, float, float, float]:
    """x0, y0, x1, y1 of an outline (absolute M/L/Q/C points)."""
    if re.search("[HV]", d):
        raise ValueError("unexpected path commands")
    n = [float(v) for v in re.findall(r"-?[0-9.]+", d)]
    return min(n[::2]), min(n[1::2]), max(n[::2]), max(n[1::2])


# ---------------------------------------------------------------- helpers
def x(s: str) -> str:
    return escape(str(s), quote=True)


def svg(w: int, h: int, body: str, label: str, style: str = "", serif: bool = False) -> str:
    font = (f"@font-face{{font-family:FrauncesD;font-weight:600;"
            f"src:url(data:font/woff2;base64,{FONT}) format('woff2')}}") if serif else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-label="{x(label)}">'
        f"<style>{font}.m{{font-family:{MONO}}}.s{{font-family:{SANS}}}"
        f".f{{font-family:{SERIF};font-weight:600}}{style}</style>"
        f"{body}</svg>\n"
    )


def panel(w: int, h: int) -> str:
    return (f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="16" '
            f'fill="{T["PANEL"]}" stroke="{T["LINE"]}"/>')


def heading(text: str, x0: int = 28, y0: int = 44) -> str:
    return f'<text x="{x0}" y="{y0}" class="f" font-size="21" fill="{T["TEXT"]}">{x(text)}</text>'


def dust(points) -> str:
    return "".join(f'<circle cx="{px}" cy="{py}" r="{r}" fill="{T["DUST"]}"/>' for px, py, r in points)


def mono_w(text: str, size: float) -> float:
    return len(text) * size * 0.6


def sans_w(text: str, size: float) -> float:
    return len(text) * size * 0.56


def fmt_date(iso: str) -> str:
    d = dt.datetime.fromisoformat(iso.replace("Z", "+00:00"))
    return f"{d.day} {d.strftime('%b %Y')}"


def mark(x0: float, y0: float, size: float, bare: bool = False, small: bool = False) -> str:
    """The brand mark from brand/, placed as a nested SVG."""
    src = (ROOT / "brand" / T["MARK_SMALL" if small else "MARK"]).read_text()
    inner = src[src.index(">") + 1:src.rindex("</svg>")]
    if bare:  # drop the background square and its dust stars
        inner = re.sub(r'^<rect[^>]*/>(<circle[^>]*r="[34]"[^>]*/>)*', "", inner)
    return f'<svg x="{x0}" y="{y0}" width="{size}" height="{size}" viewBox="0 0 600 600">{inner}</svg>'


# ---------------------------------------------------------------- panels
def hero(user: dict) -> str:
    w, h = W, 236
    box = 172
    body = panel(w, h) + dust([(620, 30, 1.4), (812, 112, 1.2), (560, 214, 1.1), (180, 220, 1)])
    body += (f'<rect x="28" y="{(h-box)/2}" width="{box}" height="{box}" rx="26" fill="{T["PANEL"]}" stroke="{T["LINE"]}"/>'
             + mark(28, (h - box) / 2, box))
    tx = 228
    body += (
        f'<text x="{tx}" y="62" class="s" font-size="12.5" fill="{T["MUTED"]}">@{x(USER.lower())}</text>'
        f'<text x="{tx-2}" y="106" class="f" font-size="40" fill="{T["TEXT"]}" letter-spacing="-.5">{x(NAME)}</text>'
        f'<text x="{tx}" y="136" class="s" font-size="16" font-weight="600" fill="{T["ACCENT"]}">{x(TAGLINE)}</text>'
    )
    for i, line in enumerate(PITCH):
        body += f'<text x="{tx}" y="{162 + i*19}" class="s" font-size="13.5" fill="{T["MUTED"]}">{x(line)}</text>'
    body += (f'<text x="{tx}" y="{208}" class="s" font-size="12" fill="{T["DIM"]}">{x(LOCATION)}'
             f'<tspan>  ·  </tspan><tspan fill="{T["MUTED"]}">{x(STATUS)}</tspan></text>')
    repos = user["repositories"]
    stars = sum(r["stargazerCount"] for r in repos["nodes"])
    since = user["createdAt"][:4]
    facts = [("Focus", FOCUS), ("Public repos", str(repos["totalCount"])),
             ("Stars earned", str(stars)), ("On GitHub", f"since {since}")]
    fx = 660
    body += f'<line x1="{fx-26}" y1="44" x2="{fx-26}" y2="{h-44}" stroke="{T["LINE"]}"/>'
    for i, (k, v) in enumerate(facts):
        y = 58 + i * 42
        body += (f'<text x="{fx}" y="{y}" class="s" font-size="11" fill="{T["DIM"]}">{k}</text>'
                 f'<text x="{fx}" y="{y+19}" class="f" font-size="17" fill="{T["TEXT"]}">{x(v)}</text>')
    return svg(w, h, body, f"{NAME}. {TAGLINE} {' '.join(PITCH)}", serif=True)


def chip(text: str, primary: bool) -> str:
    t = f"{text} ↗"
    w = int(sans_w(t, 13) + 36)
    h = 36
    fill, stroke, color = ((T["TEXT"], T["TEXT"], T["PANEL"]) if primary
                           else (T["PANEL"], T["LINE"], T["TEXT"]))
    body = (f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="18" fill="{fill}" stroke="{stroke}"/>'
            f'<text x="{w/2}" y="22.5" text-anchor="middle" class="s" font-size="13" '
            f'fill="{color}" font-weight="600">{x(t)}</text>')
    return svg(w, h, body, text)


def stack() -> str:
    w, h = W, 160
    rows = ""
    for r, items in enumerate(STACK_ROWS):
        x0, parts = 0.0, []
        for it in items:
            cw = mono_w(it, 12) + 28
            parts.append(
                f'<rect x="{x0:.1f}" y="0" width="{cw:.1f}" height="30" rx="15" fill="{T["CHIP"]}" stroke="{T["LINE"]}"/>'
                f'<text x="{x0 + cw/2:.1f}" y="19.5" text-anchor="middle" class="m" font-size="12" fill="{T["TEXT"]}">{x(it)}</text>')
            x0 += cw + 10
        seq = "".join(parts)
        width = x0
        direction = "l" if r == 0 else "r"
        rows += (f'<g transform="translate(0 {70 + r*42})"><g class="{direction}" style="--w:{width:.1f}px">'
                 f'{seq}<g transform="translate({width:.1f} 0)">{seq}</g></g></g>')
    body = (panel(w, h) + heading("Stack")
            + f'<defs><linearGradient id="fade" x1="0" x2="1">'
              f'<stop offset="0" stop-color="{T["PANEL"]}"/><stop offset=".06" stop-color="{T["PANEL"]}" stop-opacity="0"/>'
              f'<stop offset=".94" stop-color="{T["PANEL"]}" stop-opacity="0"/><stop offset="1" stop-color="{T["PANEL"]}"/>'
              f'</linearGradient><clipPath id="c"><rect x="1" y="58" width="{w-2}" height="90"/></clipPath></defs>'
            + f'<g clip-path="url(#c)">{rows}</g>'
            + f'<rect x="1" y="58" width="{w-2}" height="90" fill="url(#fade)"/>')
    style = (".l{animation:l 40s linear infinite}.r{animation:r 40s linear infinite}"
             "@keyframes l{from{transform:translateX(0)}to{transform:translateX(calc(-1*var(--w)))}}"
             "@keyframes r{from{transform:translateX(calc(-1*var(--w)))}to{transform:translateX(0)}}")
    return svg(w, h, body, "Stack: " + ", ".join(sum(STACK_ROWS, [])), style, serif=True)


def contributions(user: dict) -> str:
    """The contribution calendar drawn as a night sky: one star per day."""
    cal = user["contributionsCollection"]["contributionCalendar"]
    days = [d for wk in cal["weeks"] for d in wk["contributionDays"]]
    counts = [d["contributionCount"] for d in days]
    total = cal["totalContributions"]
    active = sum(1 for c in counts if c > 0)
    busiest = max(counts) if counts else 0
    longest = cur = 0
    for c in counts:
        cur = cur + 1 if c > 0 else 0
        longest = max(longest, cur)
    current = 0
    for i, c in enumerate(reversed(counts)):
        if c > 0:
            current += 1
        elif i == 0:   # today may still be empty
            continue
        else:
            break

    nz = sorted(c for c in counts if c > 0)
    q = [nz[int(len(nz) * f)] for f in (0.25, 0.5, 0.75)] if nz else [1, 2, 3]

    def level(c: int) -> int:
        if c == 0:
            return 0
        return 1 + sum(c > t for t in q)

    def star(cx: float, cy: float, lv: int, cls: str = "") -> str:
        r, col, op = T["STARS"][lv]
        c = f' class="{cls}"' if cls else ""
        return f'<circle{c} cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{col}" opacity="{op}"/>'

    w, h = W, 300
    step = 15
    gx, gy = 34, 162
    weeks = cal["weeks"]
    grid, months, last_month = "", "", None
    for wi, wk in enumerate(weeks):
        for d in wk["contributionDays"]:
            lv = level(d["contributionCount"])
            grid += star(gx + wi * step, gy + d["weekday"] * step, lv,
                         f"tw t{(wi + d['weekday']) % 3}" if lv == 4 else "")
        m = wk["contributionDays"][0]["date"][5:7]
        if m != last_month and wi < len(weeks) - 2:
            name = dt.date(2000, int(m), 1).strftime("%b")
            months += (f'<text x="{gx + wi*step - 4}" y="{gy - 16}" class="s" font-size="10" '
                       f'fill="{T["DIM"]}">{name}</text>')
            last_month = m

    stats = [(str(current), "current streak"), (str(longest), "longest streak"),
             (str(active), "active days"), (str(busiest), "busiest day")]
    sx = 420
    stat_svg = ""
    for i, (v, a) in enumerate(stats):
        px = sx + i * 102
        stat_svg += (f'<text x="{px}" y="92" class="f" font-size="24" fill="{T["TEXT"]}">{v}</text>'
                     f'<text x="{px}" y="110" class="s" font-size="11" fill="{T["MUTED"]}">{a}</text>')
    legend = "".join(star(w - 34 - (4 - i) * 15, h - 25, i) for i in range(5))
    tw = len(f"{total:,}") * 27
    body = (panel(w, h) + heading("Contributions")
            + f'<text x="28" y="104" class="f" font-size="48" fill="{T["TEXT"]}" letter-spacing="-1">{total:,}</text>'
            + f'<text x="{36 + tw}" y="90" class="s" font-size="12.5" font-weight="600" fill="{T["TEXT"]}">contributions</text>'
            + f'<text x="{36 + tw}" y="106" class="s" font-size="11" fill="{T["MUTED"]}">in the last year</text>'
            + stat_svg + months + f'<g class="grid">{grid}</g>'
            + f'<text x="28" y="{h-21}" class="s" font-size="11" fill="{T["DIM"]}">One star per day. Brighter means busier.</text>'
            + legend)
    style = (".grid{animation:in 1.2s ease-out both}@keyframes in{from{opacity:0}to{opacity:1}}"
             ".tw{animation:tw 3.6s ease-in-out infinite}.t1{animation-delay:1.2s}.t2{animation-delay:2.4s}"
             "@keyframes tw{0%,100%{opacity:1}50%{opacity:.45}}")
    return svg(w, h, body, f"{total} contributions in the last year", style, serif=True)


def outline(d: str, px: float, baseline: float, scale: float, base: float, color: str) -> str:
    """Draw a badge outline at px, with its own baseline (`base`) moved to `baseline`."""
    x0 = bounds(d)[0]
    return (f'<path transform="translate({px:.2f} {baseline:.2f}) scale({scale:.4f}) '
            f'translate({-x0:.2f} {-base:.2f})" fill="{color}" d="{d}"/>')


def ranks(items: list[tuple[str, str]] | None) -> str:
    """GitHub ranks from GitRanks, one column per rank."""
    w, h = W, 172
    today = dt.date.today()
    note = f"From gitranks.com, updated {fmt_date(today.isoformat())}" if items else "See my live ranks on gitranks.com"
    body = (panel(w, h) + dust([(330, 26, 1.2), (520, 40, 1), (806, 96, 1.2)]) + heading("GitHub ranks")
            + f'<text x="{w-28}" y="42" text-anchor="end" class="s" font-size="13" fill="{T["MUTED"]}">↗</text>')
    items = items or []
    col = (w - 56) / max(len(items), 1)
    for i, (rank, label) in enumerate(items):
        px = 28 + i * col
        # digits sit between the '#' top and the baseline; the first contour is the '#', which has no descender
        hash_ = rank[:rank.index("Z") + 1]
        base = bounds(hash_)[3]
        scale = 24 / (base - bounds(hash_)[1])
        # labels: the first letter always sits on the baseline
        lx0, _, lx1, _ = bounds(label)
        lbase = bounds(label[:label.index("Z") + 1])[3]
        lscale = min(1.15, (col - 24) / (lx1 - lx0))
        body += outline(rank, px, 104, scale, base, T["TEXT"])
        body += outline(label, px, 126, lscale, lbase, T["MUTED"])
        if i:
            body += f'<line x1="{px-24:.1f}" y1="76" x2="{px-24:.1f}" y2="130" stroke="{T["LINE"]}"/>'
    body += f'<text x="28" y="{h-16}" class="s" font-size="11" fill="{T["DIM"]}">{x(note)}</text>'
    return svg(w, h, body, "GitHub ranks from GitRanks", serif=True)


def languages(user: dict) -> str:
    repos = user["repositories"]["nodes"]
    sizes: dict[str, int] = {}
    for r in repos:
        for e in r["languages"]["edges"]:
            if e["node"]["name"] in LANG_SKIP:
                continue
            sizes[e["node"]["name"]] = sizes.get(e["node"]["name"], 0) + e["size"]
    total = sum(sizes.values()) or 1
    top = sorted(sizes.items(), key=lambda kv: -kv[1])[:5]
    other = total - sum(v for _, v in top)
    rows = top + ([("Other", other)] if other > 0 else [])

    w, h = HALF, 262
    bx, bw, by = 28, w - 56, 68
    bar, cx0 = "", 0.0
    for i, (_, v) in enumerate(rows):
        seg = bw * v / total
        bar += f'<rect x="{bx + cx0:.1f}" y="{by}" width="{max(seg - 3, 1):.1f}" height="8" rx="4" fill="{T["LANG"][i]}"/>'
        cx0 += seg
    lst = ""
    for i, (n, v) in enumerate(rows):
        y = 110 + i * 22
        lst += (f'<circle cx="32" cy="{y-4}" r="4" fill="{T["LANG"][i]}"/>'
                f'<text x="46" y="{y}" class="s" font-size="12.5" fill="{T["TEXT"]}">{x(n)}</text>'
                f'<text x="{w-28}" y="{y}" text-anchor="end" class="m" font-size="11" fill="{T["MUTED"]}">{100*v/total:.1f}%</text>')
    n_repos = user["repositories"]["totalCount"]
    body = (panel(w, h) + heading("Languages") + bar + lst
            + f'<text x="28" y="{h-22}" class="s" font-size="11" fill="{T["DIM"]}">By code size across {n_repos} public repos, notebooks excluded</text>')
    return svg(w, h, body, "Languages: " + ", ".join(n for n, _ in rows), serif=True)


def recent(user: dict) -> str:
    repos = [r for r in user["repositories"]["nodes"] if r["name"].lower() != USER.lower()][:4]
    w, h = HALF, 262
    items = ""
    for i, r in enumerate(repos):
        y = 82 + i * 45
        lang = (r["primaryLanguage"] or {}).get("name", "—")
        name = r["name"] if len(r["name"]) <= 30 else r["name"][:29] + "…"
        items += (f'<text x="28" y="{y}" class="s" font-size="13.5" font-weight="600" fill="{T["TEXT"]}">{x(name)}</text>'
                  f'<text x="28" y="{y+17}" class="s" font-size="11" fill="{T["MUTED"]}">{x(lang)}</text>'
                  f'<text x="{w-28}" y="{y}" text-anchor="end" class="s" font-size="11" fill="{T["MUTED"]}">{fmt_date(r["pushedAt"])}</text>')
        if i < len(repos) - 1:
            items += f'<line x1="28" y1="{y+29}" x2="{w-28}" y2="{y+29}" stroke="{T["LINE"]}"/>'
    body = panel(w, h) + heading("Recently pushed") + items
    return svg(w, h, body, "Recently pushed: " + ", ".join(r["name"] for r in repos), serif=True)


def section(text: str) -> str:
    w, h = W, 52
    tw = len(text) * 11
    body = (f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="14" fill="{T["PANEL"]}" stroke="{T["LINE"]}"/>'
            + heading(text, 28, 33)
            + f'<line x1="{40 + tw}" y1="26" x2="{w-28}" y2="26" stroke="{T["LINE"]}"/>')
    return svg(w, h, body, text, serif=True)


def project(repo: dict | None, name: str, cat: str, title: str, tech: str) -> str:
    w, h = THIRD, 200
    stars = repo["stargazerCount"] if repo else 0
    desc = FEATURED_DESC.get(name, [])
    body = (panel(w, h)
            + f'<text x="22" y="38" class="s" font-size="12" font-weight="600" fill="{T["ACCENT"]}">{x(cat)}</text>'
            + f'<text x="{w-22}" y="38" text-anchor="end" class="s" font-size="13" fill="{T["MUTED"]}">↗</text>'
            + f'<text x="22" y="76" class="f" font-size="21" fill="{T["TEXT"]}">{x(title)}</text>')
    for j, line in enumerate(desc):
        body += f'<text x="22" y="{103 + j*18}" class="s" font-size="12.5" fill="{T["MUTED"]}">{x(line)}</text>'
    body += (f'<line x1="22" y1="{h-48}" x2="{w-22}" y2="{h-48}" stroke="{T["LINE"]}"/>'
             f'<text x="22" y="{h-22}" class="m" font-size="10.5" fill="{T["MUTED"]}">{x(tech)}</text>'
             f'<text x="{w-22}" y="{h-22}" text-anchor="end" class="s" font-size="11.5" fill="{T["TEXT"]}">★ {stars}</text>')
    return svg(w, h, body, f"{title}: {' '.join(desc)}", serif=True)


def footer() -> str:
    w, h = W, 44
    text = f"Updated {dt.date.today().day} {dt.date.today().strftime('%b %Y')} · thanks for visiting"
    tw = sans_w(text, 11.5)
    body = (f'<line x1="0" y1="22" x2="{w/2 - tw/2 - 44}" y2="22" stroke="{T["LINE"]}"/>'
            f'<line x1="{w/2 + tw/2 + 22}" y1="22" x2="{w}" y2="22" stroke="{T["LINE"]}"/>'
            + mark(w / 2 - tw / 2 - 34, 8, 28, bare=True, small=True)
            + f'<text x="{w/2 + 6}" y="26" text-anchor="middle" class="s" font-size="11.5" '
              f'fill="{T["DIM"]}">{x(text)}</text>')
    return svg(w, h, body, "Thanks for visiting")


# ---------------------------------------------------------------- main
def main() -> None:
    user = fetch()
    rank_items = fetch_ranks()
    OUT.mkdir(parents=True, exist_ok=True)
    by_name = {r["name"]: r for r in user["repositories"]["nodes"]}
    n = 0
    for suffix, theme in THEMES.items():
        T.clear()
        T.update(theme)
        files = {
            "hero": hero(user),
            "stack": stack(),
            "contributions": contributions(user),
            "languages": languages(user),
            "recent": recent(user),
            "section-work": section("Selected work"),
            "footer": footer(),
        }
        files["ranks"] = ranks(rank_items)
        if rank_items is None:  # keep yesterday's panel, with its own date, when there is one
            try:
                files["ranks"] = get_text(f"{RANKS_PUBLISHED}ranks{suffix}.svg")
            except (OSError, http.client.HTTPException):
                pass
        for f, text, primary in CHIPS:
            files[f] = chip(text, primary)
        for i, (name, cat, title, tech) in enumerate(FEATURED, 1):
            files[f"project-{i}"] = project(by_name.get(name), name, cat, title, tech)
        for f, content in files.items():
            (OUT / f"{f}{suffix}.svg").write_text(content, encoding="utf-8")
            n += 1
    print(f"wrote {n} files to {OUT}/")


if __name__ == "__main__":
    main()
