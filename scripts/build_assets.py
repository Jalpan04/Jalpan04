#!/usr/bin/env python3
"""
Moebius-inspired README asset generator.

Produces hero, repos, and stack SVGs in light and dark themes.
"""
import itertools
import json
import math
import os
import random
import urllib.request
from datetime import datetime, timezone

USERNAME = os.environ.get("GITHUB_ACTOR", "Jalpan04")
TOKEN = os.environ.get("GITHUB_TOKEN", "")

# --------------------------------------------------------------------------- #
#  THEMES
# --------------------------------------------------------------------------- #
THEMES = {
    "light": {
        "bg": "#F4EFE6",
        "panel": "#FAF7F2",
        "strip": "#E6D5B8",
        "frame": "#1D1B26",
        "ink": "#1D1B26",
        "text": "#1D1B26",
        "muted": "#5C5852",
        "sky_top": "#76C7D0",
        "sky_bot": "#FBE3C4",
        "sun": "#EC8670",
        "ring": "#F2C47E",
        "far": "#CFAEAA",
        "mid": "#DE9C78",
        "near": "#C9775B",
        "g1": "#EBCB9F",
        "g2": "#DCA976",
        "g3": "#C78D5D",
        "shadow": "#4B3A63",
        "stars": 0,
        "accents": ["#D95D43", "#3D8B8B", "#81B29A", "#9B89B3", "#D9A05B", "#5C768D"],
    },
    "dark": {
        "bg": "#161A2E",
        "panel": "#1E2440",
        "strip": "#2B3252",
        "frame": "#EAE2D3",
        "ink": "#05060F",
        "text": "#EAE2D3",
        "muted": "#A39E93",
        "sky_top": "#0A0D2B",
        "sky_bot": "#D56B7C",
        "sun": "#F4AA8A",
        "ring": "#E9CBA4",
        "far": "#6D5C92",
        "mid": "#625A94",
        "near": "#4A4379",
        "g1": "#5E4C78",
        "g2": "#483C66",
        "g3": "#332C52",
        "shadow": "#04050D",
        "stars": 1,
        "accents": ["#E07A5F", "#4EA8A8", "#81B29A", "#B09EC9", "#E2B06E", "#7592AD"],
    },
}

TOP_REPOS = [
    ("ayoitssmit", "DocRAFT"),
    ("Jalpan04", "Shilp-Sahi"),
    ("Jalpan04", "FedMedDx"),
    ("Jalpan04", "aspisengine"),
    ("Jalpan04", "hashi"),
    ("Jalpan04", "ojas"),
]

# Fallback data in case the script is run locally without a GITHUB_TOKEN
FALLBACK_DATA = {
    "repos": [
        {
            "owner": "ayoitssmit",
            "name": "DocRAFT",
            "desc": "Local-first multimodal RAG with Docling, Qdrant, and Granite Vision.",
            "lang": "Python",
            "stars": 0,
            "commits": 148,
        },
        {
            "owner": "Jalpan04",
            "name": "Shilp-Sahi",
            "desc": "Architectural site analysis, GIS automation, and Archicad BIM workflows.",
            "lang": "Python",
            "stars": 0,
            "commits": 40,
        },
        {
            "owner": "Jalpan04",
            "name": "FedMedDx",
            "desc": "Federated learning for multi-modal medical diagnostics with Grad-CAM.",
            "lang": "Python",
            "stars": 0,
            "commits": 35,
        },
        {
            "owner": "Jalpan04",
            "name": "aspisengine",
            "desc": "Minimalist Python-based 2D game engine with ECS and Pymunk physics.",
            "lang": "Python",
            "stars": 0,
            "commits": 55,
        },
        {
            "owner": "Jalpan04",
            "name": "hashi",
            "desc": "Local-first Android and PC personal capture and archive pipeline.",
            "lang": "Rust",
            "stars": 0,
            "commits": 76,
        },
        {
            "owner": "Jalpan04",
            "name": "ojas",
            "desc": "Local-first autonomous AI developer agent powered by LangGraph and Ollama.",
            "lang": "Python",
            "stars": 0,
            "commits": 41,
        },
    ],
    "languages": [
        ("Python", 42.5),
        ("Rust", 23.0),
        ("C++", 15.5),
        ("TypeScript", 10.0),
        ("C", 5.0),
        ("Shell", 4.0),
    ],
}

MONO = "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace"
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"


# --------------------------------------------------------------------------- #
#  GITHUB DATA
# --------------------------------------------------------------------------- #
def fetch_github_data():
    if not TOKEN:
        return FALLBACK_DATA

    repo_aliases = "\n".join(
        f'  r{idx}: repository(owner: "{owner}", name: "{name}") {{\n'
        f'    name\n'
        f'    owner {{ login }}\n'
        f'    description\n'
        f'    stargazerCount\n'
        f'    primaryLanguage {{ name }}\n'
        f'    defaultBranchRef {{\n'
        f'      target {{ ... on Commit {{ history {{ totalCount }} }} }}\n'
        f'    }}\n'
        f'  }}'
        for idx, (owner, name) in enumerate(TOP_REPOS)
    )

    query = f"""
    query($login: String!) {{
      user(login: $login) {{
        repositories(first: 40, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC, orderBy: {{field: PUSHED_AT, direction: DESC}}) {{
          nodes {{
            name
            languages(first: 6, orderBy: {{field: SIZE, direction: DESC}}) {{
              edges {{ size node {{ name }} }}
            }}
          }}
        }}
      }}
{repo_aliases}
    }}
    """
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": {"login": USERNAME}}).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {TOKEN}",
            "Content-Type": "application/json",
            "User-Agent": "Moebius-Readme-Generator",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
    except Exception:
        return FALLBACK_DATA

    data_root = payload.get("data") or {}
    nodes = data_root.get("user", {}).get("repositories", {}).get("nodes", [])

    lang_bytes = {}
    for repo in nodes:
        if repo["name"].lower() == USERNAME.lower():
            continue
        for edge in repo.get("languages", {}).get("edges", []):
            lname = edge["node"]["name"]
            if lname in ("HTML", "CSS", "Jupyter Notebook", "Makefile"):
                continue
            lang_bytes[lname] = lang_bytes.get(lname, 0) + edge["size"]

    top_repos = []
    for idx, (owner, name) in enumerate(TOP_REPOS):
        fb = FALLBACK_DATA["repos"][idx]
        rnode = data_root.get(f"r{idx}")
        if not rnode:
            top_repos.append(fb)
            continue
        branch = rnode.get("defaultBranchRef")
        commits = fb["commits"]
        if branch and branch.get("target") and branch["target"].get("history"):
            commits = branch["target"]["history"]["totalCount"]
        primary = rnode["primaryLanguage"]["name"] if rnode.get("primaryLanguage") else fb["lang"]
        desc = rnode.get("description") or fb["desc"]
        stars = rnode.get("stargazerCount", 0)
        top_repos.append({
            "owner": rnode.get("owner", {}).get("login", owner),
            "name": rnode.get("name", name),
            "desc": desc,
            "lang": primary,
            "stars": stars,
            "commits": commits,
        })

    total_bytes = sum(lang_bytes.values()) or 1
    sorted_langs = sorted(lang_bytes.items(), key=lambda x: x[1], reverse=True)[:6]
    top_langs = [(n, round((s / total_bytes) * 100, 1)) for n, s in sorted_langs]
    if not top_langs:
        top_langs = FALLBACK_DATA["languages"]
    return {"repos": top_repos, "languages": top_langs}


# --------------------------------------------------------------------------- #
#  SMALL UTILITIES
# --------------------------------------------------------------------------- #
_ids = itertools.count(1)


def uid(prefix="c"):
    return f"{prefix}{next(_ids)}"


def f(n):
    s = f"{n:.1f}"
    return s[:-2] if s.endswith(".0") else s


def esc(text):
    return (
        str(text)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def wrap_text(text, max_chars=46, max_lines=2):
    words = text.split()
    lines, current = [], []
    for w in words:
        if len(" ".join(current + [w])) <= max_chars:
            current.append(w)
        else:
            lines.append(" ".join(current))
            current = [w]
            if len(lines) == max_lines:
                break
    if current and len(lines) < max_lines:
        lines.append(" ".join(current))
    if len(lines) == max_lines and len(" ".join(words)) > len(" ".join(lines)):
        lines[-1] = lines[-1].rstrip("., ") + "..."
    return lines


def _rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t):
    ra, rb = _rgb(a), _rgb(b)
    return "#%02x%02x%02x" % tuple(round(ra[i] + (rb[i] - ra[i]) * t) for i in range(3))


def shade(col, t, amt=0.45):
    """Cel-shading shadow colour pulled toward the theme's shadow tone."""
    return mix(col, t["shadow"], amt)


def pts_str(pts):
    return " ".join(f"{f(x)},{f(y)}" for x, y in pts)


def poly(pts, **attrs):
    a = " ".join(f'{k.replace("_", "-")}="{v}"' for k, v in attrs.items())
    return f'<polygon points="{pts_str(pts)}" {a}/>'


def bbox(pts):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


# --------------------------------------------------------------------------- #
#  INK TECHNIQUES: hatching, stippling, and dithered bands
# --------------------------------------------------------------------------- #
def hatch(clip_el, box, color, angle=60, gap=3.6, width=0.9, opacity=0.7, seed=1):
    """Parallel ink hatching clipped to a shape with organic line ends."""
    rng = random.Random(seed)
    x0, y0, x1, y1 = box
    h = max(y1 - y0, 1)
    dx = h / math.tan(math.radians(angle))
    d, x = [], x0 - abs(dx)
    while x <= x1 + abs(dx):
        ta, tb = rng.uniform(0, 0.22), rng.uniform(0.78, 1)
        d.append(f"M{f(x + dx * ta)} {f(y1 - h * ta)}L{f(x + dx * tb)} {f(y1 - h * tb)}")
        x += gap * rng.uniform(0.85, 1.15)
    cid = uid("h")
    return (
        f'<clipPath id="{cid}">{clip_el}</clipPath>'
        f'<path clip-path="url(#{cid})" d="{"".join(d)}" fill="none" stroke="{color}" '
        f'stroke-width="{width}" stroke-linecap="round" opacity="{opacity}"/>'
    )


def stipple(clip_el, box, n, color, seed=1, width=1.5, opacity=0.7, bias=None, power=2.2):
    """Ink stippling (dots) with optional density gradient toward an edge."""
    rng = random.Random(seed)
    x0, y0, x1, y1 = box
    d = []
    for _ in range(n):
        u, v = rng.random(), rng.random()
        if bias == "top":
            v = v ** power
        elif bias == "bottom":
            v = 1 - v ** power
        elif bias == "left":
            u = u ** power
        elif bias == "right":
            u = 1 - u ** power
        d.append(f"M{f(x0 + u * (x1 - x0))} {f(y0 + v * (y1 - y0))}h.1")
    cid = uid("s")
    return (
        f'<clipPath id="{cid}">{clip_el}</clipPath>'
        f'<path clip-path="url(#{cid})" d="{"".join(d)}" fill="none" stroke="{color}" '
        f'stroke-width="{width}" stroke-linecap="round" opacity="{opacity}"/>'
    )


def bands(x, y, w, h, colors, seed=1, dot=2.0):
    """Flat cel-shaded colour bands with stippled dither where they meet."""
    rng = random.Random(seed)
    n = len(colors)
    bh = h / n
    out = [
        f'<rect x="{f(x)}" y="{f(y + i * bh)}" width="{f(w)}" height="{f(bh + 0.8)}" fill="{c}"/>'
        for i, c in enumerate(colors)
    ]
    for i in range(1, n):
        yb = y + i * bh
        d = []
        for _ in range(int(w / 4.5)):
            dx = x + rng.random() * w
            dy = yb - bh * 0.7 * (rng.random() ** 2.6)
            d.append(f"M{f(dx)} {f(dy)}h.1")
        out.append(
            f'<path d="{"".join(d)}" fill="none" stroke="{colors[i]}" '
            f'stroke-width="{dot}" stroke-linecap="round"/>'
        )
    return "".join(out)


def sky_colors(top, bot, n, gamma=1.0):
    return [mix(top, bot, (i / (n - 1)) ** gamma) for i in range(n)]


# --------------------------------------------------------------------------- #
#  SCENERY BUILDING BLOCKS
# --------------------------------------------------------------------------- #
def starfield(x, y, w, h, t, seed=5, n=90):
    if not t["stars"]:
        return ""
    rng = random.Random(seed)
    small, big = [], []
    for _ in range(n):
        sx = x + rng.random() * w
        sy = y + h * (rng.random() ** 1.7)
        (big if rng.random() < 0.12 else small).append(f"M{f(sx)} {f(sy)}h.1")
    col = t["text"]
    out = f'<path d="{"".join(small)}" stroke="{col}" stroke-width="1.3" stroke-linecap="round" opacity="0.75"/>'
    out += f'<path d="{"".join(big)}" stroke="{col}" stroke-width="2.4" stroke-linecap="round" opacity="0.95"/>'
    return out


def cloud(cx, cy, w, t, col, stretch=1.0):
    """Sweeping Moebius and Sable-style cloud bank with clean contour and soft under-shade."""
    hh = w * 0.085 * stretch
    d = (
        f"M{f(cx - w * 0.5)} {f(cy)} "
        f"C{f(cx - w * 0.48)} {f(cy - hh * 1.3)} {f(cx - w * 0.26)} {f(cy - hh * 1.4)} {f(cx - w * 0.16)} {f(cy - hh * 0.7)} "
        f"C{f(cx - w * 0.06)} {f(cy - hh * 2.3)} {f(cx + w * 0.18)} {f(cy - hh * 2.2)} {f(cx + w * 0.25)} {f(cy - hh * 0.8)} "
        f"C{f(cx + w * 0.37)} {f(cy - hh * 1.2)} {f(cx + w * 0.49)} {f(cy - hh * 0.5)} {f(cx + w * 0.5)} {f(cy)} "
        f"C{f(cx + w * 0.26)} {f(cy + hh * 0.55)} {f(cx - w * 0.24)} {f(cy + hh * 0.5)} {f(cx - w * 0.5)} {f(cy)} Z"
    )
    under_d = (
        f"M{f(cx - w * 0.44)} {f(cy)} "
        f"C{f(cx - w * 0.22)} {f(cy + hh * 0.45)} {f(cx + w * 0.24)} {f(cy + hh * 0.45)} {f(cx + w * 0.46)} {f(cy)} "
        f"C{f(cx + w * 0.24)} {f(cy + hh * 0.65)} {f(cx - w * 0.22)} {f(cy + hh * 0.65)} {f(cx - w * 0.44)} {f(cy)} Z"
    )
    return (
        f'<path d="{d}" fill="{col}" opacity="0.92"/>'
        f'<path d="{under_d}" fill="{shade(col, t, 0.25)}" opacity="0.55"/>'
        f'<path d="{d}" fill="none" stroke="{t["ink"]}" stroke-width="1.25" stroke-linejoin="round" opacity="0.72"/>'
    )


def planet(cx, cy, r, t, tilt=-16, ring=True):
    """Big ringed planet with hatched shadow crescent and outlined ring band."""
    rx, ry = r * 2.1, r * 0.34
    back = f"M{f(-rx)} 0 A{f(rx)} {f(ry)} 0 0 1 {f(rx)} 0"
    front = f"M{f(-rx)} 0 A{f(rx)} {f(ry)} 0 0 0 {f(rx)} 0"
    ink, body, rc = t["ink"], t["sun"], t["ring"]
    cid = uid("p")
    circ = f'<circle cx="0" cy="0" r="{f(r)}"/>'
    g = [f'<g transform="translate({f(cx)} {f(cy)}) rotate({tilt})">']
    if ring:
        g.append(f'<path d="{back}" fill="none" stroke="{ink}" stroke-width="9" stroke-linecap="round"/>')
        g.append(f'<path d="{back}" fill="none" stroke="{rc}" stroke-width="6" stroke-linecap="round"/>')
    g.append(f'<clipPath id="{cid}">{circ}</clipPath>')
    g.append(f'<g clip-path="url(#{cid})">')
    g.append(f'<circle cx="0" cy="0" r="{f(r)}" fill="{shade(body, t, 0.35)}"/>')
    g.append(hatch(circ, (-r, -r, r, r), ink, angle=58, gap=2.8, width=0.8, opacity=0.6, seed=11))
    g.append(f'<circle cx="{f(r * 0.17)}" cy="{f(-r * 0.1)}" r="{f(r * 0.97)}" fill="{body}"/>')
    for k, yy in enumerate((-0.45, -0.12, 0.24)):
        y0 = r * yy
        g.append(
            f'<path d="M{f(-r)} {f(y0)}Q0 {f(y0 + r * 0.2)} {f(r)} {f(y0)}" fill="none" '
            f'stroke="{shade(body, t, 0.3)}" stroke-width="{3 - k * 0.6}" opacity="0.8"/>'
        )
    g.append(stipple(circ, (-r, -r, r, r), 60, ink, seed=13, width=1.2, opacity=0.5, bias="left", power=2.6))
    g.append("</g>")
    g.append(f'<circle cx="0" cy="0" r="{f(r)}" fill="none" stroke="{ink}" stroke-width="1.8"/>')
    if ring:
        g.append(f'<path d="{front}" fill="none" stroke="{ink}" stroke-width="9" stroke-linecap="round"/>')
        g.append(f'<path d="{front}" fill="none" stroke="{rc}" stroke-width="6" stroke-linecap="round"/>')
        g.append(
            f'<path d="M{f(-rx * 0.86)} 0 A{f(rx * 0.86)} {f(ry * 0.86)} 0 0 0 {f(rx * 0.86)} 0" '
            f'fill="none" stroke="{ink}" stroke-width="0.9" opacity="0.7"/>'
        )
    g.append("</g>")
    return "".join(g)


def sun_disc(cx, cy, r, t):
    ink, body = t["ink"], t["sun"]
    cid = uid("u")
    circ = f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}"/>'
    return (
        f'<clipPath id="{cid}">{circ}</clipPath><g clip-path="url(#{cid})">'
        f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" fill="{shade(body, t, 0.3)}"/>'
        + hatch(circ, (cx - r, cy - r, cx + r, cy + r), ink, 58, 2.6, 0.8, 0.55, seed=17)
        + f'<circle cx="{f(cx + r * 0.16)}" cy="{f(cy - r * 0.1)}" r="{f(r * 0.96)}" fill="{body}"/></g>'
        f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" fill="none" stroke="{ink}" stroke-width="1.6"/>'
    )


def skyline(x0, x1, base, hmin, hmax, seed, wmin=26, wmax=70, spires=0.3):
    """Distant ruined-mesa skyline silhouette points."""
    rng = random.Random(seed)
    pts = [(x0 - 10, base)]
    x = x0 - 10
    while x < x1 + 10:
        w = rng.uniform(wmin, wmax)
        y = base - rng.uniform(hmin, hmax)
        pts.append((x + 4, y))
        if rng.random() < spires:
            mx = x + w * rng.uniform(0.3, 0.7)
            pts += [
                (mx - 5, y + rng.uniform(-2, 2)),
                (mx - 1.2, y - rng.uniform(14, 34)),
                (mx + 1.2, y - rng.uniform(14, 34)),
                (mx + 5, y + rng.uniform(-2, 2)),
            ]
        pts.append((x + w - 4, y + rng.uniform(-3, 3)))
        x += w
    pts += [(x + 6, base)]
    return pts


def haze_skyline(pts, t, col, seed, haze_col, outline=1.1):
    box = bbox(pts)
    el = poly(pts)
    out = [poly(pts, fill=col, stroke=t["ink"], stroke_width=outline, stroke_linejoin="round", stroke_opacity=0.85)]
    out.append(hatch(el, box, t["ink"], angle=84, gap=4.2, width=0.7, opacity=0.28, seed=seed))
    out.append(
        stipple(
            el, box, int((box[2] - box[0]) * 0.55), haze_col,
            seed=seed + 1, width=1.9, opacity=0.7, bias="bottom", power=1.8,
        )
    )
    return "".join(out)


def mesa(cx, base, top, wt, wb, t, col, seed, lean=0.0, steps=2, door=False, sw=1.5, haze=None):
    """Stepped mesa with lit right face, hatched shadow left face, strata, and stippling."""
    rng = random.Random(seed)
    H = max(base - top, 1)
    ink = t["ink"]

    def lp(p):
        return (p[0] + lean * (base - p[1]) / H, p[1])

    left, right = [(cx - wb / 2, base)], [(cx + wb / 2, base)]
    for i in range(steps + 1):
        fr = (i + 1) / (steps + 1)
        y = base - H * fr
        nx = wb / 2 + (wt / 2 - wb / 2) * fr
        j = rng.uniform(-0.03, 0.03) * wb
        if i < steps:
            ld = wb * 0.045
            left += [(cx - nx - ld + j, y), (cx - nx + ld * 0.3, y)]
            right += [(cx + nx + ld - j, y), (cx + nx - ld * 0.3, y)]
        else:
            left.append((cx - nx + j * 0.4, y))
            right.append((cx + nx - j * 0.4, y))
    body = [lp(p) for p in left + right[::-1]]
    shadow = [
        lp(p) for p in left
    ] + [lp((cx - wt * 0.1, top)), lp((cx - wb * 0.02, base - H * 0.5)), lp((cx - wb * 0.1, base))]
    lit_col = col if haze is None else mix(col, haze, 0.15)
    sh_col = shade(col, t, 0.46)
    bx = bbox(body)
    body_el, shadow_el = poly(body), poly(shadow)
    out = ["<g>", poly(body, fill=lit_col), poly(shadow, fill=sh_col)]
    out.append(hatch(shadow_el, bbox(shadow), ink, angle=64, gap=3.2, width=0.9, opacity=0.7, seed=seed))
    out.append(hatch(shadow_el, bbox(shadow), ink, angle=118, gap=6.5, width=0.7, opacity=0.5, seed=seed + 3))
    out.append(stipple(body_el, bx, 26, ink, seed=seed + 5, width=1.3, opacity=0.55, bias="left", power=1.6))
    for _ in range(5):
        y = top + H * rng.uniform(0.12, 0.92)
        fr = (base - y) / H
        nx = wt / 2 + (wb / 2 - wt / 2) * fr
        xa = cx + rng.uniform(-nx * 0.7, nx * 0.1)
        xb = min(xa + rng.uniform(8, 26), cx + nx - 2)
        xa = min(xa, cx + nx - 2)
        a, b = lp((xa, y)), lp((xb, y))
        out.append(
            f'<line x1="{f(a[0])}" y1="{f(a[1])}" x2="{f(b[0])}" y2="{f(b[1])}" '
            f'stroke="{ink}" stroke-width="0.9" opacity="0.4"/>'
        )
    if door:
        dx, dw, dh = cx + wb * 0.1, wb * 0.11, H * 0.24
        d = lp((dx, base))
        out.append(
            f'<path d="M{f(d[0] - dw / 2)} {f(base)} L{f(d[0] - dw / 2)} {f(base - dh * 0.6)} '
            f'A{f(dw / 2)} {f(dh * 0.4)} 0 0 1 {f(d[0] + dw / 2)} {f(base - dh * 0.6)} '
            f'L{f(d[0] + dw / 2)} {f(base)} Z" fill="{t["shadow"]}" stroke="{ink}" stroke-width="1.3"/>'
        )
    out.append(poly(body, fill="none", stroke=ink, stroke_width=sw, stroke_linejoin="round"))
    out.append("</g>")
    return "".join(out)


def spire(cx, base, top, w, t, col, seed, discs=(0.32, 0.58), sw=1.5, door=True, orb=True):
    """Alien tower with flared concave taper, ringed discs, slit windows, and floating orb."""
    ink = t["ink"]
    H = max(base - top, 1)

    def wid(y):
        fr = (y - top) / H
        return w * 0.06 + (w / 2 - w * 0.06) * fr ** 2.4

    ys = [top + H * i / 16 for i in range(17)]
    apex = (cx, top - H * 0.07)
    left = [apex] + [(cx - wid(y), y) for y in ys]
    right = [(cx + wid(y), y) for y in ys]
    body = left + right[::-1]
    shadow = left + [(cx + w * 0.02, base), (cx + w * 0.01, top)]
    out = [poly(body, fill=col), poly(shadow, fill=shade(col, t, 0.46))]
    out.append(hatch(poly(shadow), bbox(shadow), ink, angle=70, gap=3.0, width=0.9, opacity=0.7, seed=seed))
    out.append(hatch(poly(shadow), bbox(shadow), ink, angle=112, gap=7, width=0.7, opacity=0.45, seed=seed + 1))
    out.append(stipple(poly(body), bbox(body), 40, ink, seed=seed + 2, width=1.3, opacity=0.5, bias="left", power=1.5))
    out.append(poly(body, fill="none", stroke=ink, stroke_width=sw, stroke_linejoin="round"))
    for fr in (0.17, 0.44, 0.74):
        y = top + H * fr
        if any(abs(fr - dd) < 0.07 for dd in discs):
            continue
        out.append(f'<rect x="{f(cx + wid(y) * 0.3)}" y="{f(y)}" width="2.4" height="{f(H * 0.05)}" fill="{ink}"/>')
    for fr in discs:
        y = top + H * fr
        rx = wid(y) + w * 0.3
        ry = rx * 0.17
        out.append(
            f'<ellipse cx="{f(cx)}" cy="{f(y)}" rx="{f(rx)}" ry="{f(ry)}" fill="{col}" stroke="{ink}" stroke-width="{sw}"/>'
        )
        out.append(
            f'<path d="M{f(cx)} {f(y - ry)} A{f(rx)} {f(ry)} 0 0 0 {f(cx)} {f(y + ry)} Z" fill="{shade(col, t, 0.46)}"/>'
        )
        out.append(
            hatch(
                f'<path d="M{f(cx)} {f(y - ry)} A{f(rx)} {f(ry)} 0 0 0 {f(cx)} {f(y + ry)} Z"/>',
                (cx - rx, y - ry, cx, y + ry), ink, 60, 2.8, 0.7, 0.65, seed=seed + int(fr * 10),
            )
        )
        out.append(
            f'<ellipse cx="{f(cx)}" cy="{f(y)}" rx="{f(rx)}" ry="{f(ry)}" fill="none" stroke="{ink}" stroke-width="{sw}"/>'
        )
    if door:
        dw, dh = w * 0.09, H * 0.1
        out.append(
            f'<path d="M{f(cx + w * 0.03)} {f(base)} L{f(cx + w * 0.03)} {f(base - dh * 0.6)} '
            f'A{f(dw / 2)} {f(dh * 0.4)} 0 0 1 {f(cx + w * 0.03 + dw)} {f(base - dh * 0.6)} '
            f'L{f(cx + w * 0.03 + dw)} {f(base)} Z" fill="{ink}"/>'
        )
    if orb:
        oy = apex[1] - H * 0.1
        orr = w * 0.1
        out.append(
            f'<circle cx="{f(cx)}" cy="{f(oy)}" r="{f(orr)}" fill="{t["sun"]}" stroke="{ink}" stroke-width="{sw}"/>'
        )
        out.append(
            f'<ellipse cx="{f(cx)}" cy="{f(oy)}" rx="{f(orr * 2.2)}" ry="{f(orr * 0.55)}" fill="none" '
            f'stroke="{ink}" stroke-width="1.2" transform="rotate(-18 {f(cx)} {f(oy)})"/>'
        )
    return "".join(out)


def canyon_butte(cx, base, top, w, t, col, seed, sw=1.5):
    """Stratified canyon pillar inspired by Sable rock walls with horizontal bands and vertical grain."""
    rng = random.Random(seed)
    ink = t["ink"]
    H = max(base - top, 1)
    hw = w * 0.5
    top_l = cx - hw * rng.uniform(0.68, 0.86)
    top_r = cx + hw * rng.uniform(0.55, 0.78)
    top_y = top + rng.uniform(0, H * 0.1)

    pts = [
        (cx - hw, base),
        (cx - hw * 0.94, base - H * 0.48),
        (top_l, top_y),
        (top_r, top_y - H * 0.03),
        (cx + hw * 0.92, base - H * 0.42),
        (cx + hw, base),
    ]
    shadow = [
        (cx - hw, base),
        (cx - hw * 0.94, base - H * 0.48),
        (top_l, top_y),
        (cx - hw * 0.05, top_y),
        (cx - hw * 0.18, base - H * 0.45),
        (cx - hw * 0.1, base),
    ]
    band_col_1 = shade(col, t, 0.24)
    band_col_2 = mix(col, t["sun"], 0.28)
    body_el = poly(pts)
    cid = uid("cb")

    out = [
        f'<clipPath id="{cid}">{body_el}</clipPath>',
        poly(pts, fill=col),
        f'<g clip-path="url(#{cid})">',
        f'<rect x="{f(cx - hw - 4)}" y="{f(top_y + H * 0.22)}" width="{f(w + 8)}" height="{f(H * 0.14)}" fill="{band_col_1}" opacity="0.82"/>',
        f'<rect x="{f(cx - hw - 4)}" y="{f(top_y + H * 0.56)}" width="{f(w + 8)}" height="{f(H * 0.11)}" fill="{band_col_2}" opacity="0.72"/>',
        poly(shadow, fill=shade(col, t, 0.45)),
        hatch(poly(shadow), bbox(shadow), ink, angle=78, gap=2.9, width=0.85, opacity=0.68, seed=seed),
        stipple(body_el, bbox(pts), 34, ink, seed=seed + 2, width=1.25, opacity=0.48, bias="left", power=1.7),
    ]
    for i in range(9):
        gx = cx - hw * 0.72 + i * (w * 0.18) + rng.uniform(-2, 2)
        gy0 = top_y + H * rng.uniform(0.06, 0.35)
        gy1 = gy0 + H * rng.uniform(0.22, 0.55)
        out.append(
            f'<line x1="{f(gx)}" y1="{f(gy0)}" x2="{f(gx - 1.5)}" y2="{f(min(gy1, base - 2))}" '
            f'stroke="{ink}" stroke-width="0.95" opacity="0.52"/>'
        )
    out.append("</g>")
    out.append(poly(pts, fill="none", stroke=ink, stroke_width=sw, stroke_linejoin="round"))
    return "".join(out)


def arch_ruin(cx, base, top, w, t, col, seed, sw=1.5):
    """Ancient desert arch portal with shadowed underside and hatching."""
    ink = t["ink"]
    H = max(base - top, 1)
    hw = w * 0.5
    leg_w = w * 0.24
    arch_r = hw - leg_w * 0.85
    arch_cy = top + H * 0.52

    arch_path = (
        f"M{f(cx - hw)} {f(base)} "
        f"L{f(cx - hw * 0.92)} {f(top + H * 0.12)} "
        f"L{f(cx - hw * 0.35)} {f(top)} "
        f"L{f(cx + hw * 0.42)} {f(top + H * 0.04)} "
        f"L{f(cx + hw * 0.95)} {f(top + H * 0.18)} "
        f"L{f(cx + hw)} {f(base)} "
        f"L{f(cx + hw - leg_w)} {f(base)} "
        f"L{f(cx + hw - leg_w)} {f(arch_cy)} "
        f"A{f(arch_r)} {f(arch_r * 0.88)} 0 0 0 {f(cx - hw + leg_w)} {f(arch_cy)} "
        f"L{f(cx - hw + leg_w)} {f(base)} Z"
    )
    left_pillar = [
        (cx - hw, base),
        (cx - hw * 0.92, top + H * 0.12),
        (cx - hw + leg_w * 0.5, top + H * 0.15),
        (cx - hw + leg_w, arch_cy),
        (cx - hw + leg_w, base),
    ]
    return "".join([
        f'<path d="{arch_path}" fill="{col}"/>',
        poly(left_pillar, fill=shade(col, t, 0.44)),
        hatch(
            f'<path d="{arch_path}"/>',
            (cx - hw, top, cx + hw, base),
            ink, angle=66, gap=3.1, width=0.85, opacity=0.58, seed=seed,
        ),
        f'<path d="{arch_path}" fill="none" stroke="{ink}" stroke-width="{sw}" stroke-linejoin="round"/>',
    ])


def dome_tower(cx, base, top, w, t, col, seed, sw=1.5):
    """Observatory relay dome tower with ribbed shell and spire needle."""
    ink = t["ink"]
    H = max(base - top, 1)
    hw = w * 0.5
    ped_top = top + H * 0.38
    dome_r = hw * 0.78

    ped = [
        (cx - hw, base),
        (cx - hw * 0.82, ped_top),
        (cx + hw * 0.82, ped_top),
        (cx + hw, base),
    ]
    ped_sh = [
        (cx - hw, base),
        (cx - hw * 0.82, ped_top),
        (cx - hw * 0.06, ped_top),
        (cx - hw * 0.15, base),
    ]
    dome_d = (
        f"M{f(cx - dome_r)} {f(ped_top)} "
        f"A{f(dome_r)} {f(dome_r * 0.95)} 0 0 1 {f(cx + dome_r)} {f(ped_top)} Z"
    )
    needle_top = top - H * 0.08
    return "".join([
        f'<line x1="{f(cx)}" y1="{f(ped_top - dome_r * 0.95)}" x2="{f(cx)}" y2="{f(needle_top)}" '
        f'stroke="{ink}" stroke-width="1.4" stroke-linecap="round"/>',
        f'<circle cx="{f(cx)}" cy="{f(needle_top)}" r="2.6" fill="{t["sun"]}" stroke="{ink}" stroke-width="1.1"/>',
        poly(ped, fill=col),
        poly(ped_sh, fill=shade(col, t, 0.45)),
        hatch(poly(ped_sh), bbox(ped_sh), ink, 68, 3.0, 0.85, 0.65, seed=seed),
        poly(ped, fill="none", stroke=ink, stroke_width=sw, stroke_linejoin="round"),
        f'<path d="{dome_d}" fill="{shade(col, t, 0.12)}" stroke="{ink}" stroke-width="{sw}"/>',
        f'<path d="M{f(cx - dome_r * 0.32)} {f(ped_top)} A{f(dome_r * 0.38)} {f(dome_r * 0.95)} 0 0 1 {f(cx + dome_r * 0.1)} {f(ped_top - dome_r * 0.95)}" '
        f'fill="none" stroke="{ink}" stroke-width="0.95" opacity="0.65"/>',
    ])


def shard(cx, cy, s, t, col, rot=0):
    """Floating octahedral shard with lit right facet and hatched shadow left facet."""
    ink = t["ink"]
    top, rgt, bot, lft = (cx, cy - s * 1.4), (cx + s * 0.75, cy), (cx, cy + s * 1.4), (cx - s * 0.75, cy)
    left_facet = [top, lft, bot]
    return "".join([
        f'<g transform="rotate({rot} {f(cx)} {f(cy)})">',
        poly([top, rgt, bot, lft], fill=col),
        poly(left_facet, fill=shade(col, t, 0.45)),
        hatch(poly(left_facet), bbox(left_facet), ink, 62, 2.6, 0.8, 0.65, seed=int(cx + cy)),
        f'<line x1="{f(lft[0])}" y1="{f(cy)}" x2="{f(rgt[0])}" y2="{f(cy)}" stroke="{ink}" stroke-width="0.9" opacity="0.6"/>',
        f'<line x1="{f(top[0])}" y1="{f(top[1])}" x2="{f(bot[0])}" y2="{f(bot[1])}" stroke="{ink}" stroke-width="1.1"/>',
        poly([top, rgt, bot, lft], fill="none", stroke=ink, stroke_width=1.5, stroke_linejoin="round"),
        "</g>",
    ])


def make_ridge(x0, x1, base, comps, step=6):
    def fn(x):
        return base + sum(a * math.sin(x * fq + ph) for a, fq, ph in comps)

    xs = [x0 + i * step for i in range(int((x1 - x0) / step) + 1)]
    if xs[-1] < x1:
        xs.append(x1)
    return fn, [(x, fn(x)) for x in xs]


def dune_layer(pts, bottom, col, t, seed, shade_k=75, maxd=28, hatch_gap=3.2, ripples=10):
    """Dune with slope-driven shadow band, hatching, and inked crest."""
    ink = t["ink"]
    x0, x1 = pts[0][0], pts[-1][0]
    body = pts + [(x1, bottom), (x0, bottom)]
    ds = []
    for i, (x, y) in enumerate(pts):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
        slope = (b[1] - a[1]) / ((b[0] - a[0]) or 1)
        ds.append(min(max(-slope, 0) * shade_k, maxd))
    shadow = pts + [(x, y + d) for (x, y), d in reversed(list(zip(pts, ds)))]
    sh_el = poly(shadow)
    out = [poly(body, fill=col), poly(shadow, fill=shade(col, t, 0.42))]
    out.append(hatch(sh_el, bbox(shadow), ink, angle=72, gap=hatch_gap, width=0.85, opacity=0.65, seed=seed))
    out.append(hatch(sh_el, bbox(shadow), ink, angle=20, gap=hatch_gap * 2.2, width=0.6, opacity=0.35, seed=seed + 2))
    rng = random.Random(seed + 9)
    d = []
    for _ in range(ripples):
        i = rng.randrange(len(pts))
        px, py = pts[i]
        yy = py + rng.uniform(12, max(14, bottom - py - 4))
        if yy < bottom - 3:
            w = rng.uniform(8, 22)
            d.append(f"M{f(px)} {f(yy)}q{f(w / 2)} -2.6 {f(w)} 0")
    out.append(f'<path d="{"".join(d)}" fill="none" stroke="{ink}" stroke-width="0.9" opacity="0.4" stroke-linecap="round"/>')
    out.append(stipple(poly(body), bbox(body), 70, ink, seed=seed + 4, width=1.2, opacity=0.35, bias="top", power=2.4))
    out.append(
        f'<polyline points="{pts_str(pts)}" fill="none" stroke="{ink}" stroke-width="1.7" '
        f'stroke-linejoin="round" stroke-linecap="round"/>'
    )
    return "".join(out)


def cast_shadow(x_right, base, length, th, t, seed):
    pts = [
        (x_right, base),
        (x_right - length, base + th * 0.35),
        (x_right - length + 16, base + th),
        (x_right + 12, base + th * 0.35),
    ]
    return (
        poly(pts, fill=t["shadow"], opacity=0.45)
        + hatch(poly(pts), bbox(pts), t["ink"], angle=12, gap=3.4, width=0.7, opacity=0.4, seed=seed)
    )


def boulder(cx, base, w, h, t, col, seed):
    rng = random.Random(seed)
    j = lambda v: v * rng.uniform(0.94, 1.06)
    pts = [
        (cx - w / 2, base),
        (cx - w * 0.47, base - j(h * 0.42)),
        (cx - w * 0.27, base - j(h * 0.88)),
        (cx + w * 0.06, base - h),
        (cx + w * 0.33, base - j(h * 0.78)),
        (cx + w * 0.5, base - j(h * 0.3)),
        (cx + w * 0.47, base),
    ]
    shadow = pts[:4] + [(cx + w * 0.12, base - h * 0.5), (cx - w * 0.04, base)]
    ink = t["ink"]
    return "".join([
        poly([(cx - w * 0.62, base - 1), (cx + w * 0.6, base - 1), (cx + w * 0.5, base + 5), (cx - w * 0.7, base + 6)],
             fill=t["shadow"], opacity=0.4),
        poly(pts, fill=col),
        poly(shadow, fill=shade(col, t, 0.5)),
        hatch(poly(shadow), bbox(shadow), ink, 62, 2.7, 0.9, 0.75, seed=seed),
        hatch(poly(shadow), bbox(shadow), ink, 25, 4.5, 0.7, 0.55, seed=seed + 1),
        stipple(poly(pts), bbox(pts), 30, ink, seed=seed + 2, width=1.3, opacity=0.5, bias="left", power=1.5),
        f'<polyline points="{pts_str([(cx + w * 0.12, base - h * 0.55), (cx + w * 0.2, base - h * 0.35), (cx + w * 0.17, base - h * 0.2)])}" '
        f'fill="none" stroke="{ink}" stroke-width="1" opacity="0.6"/>',
        poly(pts, fill="none", stroke=ink, stroke_width=1.7, stroke_linejoin="round"),
    ])


def plant(cx, base, h, t, col, seed, n=7):
    """Agave-like desert plant with shadowed left leaves and lit right leaves."""
    ink = t["ink"]
    rng = random.Random(seed)
    leaves = []
    for i in range(n):
        ang = -78 + i * (156 / (n - 1)) + rng.uniform(-5, 5)
        ln = h * (0.55 + 0.45 * (1 - abs(ang) / 90)) * rng.uniform(0.9, 1.05)
        a = math.radians(ang)
        tip = (cx + math.sin(a) * ln, base - math.cos(a) * ln)
        ctl = (cx + math.sin(a) * ln * 0.3, base - math.cos(a) * ln * 0.78)
        nx, ny = math.cos(a), math.sin(a)
        c1 = (ctl[0] - nx * 3.2, ctl[1] + ny * 3.2)
        c2 = (ctl[0] + nx * 3.2, ctl[1] - ny * 3.2)
        fill = shade(col, t, 0.45) if ang < -4 else col
        leaves.append((
            abs(ang),
            f'<path d="M{f(cx - 2)} {f(base)} Q{f(c1[0])} {f(c1[1])} {f(tip[0])} {f(tip[1])} '
            f'Q{f(c2[0])} {f(c2[1])} {f(cx + 2)} {f(base)} Z" fill="{fill}" stroke="{ink}" '
            f'stroke-width="1.2" stroke-linejoin="round"/>',
        ))
    leaves.sort(key=lambda p: -p[0])
    return "".join(p[1] for p in leaves)


# --------------------------------------------------------------------------- #
#  SUBJECT 1 & 2: THE NOMAD TRAVELLER & MODULAR MECHANICAL GLIDER
# --------------------------------------------------------------------------- #
def glider(x, y, s, t, hovering=True, seed=40):
    """
    Modular industrial desert glider (~210 x 125 ratio, anchor at bottom-center):
    - Bulky dark central housing (#49352F) with raised brown assembly (#765044)
    - Upper thin dark brown angular support bars
    - Narrower connecting cylinder with pale mint-grey recessed side panel
    - Large dusty salmon-pink modular cylinder (#D6A99E, #E9C5BA, #C59287, #AD8178)
    - Thick rounded front circular collar with layered nested inner opening
    - Thin lower structural support struts
    """
    ink = "#59433C" if t is THEMES["light"] else t["ink"]
    h_dark = "#49352F"
    h_brown = "#765044"
    h_hi = "#986B59"
    h_recess = "#302824"

    cyl_main = "#D6A99E"
    cyl_light = "#E9C5BA"
    cyl_mid = "#C59287"
    cyl_sh = "#AD8178"
    mint_inset = "#C5D3CC"

    sw = 1.45 / s
    thin = 0.95 / s

    g = [f'<g transform="translate({f(x)} {f(y)}) scale({f(s)})">']

    # Optional subtle ground shadow when hovering
    if hovering:
        g.append(
            f'<ellipse cx="6" cy="4" rx="74" ry="5" fill="{t["shadow"]}" opacity="0.32"/>'
        )

    # G. Lower structural support bars (utilitarian beams extending rightward and angled underneath)
    g.append(
        f'<polygon points="-18,-24 62,-20 60,-15 -20,-19" fill="{h_brown}" stroke="{ink}" '
        f'stroke-width="{sw}" stroke-linejoin="round"/>'
    )
    g.append(
        f'<polygon points="10,-22 46,-7 42,-4 6,-20" fill="{h_dark}" stroke="{ink}" '
        f'stroke-width="{sw}" stroke-linejoin="round"/>'
    )

    # F. Upper mechanical bars (simple open dark brown framework above housing)
    g.append(
        f'<path d="M-34 -68 L-31 -86 L-12 -86 L-3 -72 M-22 -86 L-56 -83" fill="none" '
        f'stroke="{h_dark}" stroke-width="{2.6 / s}" stroke-linecap="round" stroke-linejoin="round"/>'
    )
    g.append(
        f'<path d="M-34 -68 L-31 -86 L-12 -86 L-3 -72 M-22 -86 L-56 -83" fill="none" '
        f'stroke="{ink}" stroke-width="{1.0 / s}" stroke-linecap="round" stroke-linejoin="round"/>'
    )

    # B. Central dark housing (positioned toward left-middle, ~60 px wide)
    housing_pts = [
        (-74, -28),
        (-78, -48),
        (-66, -66),
        (-36, -68),
        (-22, -56),
        (-20, -28),
        (-34, -21),
        (-62, -22),
    ]
    g.append(poly(housing_pts, fill=h_dark, stroke=ink, stroke_width=sw, stroke_linejoin="round"))
    # Recessed dark interior cavity & lower angular contour
    g.append(
        f'<path d="M-68 -30 L-70 -48 L-58 -60 L-36 -60 L-32 -30 Z" fill="{h_recess}" '
        f'stroke="{ink}" stroke-width="{thin}"/>'
    )
    # Raised brown upper component (seat / mechanical cover)
    g.append(
        f'<path d="M-54 -65 C-52 -74 -36 -75 -31 -66 L-33 -57 L-52 -57 Z" fill="{h_brown}" '
        f'stroke="{ink}" stroke-width="{sw}" stroke-linejoin="round"/>'
    )
    g.append(
        f'<path d="M-50 -67 C-46 -71 -38 -71 -35 -67" fill="none" stroke="{h_hi}" '
        f'stroke-width="{1.4 / s}" stroke-linecap="round"/>'
    )
    # Outer curved casing rim on left rear
    g.append(
        f'<path d="M-74 -30 C-82 -38 -82 -56 -72 -64" fill="none" stroke="{h_hi}" '
        f'stroke-width="{2.0 / s}" stroke-linecap="round"/>'
    )

    # C1. Rear thick circular drum section attached to dark housing
    g.append(
        f'<rect x="-26" y="-58" width="24" height="36" rx="6" fill="{cyl_mid}" '
        f'stroke="{ink}" stroke-width="{sw}"/>'
    )
    g.append(
        f'<path d="M-24 -30 L-4 -30 L-4 -23 C-10 -22 -18 -22 -24 -23 Z" fill="{cyl_sh}" opacity="0.85"/>'
    )
    g.append(
        f'<line x1="-14" y1="-58" x2="-14" y2="-22" stroke="{ink}" stroke-width="{thin}" opacity="0.65"/>'
    )

    # D. Connecting cylindrical section with pale mint-grey recessed side panel
    g.append(
        f'<rect x="-4" y="-52" width="32" height="24" rx="2" fill="{cyl_main}" '
        f'stroke="{ink}" stroke-width="{sw}"/>'
    )
    g.append(
        f'<rect x="-3" y="-35" width="30" height="6.5" fill="{cyl_sh}" opacity="0.8"/>'
    )
    # Pale mint-grey inset panel
    g.append(
        f'<rect x="3" y="-47" width="18" height="11" rx="3" fill="{mint_inset}" '
        f'stroke="{ink}" stroke-width="{thin}"/>'
    )

    # C2. Main large outer cylindrical sleeve extending toward the right
    g.append(
        f'<path d="M26 -58 L72 -58 C78 -58 82 -50 82 -40 C82 -30 78 -22 72 -22 L26 -22 '
        f'C21 -22 18 -30 18 -40 C18 -50 21 -58 26 -58 Z" fill="{cyl_main}" '
        f'stroke="{ink}" stroke-width="{sw}" stroke-linejoin="round"/>'
    )
    # Top light highlight band & bottom shadow band on main cylinder
    g.append(
        f'<path d="M26 -55 L68 -55 L66 -49 L24 -49 Z" fill="{cyl_light}" opacity="0.78"/>'
    )
    g.append(
        f'<path d="M24 -30 L68 -30 L66 -23 L26 -23 Z" fill="{cyl_sh}" opacity="0.82"/>'
    )
    # Modular seam & subtle hatch shading
    g.append(
        f'<path d="M48 -58 C44 -48 44 -32 48 -22" fill="none" stroke="{ink}" '
        f'stroke-width="{thin}" opacity="0.72"/>'
    )
    g.append(
        hatch(
            '<rect x="20" y="-31" width="48" height="9"/>',
            (20, -31, 68, -22), ink, angle=62, gap=3.2, width=0.75, opacity=0.45, seed=seed,
        )
    )

    # E. Front circular assembly (thick rounded collar + layered recessed opening)
    fx, fy = 78, -40
    g.append(
        f'<ellipse cx="{fx}" cy="{fy}" rx="14" ry="20" fill="{cyl_light}" '
        f'stroke="{ink}" stroke-width="{sw}"/>'
    )
    g.append(
        f'<ellipse cx="{fx + 2}" cy="{fy}" rx="11.5" ry="16.5" fill="{cyl_mid}" '
        f'stroke="{ink}" stroke-width="{thin}"/>'
    )
    # Recessed inner rings (depth, not a flat black circle)
    g.append(
        f'<ellipse cx="{fx + 3}" cy="{fy}" rx="8.5" ry="12.5" fill="{h_brown}" '
        f'stroke="{ink}" stroke-width="{thin}"/>'
    )
    g.append(
        f'<ellipse cx="{fx + 4.2}" cy="{fy}" rx="5.6" ry="8.5" fill="{h_dark}" '
        f'stroke="{ink}" stroke-width="{thin}"/>'
    )
    g.append(
        f'<ellipse cx="{fx + 5}" cy="{fy}" rx="3.2" ry="5.0" fill="{h_recess}"/>'
    )

    g.append("</g>")
    return "".join(g)


def figure(x, y, s, t, seed=1):
    """
    Sable-inspired desert traveller (~110 x 265 ratio, anchor at feet bottom-center):
    - Ivory animal-skull mask (#E7D8C3, #F3E9D9, #B99B83, #49332D) with asymmetrical horns
    - Matte brick-red hood (#A8322D, #C14B40, #782923) merging into asymmetrical shoulder mantle
    - Rigid ivory-grey overlapping shoulder plates on character's right shoulder
    - Muted ochre-brown inner tunic (#B58A58) + overlapping aged leather waist straps (#76502F)
    - Oversized sage-grey nomadic trousers (#A6AC91, #C0C3A9, #939A80, #727A68, #4A4637)
    - Dark leather forearm bracers, gloved hands, and handmade desert boots (#70452B)
    """
    # Scale normalization so s=1.0 produces a ~102px tall figure matching scene scale
    u = s * 0.39
    ink = "#49332D"
    trouser_ink = "#4A4637"

    # Palette from material spec
    skull_main = "#E7D8C3"
    skull_light = "#F3E9D9"
    skull_recess = "#B99B83"

    red_main = "#A8322D"
    red_hi = "#C14B40"
    red_sh = "#782923"

    tunic_main = "#B58A58"
    tunic_hi = "#C9A16E"
    tunic_sh = "#80603D"

    leather_mid = "#76502F"
    leather_hi = "#96633A"
    leather_dark = "#493626"

    pant_main = "#A6AC91"
    pant_light = "#C0C3A9"
    pant_mid = "#939A80"
    pant_deep = "#727A68"

    boot_main = "#70452B"
    boot_sh = "#493125"
    boot_hi = "#93603A"
    boot_sole = "#3F3027"

    sw = 1.45 / u
    thin = 0.95 / u
    cid_cape = uid("cp")
    cid_pants = uid("pt")

    g = [f'<g transform="translate({f(x)} {f(y)}) scale({f(u)})">']

    # --- I. Boots & lower ankles (y: -55 to 0) ---
    # Viewer-left boot (character's right foot)
    g.append(
        f'<path d="M-24 -52 L-13 -52 L-12 -10 L-26 -10 Z" fill="{boot_sh}" '
        f'stroke="{ink}" stroke-width="{sw}" stroke-linejoin="round"/>'
    )
    g.append(
        f'<path d="M-26 -14 C-28 -8 -29 -3 -26 0 L-10 0 C-9 -4 -10 -10 -12 -14 Z" '
        f'fill="{boot_main}" stroke="{ink}" stroke-width="{sw}" stroke-linejoin="round"/>'
    )
    g.append(f'<rect x="-28" y="-3.5" width="18" height="3.5" rx="1" fill="{boot_sole}" stroke="{ink}" stroke-width="{thin}"/>')
    # Ankle wrap detail
    g.append(f'<line x1="-25" y1="-26" x2="-12" y2="-24" stroke="{ink}" stroke-width="{thin}"/>')
    g.append(f'<line x1="-25" y1="-20" x2="-12" y2="-22" stroke="{ink}" stroke-width="{thin}"/>')

    # Viewer-right boot (character's left foot, slightly forward)
    g.append(
        f'<path d="M10 -52 L22 -52 L23 -10 L10 -10 Z" fill="{boot_main}" '
        f'stroke="{ink}" stroke-width="{sw}" stroke-linejoin="round"/>'
    )
    g.append(
        f'<path d="M9 -14 C8 -8 8 -3 11 0 L27 0 C29 -4 26 -10 23 -14 Z" '
        f'fill="{boot_main}" stroke="{ink}" stroke-width="{sw}" stroke-linejoin="round"/>'
    )
    g.append(
        f'<path d="M14 -46 L19 -46 L19 -14 L14 -14 Z" fill="{boot_hi}" opacity="0.55"/>'
    )
    g.append(f'<rect x="9" y="-3.5" width="19" height="3.5" rx="1" fill="{boot_sole}" stroke="{ink}" stroke-width="{thin}"/>')
    g.append(f'<line x1="10" y1="-25" x2="23" y2="-23" stroke="{ink}" stroke-width="{thin}"/>')

    # --- G. Oversized sage-grey baggy trousers (y: -135 to -52) ---
    pants_d = (
        "M-26 -134 L24 -134 "
        "C38 -122 45 -102 42 -82 "
        "C40 -68 32 -58 24 -52 "
        "C18 -50 11 -51 7 -54 "
        "C4 -66 2 -82 0 -92 "
        "C-3 -82 -5 -66 -9 -53 "
        "C-14 -50 -22 -50 -27 -53 "
        "C-36 -60 -44 -72 -45 -88 "
        "C-46 -106 -38 -122 -26 -134 Z"
    )
    g.append(f'<clipPath id="{cid_pants}"><path d="{pants_d}"/></clipPath>')
    g.append(f'<path d="{pants_d}" fill="{pant_main}"/>')
    g.append(f'<g clip-path="url(#{cid_pants})">')
    # Shadowed left leg & deep inner folds
    g.append(
        f'<path d="M-48 -136 L-2 -136 L0 -48 L-48 -48 Z" fill="{pant_mid}" opacity="0.72"/>'
    )
    # Light fabric highlights on outer right thigh/knee
    g.append(
        f'<path d="M12 -128 C28 -118 36 -100 33 -80 C30 -68 24 -58 18 -54 L8 -56 C14 -72 16 -96 12 -128 Z" '
        f'fill="{pant_light}" opacity="0.8"/>'
    )
    # Deep fold shadows beneath waist, central crease, and knees
    g.append(
        f'<path d="M-30 -132 Q0 -124 28 -132 L26 -125 Q0 -118 -28 -125 Z" fill="{pant_deep}" opacity="0.8"/>'
    )
    g.append(
        f'<path d="M-3 -120 L2 -90 L-8 -54 L-1 -54 L5 -90 L1 -120 Z" fill="{pant_deep}" opacity="0.75"/>'
    )
    g.append(
        f'<path d="M-36 -86 Q-22 -80 -12 -88 Q-22 -74 -34 -78 Z" fill="{pant_deep}" opacity="0.65"/>'
    )
    g.append(
        f'<path d="M12 -84 Q24 -78 36 -85 Q24 -72 13 -76 Z" fill="{pant_deep}" opacity="0.6"/>'
    )
    g.append(
        hatch(
            poly([(-46, -135), (-2, -135), (-2, -50), (-46, -50)]),
            (-46, -135, -2, -50),
            trouser_ink, angle=68, gap=4.2, width=0.8, opacity=0.42, seed=seed + 3,
        )
    )
    g.append("</g>")
    g.append(f'<path d="{pants_d}" fill="none" stroke="{trouser_ink}" stroke-width="{sw}" stroke-linejoin="round"/>')
    # Hand-drawn crease lines
    g.append(
        f'<path d="M-22 -118 C-24 -102 -22 -84 -18 -66 M16 -116 C20 -98 18 -80 14 -64 M-1 -112 L0 -91" '
        f'fill="none" stroke="{trouser_ink}" stroke-width="{thin}" stroke-linecap="round" opacity="0.75"/>'
    )

    # --- H. Arms, leather bracers & gloved hands ---
    # Character's right arm (viewer-left, more exposed, hanging at slight outward angle)
    g.append(
        f'<path d="M-24 -176 L-33 -148 L-26 -146 L-17 -174 Z" fill="{tunic_sh}" '
        f'stroke="{ink}" stroke-width="{sw}" stroke-linejoin="round"/>'
    )
    # Leather bracer on forearm
    g.append(
        f'<path d="M-33 -148 L-39 -122 L-32 -120 L-26 -146 Z" fill="{leather_mid}" '
        f'stroke="{ink}" stroke-width="{sw}" stroke-linejoin="round"/>'
    )
    g.append(f'<line x1="-35" y1="-138" x2="-28" y2="-136" stroke="{ink}" stroke-width="{thin}"/>')
    g.append(f'<line x1="-37" y1="-129" x2="-30" y2="-127" stroke="{ink}" stroke-width="{thin}"/>')
    # Gloved right hand with relaxed separated fingers
    g.append(
        f'<path d="M-39 -122 C-42 -116 -42 -110 -39 -107 L-35 -108 L-35 -113 L-33 -107 L-30 -109 '
        f'L-32 -120 Z" fill="{leather_dark}" stroke="{ink}" stroke-width="{thin}" stroke-linejoin="round"/>'
    )

    # Character's left arm (viewer-right, emerging from beneath the long asymmetrical cape)
    g.append(
        f'<path d="M27 -144 L33 -121 L26 -119 L21 -142 Z" fill="{leather_mid}" '
        f'stroke="{ink}" stroke-width="{sw}" stroke-linejoin="round"/>'
    )
    g.append(
        f'<path d="M33 -121 C35 -115 34 -109 31 -107 L27 -109 L26 -119 Z" '
        f'fill="{leather_dark}" stroke="{ink}" stroke-width="{thin}" stroke-linejoin="round"/>'
    )

    # --- E & F. Inner ochre-brown tunic & overlapping waist straps (y: -195 to -130) ---
    g.append(
        f'<path d="M-21 -192 L20 -192 L24 -134 L-25 -134 Z" fill="{tunic_main}" '
        f'stroke="{ink}" stroke-width="{sw}" stroke-linejoin="round"/>'
    )
    g.append(
        f'<path d="M-21 -192 L-2 -192 L-4 -134 L-25 -134 Z" fill="{tunic_sh}" opacity="0.65"/>'
    )
    g.append(
        f'<path d="M4 -186 L16 -186 L18 -148 L5 -148 Z" fill="{tunic_hi}" opacity="0.65"/>'
    )
    # Overlapping vegetable-tanned leather waist bands & reddish-brown wrap
    g.append(
        f'<path d="M-26 -148 L24 -145 L25 -138 L-26 -141 Z" fill="{red_sh}" '
        f'stroke="{ink}" stroke-width="{thin}"/>'
    )
    g.append(
        f'<path d="M-27 -141 L25 -139 L26 -132 L-27 -134 Z" fill="{leather_mid}" '
        f'stroke="{ink}" stroke-width="{sw}"/>'
    )
    g.append(
        f'<path d="M-24 -135 L23 -131 L22 -127 L-24 -131 Z" fill="{leather_dark}" '
        f'stroke="{ink}" stroke-width="{thin}"/>'
    )
    g.append(f'<rect x="-6" y="-142" width="7" height="9" rx="1" fill="{leather_hi}" stroke="{ink}" stroke-width="{thin}"/>')

    # --- C. Asymmetrical brick-red shoulder cape / mantle ---
    # Extends farther down viewer-right side (character's left) while leaving viewer-left chest/shoulder partly visible
    cape_d = (
        "M-16 -198 "
        "C-26 -195 -33 -186 -34 -174 "
        "C-24 -171 -12 -167 -2 -162 "
        "C8 -155 17 -144 26 -128 "
        "L34 -135 L36 -152 L39 -158 "
        "C38 -176 31 -191 18 -198 Z"
    )
    g.append(f'<clipPath id="{cid_cape}"><path d="{cape_d}"/></clipPath>')
    g.append(f'<path d="{cape_d}" fill="{red_main}"/>')
    g.append(f'<g clip-path="url(#{cid_cape})">')
    # Darker overlapping folds & shadow side
    g.append(
        f'<path d="M-36 -200 L-4 -200 L6 -156 L-36 -166 Z" fill="{red_sh}" opacity="0.82"/>'
    )
    g.append(
        f'<path d="M8 -192 C20 -184 28 -164 31 -132 L39 -132 L38 -194 Z" fill="{red_hi}" opacity="0.72"/>'
    )
    g.append(
        f'<path d="M-8 -188 L12 -164 L26 -130 L18 -128 L4 -160 L-14 -182 Z" fill="{red_sh}" opacity="0.68"/>'
    )
    g.append(
        hatch(
            poly([(-36, -200), (2, -200), (10, -152), (-36, -162)]),
            (-36, -200, 10, -152),
            ink, angle=62, gap=3.4, width=0.85, opacity=0.58, seed=seed,
        )
    )
    g.append("</g>")
    g.append(f'<path d="{cape_d}" fill="none" stroke="{ink}" stroke-width="{sw}" stroke-linejoin="round"/>')
    # Angular fabric fold crease lines on mantle
    g.append(
        f'<path d="M-12 -186 L4 -165 M12 -184 L23 -150 M21 -176 L31 -140" '
        f'fill="none" stroke="{ink}" stroke-width="{thin}" stroke-linecap="round" opacity="0.78"/>'
    )

    # --- D. Rigid shoulder armour on character's right shoulder (viewer-left) ---
    for px, py, pw, ph, rot in [
        (-24, -193, 18, 9, -22),
        (-27, -186, 17, 8, -18),
        (-29, -179, 15, 7, -14),
    ]:
        g.append(
            f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="4" '
            f'transform="rotate({rot} {px + pw / 2} {py + ph / 2})" '
            f'fill="{skull_main}" stroke="{ink}" stroke-width="{thin}"/>'
        )
    g.append(f'<circle cx="-21" cy="-189" r="1.1" fill="{ink}"/>')
    g.append(f'<circle cx="-24" cy="-182" r="1.1" fill="{ink}"/>')

    # --- B. Red hood + ivory animal-skull mask + asymmetrical horns (y: -265 to -192) ---
    # Deep red hood rising behind and framing the skull mask
    hood_d = (
        "M-16 -196 "
        "C-20 -208 -19 -226 -11 -234 "
        "C-4 -239 7 -239 14 -233 "
        "C21 -225 22 -208 17 -196 "
        "C7 -192 -6 -192 -16 -196 Z"
    )
    g.append(f'<path d="{hood_d}" fill="{red_sh}" stroke="{ink}" stroke-width="{sw}" stroke-linejoin="round"/>')
    g.append(
        f'<path d="M5 -234 C14 -230 18 -216 15 -198 L9 -198 C12 -214 9 -226 2 -232 Z" '
        f'fill="{red_main}" opacity="0.85"/>'
    )

    # Two asymmetrical organic horns emerging from upper skull
    # Left horn: straighter, slightly angled upward
    g.append(
        f'<path d="M-9 -228 C-10 -240 -11 -252 -13 -263 C-9 -254 -6 -242 -4 -229 Z" '
        f'fill="{leather_mid}" stroke="{ink}" stroke-width="{thin}" stroke-linejoin="round"/>'
    )
    g.append(
        f'<path d="M-8 -232 L-11 -256" stroke="{leather_hi}" stroke-width="{0.9 / u}" stroke-linecap="round"/>'
    )
    # Right horn: bends outward more noticeably with curved tip
    g.append(
        f'<path d="M5 -229 C8 -240 13 -251 20 -261 C17 -249 13 -238 10 -228 Z" '
        f'fill="{leather_mid}" stroke="{ink}" stroke-width="{thin}" stroke-linejoin="round"/>'
    )
    g.append(
        f'<path d="M8 -232 C11 -241 14 -249 18 -256" fill="none" stroke="{leather_hi}" '
        f'stroke-width="{0.9 / u}" stroke-linecap="round"/>'
    )

    # Elongated animal-skull mask (deer / antelope structure)
    mask_d = (
        "M-11 -222 "
        "C-11 -230 -5 -234 1 -234 "
        "C7 -234 12 -229 12 -221 "
        "C12 -215 10 -211 9 -207 "
        "C8 -201 6 -196 1 -195 "
        "C-4 -196 -7 -201 -8 -207 "
        "C-9 -211 -11 -216 -11 -222 Z"
    )
    g.append(f'<path d="{mask_d}" fill="{skull_main}" stroke="{ink}" stroke-width="{sw}" stroke-linejoin="round"/>')
    # Highlight on forehead & nasal bridge
    g.append(
        f'<path d="M-3 -231 C2 -232 7 -229 8 -222 L5 -202 L0 -201 L-1 -222 Z" '
        f'fill="{skull_light}" opacity="0.88"/>'
    )
    # Recessed cheek & under-brow shading
    g.append(
        f'<path d="M-9 -217 L-5 -212 L-6 -201 L-9 -208 Z" fill="{skull_recess}" opacity="0.85"/>'
    )
    g.append(
        f'<path d="M9 -216 L6 -211 L6 -201 L9 -208 Z" fill="{skull_recess}" opacity="0.65"/>'
    )
    # Dark recessed eye openings
    g.append(
        f'<path d="M-8 -219 L-2 -217 L-3 -213 L-8 -215 Z" fill="{ink}"/>'
    )
    g.append(
        f'<path d="M9 -219 L3 -217 L4 -213 L9 -215 Z" fill="{ink}"/>'
    )
    # Small nostril markings on lower muzzle
    g.append(f'<circle cx="-1.5" cy="-200" r="1.0" fill="{ink}"/>')
    g.append(f'<circle cx="3.0" cy="-200" r="1.0" fill="{ink}"/>')

    g.append("</g>")
    return "".join(g)


def figure_shadow(x, y, s, t, seed):
    """Long cast shadow falling to the left (light comes from the planet on the right)."""
    L = 96 * s
    pts = [
        (x - 10 * s, y),
        (x + 12 * s, y),
        (x - L * 0.55, y + 4 * s),
        (x - L, y + 5.5 * s),
        (x - L - 4 * s, y + 7 * s),
        (x - L * 0.4, y + 8.5 * s),
        (x - 8 * s, y + 4 * s),
    ]
    return (
        poly(pts, fill=t["shadow"], opacity=0.55)
        + hatch(poly(pts), bbox(pts), t["ink"], angle=18, gap=2.6, width=0.7, opacity=0.5, seed=seed)
    )


def caption_box(x, y, w, h, t, offset=4):
    return (
        f'<rect x="{x + offset}" y="{y + offset}" width="{w}" height="{h}" fill="{t["ink"]}" opacity="0.88"/>'
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{t["panel"]}" stroke="{t["frame"]}" stroke-width="1.8"/>'
    )


def svg_open(w, h):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'


def panel_frame(x, y, w, h, t):
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="none" stroke="{t["frame"]}" stroke-width="2"/>'
        f'<rect x="{x + 5}" y="{y + 5}" width="{w - 10}" height="{h - 10}" fill="none" '
        f'stroke="{t["frame"]}" stroke-width="0.7" opacity="0.45"/>'
    )


# --------------------------------------------------------------------------- #
#  HERO
# --------------------------------------------------------------------------- #
def generate_hero_svg(theme_name, t):
    W, H, HZ = 840, 320, 202
    ink = t["ink"]
    pid = f"panel-{theme_name}"
    o = [
        svg_open(W, H),
        f'<defs><clipPath id="{pid}"><rect x="6" y="6" width="828" height="308" rx="2"/></clipPath></defs>',
        f'<rect width="{W}" height="{H}" fill="{t["bg"]}"/>',
        f'<g clip-path="url(#{pid})">',
    ]

    # Sky
    sky_cols = sky_colors(t["sky_top"], t["sky_bot"], 11, 0.9)
    o.append(bands(6, 6, 828, HZ - 6, sky_cols, seed=3))
    o.append(starfield(6, 6, 828, 150, t, seed=5, n=110))

    # Ringed planet
    o.append(planet(708, 92, 44, t, tilt=-16))

    # Far skyline
    far = skyline(6, 834, HZ + 4, 10, 44, seed=21, spires=0.35)
    o.append(haze_skyline(far, t, t["far"], 31, sky_cols[-1]))

    # Ground planes
    gcols = [mix(t["g1"], t["sky_bot"], 0.62), mix(t["g1"], t["sky_bot"], 0.32), t["g1"], t["g1"]]
    o.append(bands(6, HZ, 828, 314 - HZ, gcols, seed=8))
    o.append(f'<line x1="6" y1="{HZ}" x2="834" y2="{HZ}" stroke="{ink}" stroke-width="1.4" opacity="0.7"/>')

    # Varied architecture and rock formations
    o.append(cast_shadow(586, HZ + 8, 70, 14, t, 51))
    o.append(cast_shadow(118, HZ + 8, 90, 12, t, 52))
    o.append(arch_ruin(76, HZ + 8, 154, 72, t, mix(t["mid"], t["far"], 0.38), 61, sw=1.45))
    o.append(canyon_butte(182, HZ + 8, 148, 56, t, mix(t["mid"], t["far"], 0.28), 62, sw=1.45))
    o.append(spire(544, HZ + 8, 70, 54, t, mix(t["mid"], t["accents"][3], 0.25), seed=41))
    o.append(dome_tower(642, HZ + 8, 122, 68, t, t["mid"], 63, sw=1.5))
    o.append(canyon_butte(786, HZ + 8, 126, 86, t, t["near"], 64, sw=1.55))

    for sx, sy, ss, c, r in (
        (596, 64, 7.2, t["accents"][3], 14),
        (498, 96, 5.0, t["accents"][1], -10),
        (592, 122, 4.0, t["accents"][0], 22),
        (490, 52, 3.4, t["accents"][4], 8),
    ):
        o.append(shard(sx, sy, ss, t, c, r))

    # Dunes
    _, r1 = make_ridge(6, 834, 230, [(5, 0.021, 0.3), (3, 0.055, 1.2)])
    o.append(dune_layer(r1, 314, t["g1"], t, seed=71, shade_k=60, maxd=18))
    fn2, r2 = make_ridge(6, 834, 258, [(9, 0.012, 2.1), (4, 0.041, 0.5)])
    o.append(dune_layer(r2, 314, t["g2"], t, seed=72, shade_k=80, maxd=24))

    # Lone masked wanderer + modular glider behind them
    fx = 316
    fy = fn2(fx) + 1
    o.append(glider(fx + 66, fy - 12, 0.85, t, hovering=True, seed=94))
    o.append(figure_shadow(fx, fy, 1.0, t, 91))
    o.append(figure(fx, fy, 1.0, t, seed=92))

    _, r3 = make_ridge(6, 834, 294, [(9, 0.009, 4.1), (5, 0.03, 2.0)])
    o.append(dune_layer(r3, 314, t["g3"], t, seed=73, shade_k=90, maxd=22, ripples=6))

    # Foreground set dressing
    o.append(plant(790, 300, 38, t, t["accents"][2], 81))
    o.append(plant(808, 304, 26, t, mix(t["accents"][2], t["accents"][1], 0.4), 82, n=5))
    o.append(boulder(742, 312, 78, 36, t, t["near"], 83))
    o.append(boulder(46, 314, 62, 30, t, t["near"], 84))

    # Comic caption box
    bx, by, bw, bh = 28, 22, 474, 122
    o.append(caption_box(bx, by, bw, bh, t))
    o.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="22" fill="{t["strip"]}"/>')
    o.append(f'<line x1="{bx}" y1="{by + 22}" x2="{bx + bw}" y2="{by + 22}" stroke="{t["frame"]}" stroke-width="1.4"/>')
    o.append(f'<rect x="{bx + 12}" y="{by + 6}" width="10" height="10" fill="{t["accents"][0]}" stroke="{t["frame"]}" stroke-width="1.2"/>')
    o.append(f'<text x="{bx + 30}" y="{by + 15.5}" font-family="{MONO}" font-size="11" letter-spacing="2.2" fill="{t["text"]}">ARCHIVE · JALPAN04</text>')
    o.append(f'<text x="{bx + bw - 14}" y="{by + 15.5}" text-anchor="end" font-family="{MONO}" font-size="10.5" fill="{t["muted"]}">PLATE 01</text>')
    o.append(f'<text x="{bx + 20}" y="{by + 60}" font-family="{SANS}" font-size="34" font-weight="700" letter-spacing="-0.8" fill="{t["text"]}">Jalpan Vyas</text>')
    o.append(f'<text x="{bx + 20}" y="{by + 82}" font-family="{MONO}" font-size="12.5" fill="{t["muted"]}">Systems, local-first AI, and computational architecture.</text>')
    o.append(f'<line x1="{bx + 20}" y1="{by + 93}" x2="{bx + bw - 20}" y2="{by + 93}" stroke="{t["frame"]}" stroke-width="0.8" stroke-dasharray="2 3" opacity="0.6"/>')
    o.append(f'<rect x="{bx + 20}" y="{by + 101}" width="9" height="9" fill="{t["accents"][1]}" stroke="{t["frame"]}" stroke-width="1.2"/>')
    o.append(f'<text x="{bx + 36}" y="{by + 109.5}" font-family="{MONO}" font-size="11" fill="{t["text"]}">AHMEDABAD · RUST · PYTHON · C++ · UIT &amp; VASTU SHILPA SANGATH</text>')

    o.append("</g>")
    o.append(panel_frame(6, 6, 828, 308, t))
    o.append("</svg>")
    return "".join(o)


# --------------------------------------------------------------------------- #
#  REPOS (4 cards, each with its own Moebius vignette)
# --------------------------------------------------------------------------- #
def vignette(kind, w, h, t, seed, accent):
    ink = t["ink"]
    hz = h * 0.6
    cols = sky_colors(t["sky_top"], t["sky_bot"], 6, 0.9)
    o = [
        bands(0, 0, w, hz, cols, seed=seed, dot=1.8),
        starfield(0, 0, w, hz * 0.8, t, seed=seed, n=40),
    ]
    far = skyline(0, w, hz + 2, 4, 16, seed=seed + 3, wmin=18, wmax=44, spires=0.3)
    gcols = [mix(t["g1"], t["sky_bot"], 0.5), t["g1"], t["g1"]]
    sunx = w * (0.76 if kind % 2 == 0 else 0.22)

    if kind in (1, 3):
        o.append(planet(sunx, hz * 0.5, 15, t, tilt=-14))
    else:
        o.append(sun_disc(sunx, hz - 4, 17, t))
    o.append(haze_skyline(far, t, t["far"], seed + 4, cols[-1], outline=0.9))
    o.append(bands(0, hz, w, h - hz, gcols, seed=seed + 1, dot=1.6))
    o.append(f'<line x1="0" y1="{f(hz)}" x2="{w}" y2="{f(hz)}" stroke="{ink}" stroke-width="1.1" opacity="0.7"/>')

    base = hz + 5
    if kind == 0:
        o.append(arch_ruin(w * 0.33, base, hz - 28, 46, t, t["mid"], seed + 5, sw=1.3))
        o.append(canyon_butte(w * 0.52, base, hz - 20, 34, t, t["near"], seed + 6, sw=1.3))
    elif kind == 1:
        o.append(spire(w * 0.55, base, hz - 28, 30, t, mix(t["mid"], t["accents"][3], 0.25), seed + 5, sw=1.3,
                       discs=(0.4,), door=False))
        o.append(dome_tower(w * 0.22, base, hz - 18, 38, t, t["near"], seed + 6, sw=1.3))
    elif kind == 2:
        o.append(canyon_butte(w * 0.62, base, hz - 32, 56, t, t["mid"], seed + 5, sw=1.3))
        o.append(mesa(w * 0.3, base, hz - 16, 24, 50, t, t["near"], seed + 6, steps=1, sw=1.3))
    else:
        o.append(dome_tower(w * 0.72, base, hz - 22, 42, t, t["mid"], seed + 5, sw=1.3))
        for sx, sy, ss, c in (
            (w * 0.5, hz * 0.45, 5, accent),
            (w * 0.58, hz * 0.7, 3, t["accents"][1]),
            (w * 0.42, hz * 0.7, 2.6, t["accents"][4]),
        ):
            o.append(shard(sx, sy, ss, t, c, 12))

    fn, rp = make_ridge(0, w, hz + 14, [(3.5, 0.03, seed), (2, 0.09, seed * 2)], step=5)
    o.append(dune_layer(rp, h, t["g2"], t, seed=seed + 7, shade_k=60, maxd=12, hatch_gap=2.6, ripples=3))
    if kind == 0:
        fx = w * 0.18
        o.append(figure_shadow(fx, fn(fx) + 1, 0.36, t, seed))
        o.append(figure(fx, fn(fx) + 1, 0.36, t, seed=seed))
    elif kind == 2:
        fx = w * 0.80
        o.append(glider(fx + 22, fn(fx) - 4, 0.32, t, hovering=True, seed=seed + 2))
        o.append(figure_shadow(fx, fn(fx) + 1, 0.36, t, seed))
        o.append(figure(fx, fn(fx) + 1, 0.36, t, seed=seed))
    else:
        o.append(plant(w * 0.9, fn(w * 0.9) + 2, 16, t, t["accents"][2], seed + 8, n=5))
    return "".join(o)


def generate_repo_card_svg(theme_name, t, repo, idx):
    card_w, card_h, vig_h = 408, 170, 80
    accent = t["accents"][idx % len(t["accents"])]
    d1 = wrap_text(repo["desc"], max_chars=50, max_lines=2)
    l1, l2 = (esc(d1[0]) if d1 else ""), (esc(d1[1]) if len(d1) > 1 else "")
    cid = f"card-{theme_name}-{idx}"
    stat_label = f'★ {repo["stars"]}' if repo.get("stars", 0) > 0 else f'{repo["commits"]} COMMITS'
    title = repo["name"] if repo.get("owner", USERNAME).lower() == USERNAME.lower() else f'{repo["owner"]}/{repo["name"]}'

    o = [
        svg_open(card_w, card_h),
        f'<clipPath id="{cid}"><rect x="0" y="0" width="{card_w}" height="{vig_h}"/></clipPath>',
        f'<rect width="{card_w}" height="{card_h}" rx="2" fill="{t["panel"]}"/>',
        f'<g clip-path="url(#{cid})">{vignette(idx % 4, card_w, vig_h, t, 100 + idx * 17, accent)}</g>',
        f'<rect x="10" y="9" width="28" height="16" fill="{t["panel"]}" stroke="{t["frame"]}" stroke-width="1.2"/>',
        f'<text x="24" y="20.5" text-anchor="middle" font-family="{MONO}" font-size="10.5" font-weight="700" fill="{t["text"]}">0{idx + 1}</text>',
        f'<line x1="0" y1="{vig_h}" x2="{card_w}" y2="{vig_h}" stroke="{t["frame"]}" stroke-width="1.5"/>',
        f'<rect x="0" y="{vig_h}" width="{card_w}" height="28" fill="{t["strip"]}"/>',
        f'<line x1="0" y1="{vig_h + 28}" x2="{card_w}" y2="{vig_h + 28}" stroke="{t["frame"]}" stroke-width="1.2"/>',
        f'<rect x="14" y="{vig_h + 8}" width="12" height="12" fill="{accent}" stroke="{t["frame"]}" stroke-width="1.3"/>',
        f'<text x="34" y="{vig_h + 19}" font-family="{MONO}" font-size="13.5" font-weight="700" fill="{t["text"]}">{esc(title)}</text>',
        f'<text x="{card_w - 14}" y="{vig_h + 18.5}" text-anchor="end" font-family="{MONO}" font-size="11.5" font-weight="600" fill="{t["text"]}">{stat_label}</text>',
        f'<text x="14" y="{vig_h + 47}" font-family="{SANS}" font-size="12.5" fill="{t["text"]}">{l1}</text>',
        f'<text x="14" y="{vig_h + 63}" font-family="{SANS}" font-size="12.5" fill="{t["text"]}">{l2}</text>',
        f'<text x="14" y="{card_h - 9}" font-family="{MONO}" font-size="10.5" fill="{t["muted"]}">PRIMARY · {esc(repo["lang"].upper())}</text>',
        f'<text x="{card_w - 14}" y="{card_h - 9}" text-anchor="end" font-family="{MONO}" font-size="10.5" fill="{t["muted"]}">OPEN REPO -&gt;</text>',
        f'<rect width="{card_w}" height="{card_h}" rx="2" fill="none" stroke="{t["frame"]}" stroke-width="1.7"/>',
        "</svg>",
    ]
    return "".join(o)


# --------------------------------------------------------------------------- #
#  STACK: the language distribution as a varied skyline of structures
# --------------------------------------------------------------------------- #
def generate_stack_svg(theme_name, t, languages):
    W, H, HZ = 840, 290, 200
    ink = t["ink"]
    pid = f"stack-{theme_name}"
    o = [
        svg_open(W, H),
        f'<defs><clipPath id="{pid}"><rect x="6" y="6" width="828" height="{H - 12}" rx="2"/></clipPath></defs>',
        f'<rect width="{W}" height="{H}" fill="{t["bg"]}"/>',
        f'<g clip-path="url(#{pid})">',
    ]
    cols = sky_colors(t["sky_top"], t["sky_bot"], 10, 0.9)
    o.append(bands(6, 6, 828, HZ - 6, cols, seed=9))
    o.append(starfield(6, 6, 828, 120, t, seed=15, n=80))
    o.append(sun_disc(696, 102, 24, t))
    far = skyline(6, 834, HZ + 3, 8, 34, seed=33, spires=0.3)
    o.append(haze_skyline(far, t, t["far"], 35, cols[-1]))
    gcols = [mix(t["g1"], t["sky_bot"], 0.55), mix(t["g1"], t["sky_bot"], 0.25), t["g1"], t["g1"]]
    o.append(bands(6, HZ, 828, H - 6 - HZ, gcols, seed=10))
    o.append(f'<line x1="6" y1="{HZ}" x2="834" y2="{HZ}" stroke="{ink}" stroke-width="1.3" opacity="0.7"/>')

    n = max(len(languages), 1)
    slot = (828 - 40) / n
    maxp = max(p for _, p in languages) or 1
    base = HZ + 10
    for i, (lang, pct) in enumerate(languages):
        cx = 26 + slot * (i + 0.5)
        hgt = 44 + 96 * (pct / maxp)
        top = base - hgt
        col = t["accents"][i % len(t["accents"])]
        kind = i % 4
        if kind == 0:
            wb = min(slot * 0.74, 114)
            o.append(cast_shadow(cx - wb / 2 + 4, base, 40, 10, t, 200 + i))
            o.append(mesa(cx, base, top, wb * 0.62, wb, t, col, 300 + i, lean=-4, steps=2 if hgt > 90 else 1, door=True))
        elif kind == 1:
            w = min(slot * 0.52, 74)
            o.append(cast_shadow(cx - w / 2 + 4, base, 36, 9, t, 200 + i))
            o.append(spire(cx, base, top + hgt * 0.1, w, t, col, 300 + i, discs=(0.34, 0.6) if hgt > 90 else (0.45,),
                           door=False))
        elif kind == 2:
            wc = min(slot * 0.66, 98)
            o.append(cast_shadow(cx - wc / 2 + 4, base, 38, 9, t, 200 + i))
            o.append(canyon_butte(cx, base, top, wc, t, col, 300 + i, sw=1.5))
        else:
            wd = min(slot * 0.64, 94)
            o.append(cast_shadow(cx - wd / 2 + 4, base, 36, 9, t, 200 + i))
            o.append(dome_tower(cx, base, top + hgt * 0.08, wd, t, col, 300 + i, sw=1.5))

    _, rp = make_ridge(6, 834, 222, [(3.5, 0.02, 0.8), (2, 0.06, 2.0)])
    o.append(dune_layer(rp, H - 6, t["g2"], t, seed=77, shade_k=50, maxd=10, ripples=0))

    for i, (lang, pct) in enumerate(languages):
        cx = 26 + slot * (i + 0.5)
        o.append(f'<text x="{f(cx)}" y="248" text-anchor="middle" font-family="{MONO}" font-size="12.5" font-weight="700" fill="{t["text"]}">{esc(lang)}</text>')
        o.append(f'<text x="{f(cx)}" y="267" text-anchor="middle" font-family="{MONO}" font-size="12" fill="{t["text"]}" opacity="0.85">{pct}%</text>')

    # Caption boxes
    o.append(caption_box(22, 20, 386, 26, t, offset=3))
    o.append(f'<rect x="32" y="29" width="9" height="9" fill="{t["accents"][0]}" stroke="{t["frame"]}" stroke-width="1.2"/>')
    o.append(f'<text x="48" y="37.5" font-family="{MONO}" font-size="11" font-weight="700" letter-spacing="1.2" fill="{t["text"]}">LANGUAGE DISTRIBUTION · REPOSITORY WEIGHT</text>')
    updated = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    o.append(caption_box(668, 20, 146, 26, t, offset=3))
    o.append(f'<text x="741" y="37.5" text-anchor="middle" font-family="{MONO}" font-size="11" fill="{t["muted"]}">SYNCED {updated}</text>')

    o.append("</g>")
    o.append(panel_frame(6, 6, 828, H - 12, t))
    o.append("</svg>")
    return "".join(o)


# --------------------------------------------------------------------------- #
def main():
    os.makedirs("assets", exist_ok=True)
    data = fetch_github_data()
    for theme_name, palette in THEMES.items():
        with open(f"assets/hero-{theme_name}.svg", "w", encoding="utf-8") as fh:
            fh.write(generate_hero_svg(theme_name, palette))
        for idx, repo in enumerate(data["repos"]):
            with open(f"assets/repo-{idx + 1}-{theme_name}.svg", "w", encoding="utf-8") as fh:
                fh.write(generate_repo_card_svg(theme_name, palette, repo, idx))
        with open(f"assets/stack-{theme_name}.svg", "w", encoding="utf-8") as fh:
            fh.write(generate_stack_svg(theme_name, palette, data["languages"]))


if __name__ == "__main__":
    main()
