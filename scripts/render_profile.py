#!/usr/bin/env python3
"""Render the profile README panels as SVGs from live GitHub data.

Usage:  GITHUB_TOKEN=... python3 scripts/render_profile.py [out_dir]

Only public, non-fork repositories are read, so private repo names never
appear in the output. Standard library only.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import sys
import urllib.request
from html import escape
from pathlib import Path

USER = os.environ.get("PROFILE_USER", "HozaifaMoustafa")
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "dist")

# ---------------------------------------------------------------- identity
NAME = "Hozaifa"
ROLE = "Full-stack data scientist."
PITCH = [
    "I build data pipelines, machine-learning models and the",
    "web apps that put them in front of people.",
]
LOCATION = "Alexandria, Egypt"
STATUS = "open to collaboration"

STACK_ROWS = [
    ["Python", "SQL", "Pandas", "NumPy", "scikit-learn", "Jupyter", "PySpark",
     "Airflow", "dbt", "PostgreSQL", "Docker", "Google Cloud"],
    ["TypeScript", "JavaScript", "React", "Node.js", "Express", "Django",
     "Spring Boot", "MongoDB", "MySQL", "Linux", "LaTeX", "Claude Code"],
]

CHIPS = [  # (file, label, primary)
    ("chip-portfolio", "portfolio", True),
    ("chip-linkedin", "linkedin", False),
    ("chip-email", "email", False),
    ("chip-resume", "resume", False),
]

FEATURED = [  # (repo, category, display title, tech line)
    ("nyc-taxi-weather-pipeline", "DATA ENGINEERING", "NYC Taxi × Weather",
     "Airflow · dbt · PySpark · GCP"),
    ("personal-os", "TOOLING", "personal-os",
     "Python · Claude Code · 396 tests"),
    ("hozaifamoustafa-resume-latex", "OPEN SOURCE", "LaTeX Resume",
     "LaTeX · template"),
]
FEATURED_DESC = {
    "nyc-taxi-weather-pipeline": ["Taxi demand vs weather, from raw",
                                  "ingestion to a cloud warehouse."],
    "personal-os": ["A lane-based operating system for",
                    "students, run with Claude Code."],
    "hozaifamoustafa-resume-latex": ["The template behind my resume.",
                                     "Fork it and build yours."],
}

# ---------------------------------------------------------------- palette
BG = "#0A0A0A"
PANEL = "#0E0E0E"
LINE = "#1F1F1F"
TEXT = "#EDEDED"
MUTED = "#8A8A8A"
DIM = "#555555"
HEAT = ["#1B1B1B", "#2E2E2E", "#5C5C5C", "#9E9E9E", "#F2F2F2"]
LANG_SKIP = {"Jupyter Notebook"}  # saved outputs inflate byte counts
LANG_SHADES = ["#F2F2F2", "#B5B5B5", "#808080", "#575757", "#3A3A3A", "#262626"]

MONO = "'JetBrains Mono','SF Mono',SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"
SANS = "'Inter','Segoe UI','Helvetica Neue',Helvetica,Arial,sans-serif"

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
    return gql(QUERY, {"login": USER})["user"]


# ---------------------------------------------------------------- helpers
def x(s: str) -> str:
    return escape(str(s), quote=True)


def svg(w: int, h: int, body: str, label: str, style: str = "") -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-label="{x(label)}">'
        f"<style>.m{{font-family:{MONO}}}.s{{font-family:{SANS}}}{style}</style>"
        f"{body}</svg>\n"
    )


def panel(w: int, h: int) -> str:
    return (f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="14" '
            f'fill="{PANEL}" stroke="{LINE}"/>')


def label(n: str, text: str, x0: int = 28, y0: int = 38) -> str:
    return (f'<text x="{x0}" y="{y0}" class="m" font-size="11" fill="{DIM}" '
            f'letter-spacing="2.5">{n}</text>'
            f'<text x="{x0 + 26}" y="{y0}" class="m" font-size="11" fill="{MUTED}" '
            f'letter-spacing="2.5">{x(text)}</text>')


def mono_w(text: str, size: float) -> float:
    return len(text) * size * 0.6


def fmt_date(iso: str) -> str:
    d = dt.datetime.fromisoformat(iso.replace("Z", "+00:00"))
    return d.strftime("%d %b %Y").upper()


# ---------------------------------------------------------------- panels
def mark(cx: int, cy: int) -> str:
    """Scatter plot with a fitted line: the identity mark."""
    pts = [(-30, 22), (-22, 10), (-14, 16), (-8, 2), (0, 6), (6, -6),
           (14, -2), (20, -16), (28, -12), (-26, -8), (24, 14)]
    dots = "".join(
        f'<circle class="pt p{i % 4}" cx="{cx+px}" cy="{cy+py}" r="{3 if i < 9 else 2.2}" '
        f'fill="{TEXT if i < 9 else DIM}"/>' for i, (px, py) in enumerate(pts))
    return (
        f'<rect x="{cx-58}" y="{cy-58}" width="116" height="116" rx="22" '
        f'fill="{BG}" stroke="#2A2A2A"/>'
        f'<g stroke="#1C1C1C">'
        + "".join(f'<line x1="{cx-40+i*20}" y1="{cy-40}" x2="{cx-40+i*20}" y2="{cy+40}"/>' for i in range(5))
        + "".join(f'<line x1="{cx-40}" y1="{cy-40+i*20}" x2="{cx+40}" y2="{cy-40+i*20}"/>' for i in range(5))
        + f'</g><line class="fit" x1="{cx-38}" y1="{cy+24}" x2="{cx+38}" y2="{cy-22}" '
        f'stroke="{TEXT}" stroke-width="1.5" stroke-dasharray="100" stroke-dashoffset="100"/>'
        + dots
    )


def hero(user: dict) -> str:
    w, h = W, 210
    body = panel(w, h) + mark(98, 105)
    tx = 190
    body += (
        f'<text x="{tx}" y="56" class="m" font-size="11" fill="{MUTED}" letter-spacing="3">@{x(USER.upper())}</text>'
        f'<text x="{tx}" y="98" class="s" font-size="38" font-weight="700" fill="{TEXT}" letter-spacing="-1">'
        f'Hi, I’m {x(NAME)}.</text>'
        f'<text x="{tx}" y="126" class="s" font-size="16" font-weight="600" fill="{TEXT}">{x(ROLE)}</text>'
    )
    for i, line in enumerate(PITCH):
        body += f'<text x="{tx}" y="{150 + i*18}" class="s" font-size="13" fill="{MUTED}">{x(line)}</text>'
    body += (
        f'<circle class="live" cx="{tx+4}" cy="{184}" r="3.5" fill="{TEXT}"/>'
        f'<text x="{tx+14}" y="188" class="m" font-size="11" fill="{MUTED}">{x(LOCATION)}'
        f'<tspan fill="{DIM}">  ·  </tspan>{x(STATUS)}</text>'
    )
    repos = user["repositories"]
    stars = sum(r["stargazerCount"] for r in repos["nodes"])
    since = user["createdAt"][:4]
    facts = [("FOCUS", "data · ml · web"), ("PUBLIC REPOS", str(repos["totalCount"])),
             ("STARS EARNED", str(stars)), ("ON GITHUB", f"since {since}")]
    fx = 622
    body += f'<line x1="{fx-24}" y1="40" x2="{fx-24}" y2="{h-40}" stroke="{LINE}"/>'
    for i, (k, v) in enumerate(facts):
        y = 52 + i * 36
        body += (f'<text x="{fx}" y="{y}" class="m" font-size="9" fill="{DIM}" letter-spacing="2">{k}</text>'
                 f'<text x="{fx}" y="{y+14}" class="m" font-size="12" fill="{TEXT}">{x(v)}</text>')
    style = (
        ".fit{animation:draw 1.4s .2s ease-out forwards}"
        "@keyframes draw{to{stroke-dashoffset:0}}"
        ".pt{animation:pop 3.2s ease-in-out infinite}"
        ".p1{animation-delay:.4s}.p2{animation-delay:.8s}.p3{animation-delay:1.2s}"
        "@keyframes pop{0%,100%{opacity:1}50%{opacity:.35}}"
        ".live{animation:blink 1.6s steps(1) infinite}@keyframes blink{50%{opacity:.2}}"
    )
    return svg(w, h, body, f"Hi, I'm {NAME}. {ROLE}", style)


def chip(text: str, primary: bool) -> str:
    t = f"{text} ↗"
    w = int(mono_w(t, 12) + 32)
    h = 34
    fill, stroke, color = (TEXT, TEXT, BG) if primary else (PANEL, "#2A2A2A", TEXT)
    body = (f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="17" fill="{fill}" stroke="{stroke}"/>'
            f'<text x="{w/2}" y="21.5" text-anchor="middle" class="m" font-size="12" '
            f'fill="{color}" font-weight="600">{x(t)}</text>')
    return svg(w, h, body, text)


def stack() -> str:
    w, h = W, 150
    rows = ""
    for r, items in enumerate(STACK_ROWS):
        x0, parts = 0.0, []
        for it in items:
            cw = mono_w(it, 12) + 28
            parts.append(
                f'<rect x="{x0:.1f}" y="0" width="{cw:.1f}" height="30" rx="15" fill="{BG}" stroke="#262626"/>'
                f'<text x="{x0 + cw/2:.1f}" y="19.5" text-anchor="middle" class="m" font-size="12" fill="{TEXT}">{x(it)}</text>')
            x0 += cw + 10
        seq = "".join(parts)
        width = x0
        direction = "l" if r == 0 else "r"
        rows += (f'<g transform="translate(0 {62 + r*42})"><g class="{direction}" style="--w:{width:.1f}px">'
                 f'{seq}<g transform="translate({width:.1f} 0)">{seq}</g></g></g>')
    body = (panel(w, h) + label("01", "STACK")
            + f'<defs><linearGradient id="fade" x1="0" x2="1">'
              f'<stop offset="0" stop-color="{PANEL}"/><stop offset=".06" stop-color="{PANEL}" stop-opacity="0"/>'
              f'<stop offset=".94" stop-color="{PANEL}" stop-opacity="0"/><stop offset="1" stop-color="{PANEL}"/>'
              f'</linearGradient><clipPath id="c"><rect x="1" y="50" width="{w-2}" height="90"/></clipPath></defs>'
            + f'<g clip-path="url(#c)">{rows}</g>'
            + f'<rect x="1" y="50" width="{w-2}" height="90" fill="url(#fade)"/>')
    style = (".l{animation:l 40s linear infinite}.r{animation:r 40s linear infinite}"
             "@keyframes l{from{transform:translateX(0)}to{transform:translateX(calc(-1*var(--w)))}}"
             "@keyframes r{from{transform:translateX(calc(-1*var(--w)))}to{transform:translateX(0)}}")
    return svg(w, h, body, "Stack: " + ", ".join(sum(STACK_ROWS, [])), style)


def contributions(user: dict) -> str:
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

    w, h = W, 290
    cell, gap = 12, 3
    gx, gy = 28, 150
    weeks = cal["weeks"]
    grid, months, last_month = "", "", None
    for wi, wk in enumerate(weeks):
        for d in wk["contributionDays"]:
            lv = level(d["contributionCount"])
            grid += (f'<rect x="{gx + wi*(cell+gap)}" y="{gy + d["weekday"]*(cell+gap)}" '
                     f'width="{cell}" height="{cell}" rx="2.5" fill="{HEAT[lv]}"/>')
        m = wk["contributionDays"][0]["date"][5:7]
        if m != last_month and wi < len(weeks) - 2:
            name = dt.date(2000, int(m), 1).strftime("%b").upper()
            months += (f'<text x="{gx + wi*(cell+gap)}" y="{gy - 10}" class="m" font-size="9.5" '
                       f'fill="{DIM}">{name}</text>')
            last_month = m

    stats = [(str(current), "current", "day streak"), (str(longest), "longest", "day streak"),
             (str(active), "active", "days"), (str(busiest), "busiest", "day")]
    sx = 400
    stat_svg = ""
    for i, (v, a, b) in enumerate(stats):
        px = sx + i * 108
        stat_svg += (f'<text x="{px}" y="84" class="s" font-size="22" font-weight="700" fill="{TEXT}">{v}</text>'
                     f'<text x="{px}" y="100" class="m" font-size="9.5" fill="{MUTED}">{a}</text>'
                     f'<text x="{px}" y="112" class="m" font-size="9.5" fill="{DIM}">{b}</text>')
    legend = "".join(f'<rect x="{w - 28 - (5-i)*15}" y="{h-30}" width="11" height="11" rx="2" fill="{c}"/>'
                     for i, c in enumerate(HEAT))
    body = (panel(w, h) + label("02", "CONTRIBUTIONS")
            + f'<text x="28" y="96" class="s" font-size="46" font-weight="700" fill="{TEXT}" letter-spacing="-1.5">{total:,}</text>'
            + f'<text x="{28 + len(f"{total:,}")*26 + 10}" y="80" class="s" font-size="12" font-weight="600" fill="{TEXT}">contributions</text>'
            + f'<text x="{28 + len(f"{total:,}")*26 + 10}" y="96" class="m" font-size="10" fill="{MUTED}">in the last year</text>'
            + stat_svg + months + f'<g class="grid">{grid}</g>'
            + f'<text x="28" y="{h-20}" class="m" font-size="10" fill="{DIM}">@{x(USER)}</text>'
            + f'<text x="{w - 28 - 5*15 - 34}" y="{h-21}" class="m" font-size="9.5" fill="{DIM}">less</text>'
            + legend)
    style = ".grid{animation:in 1s ease-out both}@keyframes in{from{opacity:0}to{opacity:1}}"
    return svg(w, h, body, f"{total} contributions in the last year", style)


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

    w, h = HALF, 250
    bx, bw, by = 28, w - 56, 64
    bar, cx0 = "", 0.0
    for i, (_, v) in enumerate(rows):
        seg = bw * v / total
        bar += f'<rect x="{bx + cx0:.1f}" y="{by}" width="{max(seg - 2, 1):.1f}" height="8" rx="2" fill="{LANG_SHADES[i]}"/>'
        cx0 += seg
    lst = ""
    for i, (n, v) in enumerate(rows):
        y = 104 + i * 22
        lst += (f'<rect x="28" y="{y-8}" width="8" height="8" rx="2" fill="{LANG_SHADES[i]}" stroke="#333"/>'
                f'<text x="44" y="{y}" class="m" font-size="11.5" fill="{TEXT}">{x(n)}</text>'
                f'<text x="{w-28}" y="{y}" text-anchor="end" class="m" font-size="11" fill="{MUTED}">{100*v/total:.1f}%</text>')
    n_repos = user["repositories"]["totalCount"]
    body = (panel(w, h) + label("03", "LANGUAGES") + bar + lst
            + f'<text x="28" y="{h-20}" class="m" font-size="9.5" fill="{DIM}">by code size across {n_repos} public repos · notebooks excluded</text>')
    return svg(w, h, body, "Languages: " + ", ".join(n for n, _ in rows))


def recent(user: dict) -> str:
    repos = [r for r in user["repositories"]["nodes"] if r["name"].lower() != USER.lower()][:4]
    w, h = HALF, 250
    items = ""
    for i, r in enumerate(repos):
        y = 76 + i * 44
        lang = (r["primaryLanguage"] or {}).get("name", "—")
        name = r["name"] if len(r["name"]) <= 30 else r["name"][:29] + "…"
        items += (f'<text x="28" y="{y}" class="s" font-size="13" font-weight="600" fill="{TEXT}">{x(name)}</text>'
                  f'<text x="28" y="{y+16}" class="m" font-size="10" fill="{MUTED}">{x(lang)}</text>'
                  f'<text x="{w-28}" y="{y}" text-anchor="end" class="m" font-size="10" fill="{MUTED}">{fmt_date(r["pushedAt"])}</text>')
        if i < len(repos) - 1:
            items += f'<line x1="28" y1="{y+28}" x2="{w-28}" y2="{y+28}" stroke="{LINE}"/>'
    body = panel(w, h) + label("04", "RECENTLY PUSHED") + items
    return svg(w, h, body, "Recently pushed: " + ", ".join(r["name"] for r in repos))


def section(n: str, text: str) -> str:
    w, h = W, 44
    body = (f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="12" fill="{PANEL}" stroke="{LINE}"/>'
            + label(n, text, 28, 27)
            + f'<line x1="{60 + mono_w(text, 11) + 10 + len(text)*2.5}" y1="23" x2="{w-28}" y2="23" stroke="{LINE}"/>')
    return svg(w, h, body, text.title())


def project(i: int, repo: dict | None, name: str, cat: str, title: str, tech: str) -> str:
    w, h = THIRD, 190
    stars = repo["stargazerCount"] if repo else 0
    desc = FEATURED_DESC.get(name, [])
    body = (panel(w, h)
            + f'<text x="22" y="36" class="m" font-size="10" fill="{DIM}" letter-spacing="2">0{i}</text>'
            + f'<text x="46" y="36" class="m" font-size="10" fill="{MUTED}" letter-spacing="2">{x(cat)}</text>'
            + f'<text x="{w-22}" y="36" text-anchor="end" class="m" font-size="12" fill="{TEXT}">↗</text>'
            + f'<text x="22" y="74" class="s" font-size="18" font-weight="700" fill="{TEXT}" letter-spacing="-.3">{x(title)}</text>')
    for j, line in enumerate(desc):
        body += f'<text x="22" y="{100 + j*17}" class="s" font-size="12" fill="{MUTED}">{x(line)}</text>'
    body += (f'<line x1="22" y1="{h-46}" x2="{w-22}" y2="{h-46}" stroke="{LINE}"/>'
             f'<text x="22" y="{h-22}" class="m" font-size="10" fill="{MUTED}">{x(tech)}</text>'
             f'<text x="{w-22}" y="{h-22}" text-anchor="end" class="m" font-size="10" fill="{TEXT}">★ {stars}</text>')
    return svg(w, h, body, f"{title}: {' '.join(desc)}")


def footer() -> str:
    w, h = W, 40
    body = (f'<line x1="0" y1="20" x2="{w/2-200}" y2="20" stroke="{LINE}"/>'
            f'<line x1="{w/2+200}" y1="20" x2="{w}" y2="20" stroke="{LINE}"/>'
            f'<text x="{w/2}" y="24" text-anchor="middle" class="m" font-size="10.5" fill="{DIM}" '
            f'letter-spacing="2">UPDATED {dt.date.today().strftime("%d %b %Y").upper()} · THANKS FOR VISITING</text>')
    return svg(w, h, body, "Thanks for visiting")


# ---------------------------------------------------------------- main
def main() -> None:
    user = fetch()
    OUT.mkdir(parents=True, exist_ok=True)
    by_name = {r["name"]: r for r in user["repositories"]["nodes"]}
    files = {
        "hero.svg": hero(user),
        "stack.svg": stack(),
        "contributions.svg": contributions(user),
        "languages.svg": languages(user),
        "recent.svg": recent(user),
        "section-work.svg": section("05", "SELECTED WORK"),
        "footer.svg": footer(),
    }
    for f, text, primary in CHIPS:
        files[f + ".svg"] = chip(text, primary)
    for i, (name, cat, title, tech) in enumerate(FEATURED, 1):
        files[f"project-{i}.svg"] = project(i, by_name.get(name), name, cat, title, tech)
    for f, content in files.items():
        (OUT / f).write_text(content, encoding="utf-8")
    print(f"wrote {len(files)} files to {OUT}/")


if __name__ == "__main__":
    main()
