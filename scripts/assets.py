"""Builds the activity and skills cards in the same monochrome theme.

Both builders take plain dicts, so they can be driven by update_stats.py on
every scheduled run. Nothing here touches the network or the filesystem.
"""

from theme import (MONO, INK, SOFT, DIM, FAINT, RULE, esc, text, fade, anim,
                   defs, chrome, heatmap, skill_bars, counter)

ACTIVITY_W, ACTIVITY_H = 1200, 340
SKILLS_W, SKILLS_H = 1200, 350

FOCUS = ("FULL STACK WEB", "DATA STRUCTURES & ALGORITHMS", "MACHINE LEARNING (BASIC)")
COUNTER_X = (92, 392, 668, 940)


def build_activity_svg(data):
    weeks = data["weeks"]
    w, h = ACTIVITY_W, ACTIVITY_H
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
         f'viewBox="0 0 {w} {h}" role="img" aria-labelledby="t d">',
         '<title id="t">ARISE - contribution log</title>',
         '<desc id="d">Last twelve months of contributions as a monochrome grid, '
         'with totals and streaks.</desc>',
         defs(), chrome(w, h)]

    s.append(f'<g>{fade(0.1, 0.7)}')
    s.append(text(70, 50, "[COMMIT LOG]  ·  LAST 12 MONTHS", size=12, fill=SOFT, ls=3.2))
    s.append(text(1130, 50, data["range_label"], size=11, fill=FAINT, ls=2, anchor="end"))
    s.append('</g>')
    s.append(f'<line x1="70" y1="66" x2="1130" y2="66" stroke="{RULE}" stroke-width="1">'
             + fade(0.25) + '</line>')

    s.append(f'<g>{fade(0.45, 1.0)}')
    s.append(heatmap(weeks, 150, 106))
    s.append('</g>')

    s.append(f'<line x1="70" y1="252" x2="1130" y2="252" stroke="{RULE}" stroke-width="1">'
             + fade(1.3) + '</line>')
    s.append(f'<g>{fade(1.45, 0.8)}')
    for i, (value, label) in enumerate((
            (data["total"], "CONTRIBUTIONS"),
            (data["active_days"], "ACTIVE DAYS"),
            (data["current_streak"], "CURRENT STREAK"),
            (data["longest_streak"], "LONGEST STREAK"))):
        s.append(counter(COUNTER_X[i], 288, value, label))
    s.append('</g>')
    s.append('</svg>')
    return "\n".join(s)


def build_skills_svg(data):
    langs = data["langs"]
    w, h = SKILLS_W, SKILLS_H
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
         f'viewBox="0 0 {w} {h}" role="img" aria-labelledby="t d">',
         '<title id="t">ARISE - project skills</title>',
         '<desc id="d">Language breakdown across public repositories and focus areas.</desc>',
         defs(seed=77123), chrome(w, h)]

    s.append(f'<g>{fade(0.1, 0.7)}')
    s.append(text(70, 50, "[PROJECT SKILLS]  ·  LANGUAGE BREAKDOWN", size=12, fill=SOFT, ls=3.2))
    s.append(text(1130, 50, f"{data['repos']} PUBLIC REPOS  ·  FORKS EXCLUDED",
                  size=11, fill=FAINT, ls=2, anchor="end"))
    s.append('</g>')
    s.append(f'<line x1="70" y1="66" x2="1130" y2="66" stroke="{RULE}" stroke-width="1">'
             + fade(0.25) + '</line>')

    s.append(f'<g>{fade(0.45, 0.9)}')
    s.append(skill_bars(langs, 70, 106, width=430, row_h=38))
    s.append('</g>')

    s.append(f'<line x1="560" y1="92" x2="560" y2="318" stroke="{RULE}" stroke-width="1">'
             + fade(0.6, to=0.8) + '</line>')

    s.append(f'<g>{fade(0.75, 0.9)}')
    s.append(text(600, 106, "[ FOCUS ]", size=10, fill=DIM, ls=3))
    for i, item in enumerate(FOCUS):
        y = 146 + i * 46
        s.append(text(600, y, f"[{i + 1:02d}]", size=12, fill=FAINT, ls=1))
        s.append(text(650, y, item, size=13, fill=INK, ls=1.2))
        s.append(f'<line x1="600" y1="{y + 14}" x2="1130" y2="{y + 14}" '
                 f'stroke="{RULE}" stroke-width="1" opacity="0.7"/>')
    s.append(text(600, 306, "[ STACK ]", size=10, fill=DIM, ls=3))
    s.append(text(700, 306, data["stack_line"], size=10.5, fill=SOFT, ls=1.4))
    s.append('</g>')
    s.append('</svg>')
    return "\n".join(s)


PROJECTS_W = 1200


def build_projects_svg(data):
    """Repo list card. Rows with a description get a second line; the rest stay
    compact, so the card never fills up with 'no description yet'."""
    repos = data["repos"]
    w = PROJECTS_W
    t, n = 100, len(repos)
    rules = []
    for i, r in enumerate(repos):
        step = 54 if r.get("desc") else 36
        if i < n - 1:
            rules.append(t + step - 10)
        t += step
    h = t + 44
    footer_y = h - 16

    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
         f'viewBox="0 0 {w} {h}" role="img" aria-labelledby="t d">',
         '<title id="t">ARISE - projects</title>',
         '<desc id="d">Public repositories with language and last push.</desc>',
         defs(seed=4410), chrome(w, h)]

    s.append(f'<g>{fade(0.1, 0.7)}')
    s.append(text(70, 50, "[PROJECTS]  ·  PUBLIC REPOSITORIES", size=12, fill=SOFT, ls=3.2))
    s.append(text(1130, 50, data["summary"], size=11, fill=FAINT, ls=2, anchor="end"))
    s.append('</g>')
    s.append(f'<line x1="70" y1="66" x2="1130" y2="66" stroke="{RULE}" stroke-width="1">'
             + fade(0.25) + '</line>')

    t = 100
    for i, r in enumerate(repos):
        s.append(f'<g>{fade(0.3 + i * 0.07, 0.6)}')
        s.append(text(70, t, f"[{i + 1:02d}]", size=11, fill=FAINT, ls=1))
        s.append(text(120, t, r["name"].upper(), size=13, fill=INK, weight="bold", ls=1.4))
        if r.get("fork"):
            s.append(text(144 + len(r["name"]) * 9.2, t, "FORK", size=8, fill=FAINT, ls=1.8))
        lead_x = 120 + len(r["name"]) * 9.2 + (34 if r.get("fork") else 0)
        s.append(f'<line x1="{lead_x:.0f}" y1="{t - 4}" x2="800" y2="{t - 4}" '
                 f'stroke="#ffffff" stroke-width="1" stroke-dasharray="1 5" opacity="0.38"/>')
        s.append(text(900, t, (r["lang"] or "—").upper(), size=10, fill=SOFT, ls=1.6, anchor="end"))
        s.append(text(1130, t, r["updated"], size=10, fill=FAINT, ls=1.4, anchor="end"))
        if r.get("desc"):
            s.append(text(120, t + 18, r["desc"], size=10.5, fill=DIM, ls=0.3))
        s.append('</g>')
        t += 54 if r.get("desc") else 36

    for ry in rules:
        s.append(f'<line x1="120" y1="{ry}" x2="1130" y2="{ry}" stroke="{RULE}" '
                 f'stroke-width="1" opacity="0.55"/>')

    s.append(f'<line x1="70" y1="{h - 38}" x2="1130" y2="{h - 38}" stroke="{RULE}" '
             f'stroke-width="1">' + fade(0.4 + n * 0.07) + '</line>')
    s.append(f'<g>{fade(0.5 + n * 0.07)}')
    s.append(text(70, footer_y, data["footer_left"], size=10, fill=FAINT, ls=1.6))
    s.append(text(1130, footer_y, data["footer_right"], size=10, fill=FAINT, ls=1.6, anchor="end"))
    s.append('</g>')
    s.append('</svg>')
    return "\n".join(s)


CONTACT_W, CONTACT_H = 1200, 240


def build_contact_svg(data):
    """Three contact tiles. The marks are typographic, not the official logos:
    a framed monogram in the same monospace as everything else."""
    w, h = CONTACT_W, CONTACT_H
    links = data["links"]
    col = (1130 - 70) / len(links)

    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
         f'viewBox="0 0 {w} {h}" role="img" aria-labelledby="t d">',
         '<title id="t">ARISE - contact</title>',
         '<desc id="d">GitHub, LinkedIn and Gmail contact tiles.</desc>',
         defs(seed=90210), chrome(w, h)]

    s.append(f'<g>{fade(0.1, 0.7)}')
    s.append(text(70, 50, "[CONTACT]  ·  WHERE TO FIND ME", size=12, fill=SOFT, ls=3.2))
    s.append(text(1130, 50, data["summary"], size=11, fill=FAINT, ls=2, anchor="end"))
    s.append('</g>')
    s.append(f'<line x1="70" y1="66" x2="1130" y2="66" stroke="{RULE}" stroke-width="1">'
             + fade(0.25) + '</line>')

    for i, link in enumerate(links):
        x = 70 + i * col
        s.append(f'<g>{fade(0.35 + i * 0.12, 0.7)}')
        s.append(f'<rect x="{x}" y="100" width="46" height="46" rx="10" fill="none" '
                 f'stroke="#ffffff" stroke-width="1.4" opacity="0.38"/>')
        s.append(f'<rect x="{x + 5}" y="105" width="36" height="36" rx="7" '
                 f'fill="url(#dots)" opacity="0.30"/>')
        s.append(text(x + 23, 129, link["mark"], size=15, fill=INK, ls=1.2,
                      anchor="middle", weight="bold"))
        s.append(text(x + 62, 118, link["label"], size=12, fill=SOFT, ls=2.6))
        s.append(text(x + 62, 138, link["handle"], size=11, fill=DIM, ls=0.6))
        if i:
            s.append(f'<line x1="{x - 24}" y1="96" x2="{x - 24}" y2="150" '
                     f'stroke="{RULE}" stroke-width="1" opacity="0.7"/>')
        s.append('</g>')

    s.append(f'<line x1="70" y1="190" x2="1130" y2="190" stroke="{RULE}" stroke-width="1">'
             + fade(0.8) + '</line>')
    s.append(f'<g>{fade(0.9)}')
    s.append(text(70, 212, data["footer_left"], size=10, fill=FAINT, ls=1.8))
    s.append(text(1130, 212, data["footer_right"], size=10, fill=FAINT, ls=1.8, anchor="end"))
    s.append('</g>')
    s.append('</svg>')
    return "\n".join(s)


WHOAMI_W, WHOAMI_H = 1200, 216


def build_whoami_svg(data):
    """The `$ whoami` block as a card: prompt line, two output lines, live caret."""
    w, h = WHOAMI_W, WHOAMI_H
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
         f'viewBox="0 0 {w} {h}" role="img" aria-labelledby="t d">',
         '<title id="t">ARISE - whoami</title>',
         '<desc id="d">Terminal block: whoami output with role, focus and location.</desc>',
         defs(seed=3311), chrome(w, h)]

    s.append(f'<g>{fade(0.1, 0.7)}')
    s.append(text(70, 50, "[SESSION]  ·  WHOAMI", size=12, fill=SOFT, ls=3.2))
    s.append(text(1130, 50, data["summary"], size=11, fill=FAINT, ls=2, anchor="end"))
    s.append('</g>')
    s.append(f'<line x1="70" y1="66" x2="1130" y2="66" stroke="{RULE}" stroke-width="1">'
             + fade(0.25) + '</line>')

    s.append(f'<g>{fade(0.4, 0.6)}')
    s.append(text(70, 110, "$", size=13, fill=FAINT, ls=0.8))
    s.append(text(88, 110, "whoami", size=13, fill=INK, ls=0.8))
    caret_x = 88 + 6 * (13 * 0.6 + 0.8) + 6
    s.append(f'<rect x="{caret_x:.0f}" y="99" width="9" height="15" fill="{INK}" opacity="1">'
             + anim("opacity", values="1;0;1", dur="1.1s", begin="0.9s",
                    repeat="indefinite", freeze=False) + '</rect>')
    s.append('</g>')

    s.append(f'<g>{fade(0.75, 0.6)}')
    s.append(text(88, 144, data["name"], size=13.5, fill=INK, weight="bold", ls=1.4))
    name_w = len(data["name"]) * (13.5 * 0.6 + 1.4)
    s.append(text(88 + name_w + 16, 144, data["focus"], size=13, fill=SOFT, ls=0.4))
    s.append('</g>')

    s.append(f'<g>{fade(0.95, 0.6)}')
    s.append(text(88, 172, data["location"], size=11.5, fill=DIM, ls=1.2))
    s.append('</g>')
    s.append('</svg>')
    return "\n".join(s)


ICON_SIZE = 64


def build_icon_svg(mark):
    """Standalone 64x64 badge, meant to be wrapped in an <a> in the README.
    An SVG used as an <img> cannot hold its own links, so each icon is its own
    file and the link lives in the README."""
    n = ICON_SIZE
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{n}" height="{n}" '
        f'viewBox="0 0 {n} {n}" role="img">'
        f'<rect x="0.75" y="0.75" width="{n - 1.5}" height="{n - 1.5}" rx="14" fill="#000000"/>'
        f'<rect x="0.75" y="0.75" width="{n - 1.5}" height="{n - 1.5}" rx="14" fill="none" '
        f'stroke="#4a4a4a" stroke-width="1.5"/>'
        + text(n / 2, 41, mark, size=22, fill=INK, ls=1, anchor="middle", weight="bold")
        + '</svg>')
