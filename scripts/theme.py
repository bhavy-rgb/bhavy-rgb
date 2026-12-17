"""Shared black & white theme for the ARISE profile assets.

Pure string builders: no dependencies, no state. Every asset file that this
package produces is a standalone SVG with no external references.
"""

import random
from xml.sax.saxutils import escape

MONO = "'Courier New', Courier, 'DejaVu Sans Mono', monospace"

BG    = "#000000"
INK   = "#f6f6f6"
SOFT  = "#d2d2d2"
DIM   = "#8d8d8d"
FAINT = "#5e5e5e"
RULE  = "#3c3c3c"
GRID  = "#1d1d1d"

MONTHS = ("JAN", "FEB", "MAR", "APR", "MAY", "JUN",
          "JUL", "AUG", "SEP", "OCT", "NOV", "DEC")

# heatmap intensity for contribution levels 1..4
LEVELS = (None, 0.20, 0.42, 0.66, 0.92)


def esc(s):
    return escape(str(s))


def text(x, y, s, size=12, fill=INK, op=1.0, ls=0, anchor="start",
         weight="normal", sid=None):
    a = f' text-anchor="{anchor}"' if anchor != "start" else ""
    l = f' letter-spacing="{ls}"' if ls else ""
    w = f' font-weight="{weight}"' if weight != "normal" else ""
    o = f' opacity="{op}"' if op != 1.0 else ""
    i = f' id="{sid}"' if sid else ""
    return (f'<text{i} x="{x}" y="{y}" font-family="{MONO}" font-size="{size}"'
            f' fill="{fill}"{a}{l}{w}{o} xml:space="preserve">{esc(s)}</text>')


def anim(attr, values=None, to=None, frm=None, dur="0.4s", begin="0s",
         repeat="1", freeze=True, calc=None):
    p = [f'attributeName="{attr}"']
    if values is not None:
        p.append(f'values="{values}"')
    if frm is not None:
        p.append(f'from="{frm}"')
    if to is not None:
        p.append(f'to="{to}"')
    p += [f'dur="{dur}"', f'begin="{begin}"', f'repeatCount="{repeat}"']
    if calc:
        p.append(f'calcMode="{calc}"')
    if freeze:
        p.append('fill="freeze"')
    return "<animate " + " ".join(p) + "/>"


def fade(begin, dur=0.8, to=1.0):
    """Reveal from 0. The element's own attribute stays at the final value,
    so a viewer that ignores SMIL still renders it."""
    return anim("opacity", frm="0", to=f"{to}", dur=f"{dur}s", begin=f"{begin}s")


# ------------------------------------------------------------------ scaffolding
def defs(seed=20261217):
    rnd = random.Random(seed)
    grain = "".join(
        f'<rect x="{rnd.randrange(0, 72)}" y="{rnd.randrange(0, 72)}" width="1" height="1"/>'
        for _ in range(150))
    return (
        '<defs>'
        f'<pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse">'
        f'<path d="M40 0H0V40" fill="none" stroke="{GRID}" stroke-width="1"/></pattern>'
        f'<pattern id="grain" width="72" height="72" patternUnits="userSpaceOnUse" '
        f'fill="#ffffff">{grain}</pattern>'
        '<pattern id="halftone" width="6" height="6" patternUnits="userSpaceOnUse">'
        '<circle cx="3" cy="3" r="1.15" fill="#ffffff"/></pattern>'
        '<pattern id="dots" width="4" height="4" patternUnits="userSpaceOnUse">'
        '<circle cx="2" cy="2" r="0.7" fill="#ffffff"/></pattern>'
        '<linearGradient id="fadeDown" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#000000"/><stop offset="52%" stop-color="#000000"/>'
        '<stop offset="100%" stop-color="#ffffff"/></linearGradient>'
        '<mask id="halftoneMask"><rect width="1200" height="900" fill="url(#fadeDown)"/></mask>'
        '<radialGradient id="vig" cx="50%" cy="46%" r="62%">'
        '<stop offset="0%" stop-color="#ffffff" stop-opacity="0.055"/>'
        '<stop offset="100%" stop-color="#ffffff" stop-opacity="0"/></radialGradient>'
        '</defs>')


def chrome(w, h, tick=True):
    """Background, texture, frame and corner ticks."""
    out = [f'<rect width="{w}" height="{h}" fill="{BG}"/>',
           f'<rect width="{w}" height="{h}" fill="url(#vig)"/>',
           f'<rect width="{w}" height="{h}" fill="url(#grid)" opacity="0.9"/>',
           f'<rect width="{w}" height="{h}" fill="url(#halftone)" '
           f'mask="url(#halftoneMask)" opacity="0.30"/>',
           f'<rect width="{w}" height="{h}" fill="url(#grain)" opacity="0.12"/>',
           f'<rect x="26" y="26" width="{w - 52}" height="{h - 52}" fill="none" '
           f'stroke="#ffffff" stroke-width="1" opacity="0.16"/>']
    if tick:
        for cx, cy, dx, dy in [(26, 26, 1, 1), (w - 26, 26, -1, 1),
                               (26, h - 26, 1, -1), (w - 26, h - 26, -1, -1)]:
            out.append(f'<path d="M{cx} {cy + dy * 22}V{cy}H{cx + dx * 22}" fill="none" '
                       f'stroke="#ffffff" stroke-width="1.6" opacity="0.4"/>')
    return "\n".join(out)


# ------------------------------------------------------------------ widgets
def heatmap(weeks, x0, y0, cell=14, gap=5):
    """GitHub-style contribution grid, monochrome. `weeks` is the
    contributionCalendar.weeks list from GraphQL."""
    pitch = cell + gap
    out = ['<g id="heatmap">']

    last_key, last_x = None, -999
    for wi, week in enumerate(weeks):
        days = week.get("contributionDays") or []
        if not days:
            continue
        d0 = days[0]["date"]
        key = (int(d0[:4]), int(d0[5:7]))
        x = x0 + wi * pitch
        if key != last_key:
            if x - last_x >= 34:
                out.append(text(x, y0 - 9, MONTHS[key[1] - 1], size=8.5, fill=DIM, ls=1.4))
                last_x = x
            last_key = key

    for wi, week in enumerate(weeks):
        for day in week.get("contributionDays") or []:
            wd = int(day["weekday"])
            c = int(day["contributionCount"])
            lvl = 0 if c == 0 else 1 if c < 3 else 2 if c < 6 else 3 if c < 10 else 4
            x = x0 + wi * pitch
            y = y0 + wd * pitch
            if lvl == 0:
                out.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" '
                           f'fill="#101010"/>')
            else:
                out.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" '
                           f'fill="#ffffff" opacity="{LEVELS[lvl]}"/>')

    for wd, name in ((1, "MON"), (3, "WED"), (5, "FRI")):
        out.append(text(x0 - 12, y0 + wd * pitch + cell - 2, name,
                        size=8, fill=FAINT, ls=1, anchor="end"))
    out.append('</g>')
    return "\n".join(out)


def legend(x, y):
    """LESS [][][][] MORE, right-aligned from x."""
    out = [text(x - 116, y, "LESS", size=8, fill=FAINT, ls=1.2)]
    for i in range(5):
        op = 0 if i == 0 else LEVELS[i]
        fill = "#101010" if i == 0 else "#ffffff"
        out.append(f'<rect x="{x - 86 + i * 15}" y="{y - 8}" width="11" height="11" '
                   f'fill="{fill}" opacity="{op if i else 1}"/>')
    out.append(text(x, y, "MORE", size=8, fill=FAINT, ls=1.2, anchor="end"))
    return "\n".join(out)


def skill_bars(langs, x, y, width=430, row_h=38, max_rows=6):
    """languages as (name, share 0..1) -> label + pct + textured bar."""
    out = ['<g id="skills">']
    for i, (name, share) in enumerate(langs[:max_rows]):
        yy = y + i * row_h
        bw = max(4.0, width * share)
        out.append(text(x, yy, name.upper(), size=11.5, fill=SOFT, ls=1.6))
        out.append(text(x + width, yy, f"{share * 100:.0f}%", size=11.5, fill=INK,
                        ls=0.5, anchor="end"))
        out.append(f'<rect x="{x}" y="{yy + 9}" width="{width}" height="7" '
                   f'fill="url(#dots)" opacity="0.35"/>')
        out.append(f'<rect x="{x}" y="{yy + 9}" width="{bw:.1f}" height="7" '
                   f'fill="{INK}" opacity="0.88"/>')
    out.append('</g>')
    return "\n".join(out)


def counter(x, y, value, label, size=24):
    """Big number over a small spaced label."""
    return (text(x, y, value, size=size, fill=INK, weight="bold", ls=1)
            + "\n" + text(x, y + 22, label, size=9, fill=DIM, ls=2.4))
