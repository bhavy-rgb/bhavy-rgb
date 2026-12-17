#!/usr/bin/env python3
"""
update_stats.py - refreshes the three profile cards from live GitHub data.

  header.svg    repositories / stars / contributions / followers
  activity.svg  12-month contribution grid, totals, streaks
  skills.svg    language breakdown across your own public repos

Runs daily from .github/workflows/profile-stats.yml. Standard library only.

Env:
  GITHUB_TOKEN      supplied by Actions
  GH_PROFILE_USER   username to read (default: bhavy-rgb)
  HEADER_SVG        default header.svg
  ACTIVITY_SVG      default activity.svg
  SKILLS_SVG        default skills.svg
"""

import datetime as dt
import json
import os
import re
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from assets import (build_activity_svg, build_skills_svg,   # noqa: E402
                    build_projects_svg)

USER = os.environ.get("GH_PROFILE_USER", "bhavy-rgb").strip()
TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""
HEADER = os.environ.get("HEADER_SVG", "header.svg")
ACTIVITY = os.environ.get("ACTIVITY_SVG", "activity.svg")
SKILLS = os.environ.get("SKILLS_SVG", "skills.svg")
PROJECTS = os.environ.get("PROJECTS_SVG", "projects.svg")

REST = "https://api.github.com"
GRAPHQL = "https://api.github.com/graphql"

HEADERS = {
    "Accept": "application/vnd.github+json",
    "User-Agent": f"{USER}-profile-cards",
    "X-GitHub-Api-Version": "2022-11-28",
}
if TOKEN:
    HEADERS["Authorization"] = f"Bearer {TOKEN}"

MONTHS = ("JAN", "FEB", "MAR", "APR", "MAY", "JUN",
          "JUL", "AUG", "SEP", "OCT", "NOV", "DEC")

CALENDAR_QUERY = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount weekday } }
      }
    }
  }
}"""


def get_json(url, payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, headers=HEADERS,
                                 method="POST" if data else "GET")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def fetch_profile():
    user = get_json(f"{REST}/users/{USER}")
    repos, stars = [], 0
    page = 1
    while page <= 10:
        batch = get_json(f"{REST}/users/{USER}/repos?per_page=100&page={page}&type=owner")
        if not batch:
            break
        repos.extend(batch)
        stars += sum(int(r.get("stargazers_count", 0)) for r in batch)
        if len(batch) < 100:
            break
        page += 1
    return user, repos, stars


def fetch_calendar():
    today = dt.datetime.now(dt.timezone.utc)
    start = today - dt.timedelta(days=364)
    res = get_json(GRAPHQL, {"query": CALENDAR_QUERY,
                             "variables": {"login": USER,
                                           "from": start.isoformat(),
                                           "to": today.isoformat()}})
    return res["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def streaks(days):
    """(current, longest) run of consecutive days with at least one contribution."""
    ordered = sorted(days, key=lambda d: d["date"])
    longest = run = 0
    for d in ordered:
        if int(d["contributionCount"]) > 0:
            run += 1
            longest = max(longest, run)
        else:
            run = 0
    current = 0
    for d in reversed(ordered):
        if int(d["contributionCount"]) > 0:
            current += 1
        else:
            break
    return current, longest


def fetch_languages(repos):
    """Aggregate language bytes across your own, non-fork repos."""
    totals = {}
    counted = 0
    for r in repos:
        if r.get("fork") or r.get("name") == USER:
            continue
        try:
            langs = get_json(f"{REST}/repos/{USER}/{r['name']}/languages")
        except Exception as exc:                              # noqa: BLE001
            print(f"warning: languages for {r['name']} failed ({exc})", file=sys.stderr)
            continue
        counted += 1
        for name, size in langs.items():
            totals[name] = totals.get(name, 0) + int(size)
    grand = sum(totals.values()) or 1
    ranked = sorted(totals.items(), key=lambda kv: -kv[1])
    return [(name, size / grand) for name, size in ranked], counted


def rel_time(stamp):
    """'2026-12-16T05:14:01Z' -> '1D AGO' / '3W AGO' / '2M AGO'."""
    if not stamp:
        return "—"
    try:
        when = dt.datetime.strptime(stamp, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
    except ValueError:
        return "—"
    days = max(0, (dt.datetime.now(dt.timezone.utc) - when).days)
    if days == 0:
        return "TODAY"
    if days < 14:
        return f"{days}D AGO"
    if days < 60:
        return f"{days // 7}W AGO"
    if days < 730:
        return f"{days // 30}M AGO"
    return f"{days // 365}Y AGO"


def _stamp(repo):
    try:
        return dt.datetime.strptime(repo.get("pushed_at") or "",
                                    "%Y-%m-%dT%H:%M:%SZ").timestamp()
    except ValueError:
        return 0.0


def repo_rows(repos):
    """Newest first, forks last, descriptions trimmed to one line."""
    rows = []
    own = [r for r in repos if r.get("name") != USER]
    for r in sorted(own, key=lambda r: (bool(r.get("fork")), -_stamp(r))):
        desc = " ".join((r.get("description") or "").split())
        if len(desc) > 96:
            desc = desc[:93].rstrip() + "..."
        rows.append({"name": r["name"], "desc": desc, "lang": r.get("language"),
                     "fork": bool(r.get("fork")), "updated": rel_time(r.get("pushed_at"))})
    return rows


# ------------------------------------------------------------------ patching
def set_stat(svg, stat_id, value):
    pattern = re.compile(r'(<text[^>]*id="%s"[^>]*>)(.*?)(</text>)' % re.escape(stat_id), re.S)
    new, n = pattern.subn(lambda m: m.group(1) + str(value) + m.group(3), svg)
    if n == 0:
        print(f"warning: no <text id=\"{stat_id}\"> found", file=sys.stderr)
    return new


def write_if_changed(path, content):
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            if fh.read() == content:
                print(f"{path}: unchanged")
                return False
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(content)
    print(f"{path}: updated")
    return True


def fmt(n):
    return f"{n:,}" if isinstance(n, int) and n >= 1000 else str(n)


def main():
    user, repos, stars = fetch_profile()
    followers = int(user.get("followers", 0))
    public_repos = int(user.get("public_repos", len(repos)))
    print(f"repos={public_repos} stars={stars} followers={followers}")

    calendar = None
    if TOKEN:
        try:
            calendar = fetch_calendar()
        except Exception as exc:                              # noqa: BLE001
            print(f"warning: contribution calendar failed ({exc})", file=sys.stderr)
    else:
        print("warning: no token, skipping contribution data", file=sys.stderr)

    # ---- header card
    if os.path.exists(HEADER):
        with open(HEADER, encoding="utf-8") as fh:
            header = fh.read()
        header = set_stat(header, "stat-repos", fmt(public_repos))
        header = set_stat(header, "stat-stars", fmt(stars))
        header = set_stat(header, "stat-followers", fmt(followers))
        if calendar:
            header = set_stat(header, "stat-contribs",
                              fmt(int(calendar["totalContributions"])))
        write_if_changed(HEADER, header)

    # ---- activity card
    if calendar:
        days = [d for w in calendar["weeks"] for d in (w.get("contributionDays") or [])]
        current, longest = streaks(days)
        first = days[0]["date"] if days else ""
        last = days[-1]["date"] if days else ""
        label = (f"{first[8:10]} {MONTHS[int(first[5:7]) - 1]} {first[:4]}  →  "
                 f"{last[8:10]} {MONTHS[int(last[5:7]) - 1]} {last[:4]}") if first else ""
        activity = build_activity_svg({
            "weeks": calendar["weeks"],
            "total": fmt(int(calendar["totalContributions"])),
            "active_days": fmt(sum(1 for d in days if int(d["contributionCount"]) > 0)),
            "current_streak": fmt(current),
            "longest_streak": fmt(longest),
            "range_label": label,
        })
        write_if_changed(ACTIVITY, activity)
    else:
        print(f"{ACTIVITY}: left untouched (no calendar data)")

    # ---- projects card
    if repos:
        rows = repo_rows(repos)
        star_word = "STAR" if stars == 1 else "STARS"
        projects = build_projects_svg({
            "repos": rows,
            "summary": f"{len(repos)} REPOS  ·  {fmt(stars)} {star_word}  ·  BY RECENT PUSH",
            "footer_left": "github.com/bhavy-rgb   ·   linkedin.com/in/bhavy-patel-064a61399",
            "footer_right": dt.datetime.now(dt.timezone.utc).strftime("SYNCED %d %b %Y").upper(),
        })
        write_if_changed(PROJECTS, projects)

    # ---- skills card
    try:
        langs, counted = fetch_languages(repos)
    except Exception as exc:                                  # noqa: BLE001
        print(f"warning: language scan failed ({exc})", file=sys.stderr)
        langs, counted = None, 0
    if langs:
        skills = build_skills_svg({
            "langs": langs,
            "repos": counted,
            "stack_line": "  ·  ".join(n.upper() for n, _ in langs[:5]) or "—",
        })
        write_if_changed(SKILLS, skills)
    else:
        print(f"{SKILLS}: left untouched (no language data)")


if __name__ == "__main__":
    main()
