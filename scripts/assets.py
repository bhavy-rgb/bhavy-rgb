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
