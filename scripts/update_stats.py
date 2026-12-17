#!/usr/bin/env python3
"""
update_stats.py - refreshes the four counters inside header.svg.

Runs on a daily schedule from .github/workflows/profile-stats.yml.
Standard library only: no pip install needed.

Env vars:
  GITHUB_TOKEN      provided automatically by Actions (secrets.GITHUB_TOKEN)
  GH_PROFILE_USER   GitHub username to read (default: bhavy-rgb)
  SVG_PATH          path to the header file (default: header.svg)

What it reads:
  Repositories  - public repos owned by the user            (REST  /users/{u})
  Stars         - sum of stargazers_count over owned repos  (REST  /users/{u}/repos)
  Contributions - last 12 months, from the contribution     (GraphQL contributionsCollection)
                  calendar
  Followers     - follower count                            (REST  /users/{u})
"""

import json
import os
import re
import sys
import urllib.error
import urllib.request

USER = os.environ.get("GH_PROFILE_USER", "bhavy-rgb").strip()
TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""
SVG_PATH = os.environ.get("SVG_PATH", "header.svg")

REST = "https://api.github.com"
GRAPHQL = "https://api.github.com/graphql"

HEADERS = {
    "Accept": "application/vnd.github+json",
    "User-Agent": f"{USER}-profile-header",
    "X-GitHub-Api-Version": "2022-11-28",
}
if TOKEN:
    HEADERS["Authorization"] = f"Bearer {TOKEN}"


def get_json(url, payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, headers=HEADERS,
                                 method="POST" if data else "GET")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def fetch_stats():
    user = get_json(f"{REST}/users/{USER}")
    repos = int(user.get("public_repos", 0))
    followers = int(user.get("followers", 0))

    stars = 0
    page = 1
    while page <= 10:  # cap at 1000 repos
        batch = get_json(f"{REST}/users/{USER}/repos?per_page=100&page={page}&type=owner")
        if not batch:
            break
        stars += sum(int(r.get("stargazers_count", 0)) for r in batch)
        if len(batch) < 100:
            break
        page += 1

    contribs = 0
    if TOKEN:
        query = """
        query($login: String!) {
          user(login: $login) {
            contributionsCollection {
              contributionCalendar { totalContributions }
            }
          }
        }"""
        try:
            res = get_json(GRAPHQL, {"query": query, "variables": {"login": USER}})
            contribs = int(res["data"]["user"]["contributionsCollection"]
                           ["contributionCalendar"]["totalContributions"])
        except Exception as exc:                      # noqa: BLE001
            print(f"warning: contributions lookup failed ({exc}); keeping current value",
                  file=sys.stderr)
            contribs = None
    else:
        print("warning: no token, skipping contributions", file=sys.stderr)
        contribs = None

    return repos, stars, contribs, followers


def fmt(value):
    return f"{value:,}" if value >= 1000 else str(value)


def set_stat(svg, stat_id, value):
    pattern = re.compile(r'(<text[^>]*id="%s"[^>]*>)(.*?)(</text>)' % re.escape(stat_id), re.S)
    new_svg, count = pattern.subn(lambda m: m.group(1) + fmt(value) + m.group(3), svg)
    if count == 0:
        print(f"warning: no <text id=\"{stat_id}\"> found in {SVG_PATH}", file=sys.stderr)
    return new_svg


def main():
    if not os.path.exists(SVG_PATH):
        sys.exit(f"error: {SVG_PATH} not found")

    with open(SVG_PATH, encoding="utf-8") as fh:
        original = fh.read()

    repos, stars, contribs, followers = fetch_stats()
    print(f"repos={repos} stars={stars} contributions={contribs} followers={followers}")

    updated = original
    updated = set_stat(updated, "stat-repos", repos)
    updated = set_stat(updated, "stat-stars", stars)
    if contribs is not None:
        updated = set_stat(updated, "stat-contribs", contribs)
    updated = set_stat(updated, "stat-followers", followers)

    if updated == original:
        print("no change - nothing to commit")
        return

    with open(SVG_PATH, "w", encoding="utf-8") as fh:
        fh.write(updated)
    print(f"updated {SVG_PATH}")


if __name__ == "__main__":
    main()
