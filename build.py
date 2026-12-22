#!/usr/bin/env python3
"""Refresh the "Lately" list in README.md with the newest public work.

Runs daily in .github/workflows/profile.yml. Standard library only.
Uses GITHUB_TOKEN, or the GitHub CLI's login when run by hand.
"""
import datetime as dt
import json
import os
import re
import subprocess
import urllib.request

LOGIN = "arcaenux"
README = os.path.join(os.path.dirname(os.path.abspath(__file__)), "README.md")
SIZE, PER_REPO = 5, 2


def api(path, token):
    request = urllib.request.Request("https://api.github.com/" + path, headers={
        "Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json", "User-Agent": "profile-build"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def parse(title):
    """Split 'feat(reader): add x' or 'Feat/stage 7b add x' into kind and text."""
    m = re.match(r"(feat|fix|perf|refactor|test|docs|chore|build|ci|style)(?:\([^)]*\))?(?:!?:\s*|/)(.+)", title, re.I)
    return (m[1].lower(), re.sub(r"^stage \w+ ", "", m[2], flags=re.I)) if m else (None, title)


def fetch(token):
    """Rows of (date, repo, text, url): releases, merged PRs, and commits in repos without PRs."""
    who, rows = f"author:{LOGIN}+is:public", []
    prs = api(f"search/issues?q={who}+user:{LOGIN}+type:pr+is:merged&sort=updated&per_page=40", token)["items"]
    commits = api(f"search/commits?q={who}+user:{LOGIN}&sort=author-date&per_page=60", token)["items"]
    for pr in prs:
        rows.append((pr["closed_at"], pr["repository_url"].split("/")[-1], pr["title"], pr["html_url"]))
    with_prs = {row[1] for row in rows}
    for c in commits:
        if c["repository"]["name"] not in with_prs | {LOGIN}:
            rows.append((c["commit"]["author"]["date"], c["repository"]["name"], c["commit"]["message"].split("\n")[0], c["html_url"]))
    rows = [(when, repo, text, url) for when, repo, title, url in rows
            for kind, text in [parse(title)] if kind in ("feat", "fix", "perf") and " " in text.strip()]
    for repo in api(f"users/{LOGIN}/repos?sort=pushed&per_page=10", token):
        if not repo["fork"]:
            rows += [(r["published_at"], repo["name"], f"Released {r['tag_name']}", r["html_url"])
                     for r in api(f"repos/{LOGIN}/{repo['name']}/releases?per_page=3", token) if not r["draft"]]
    return rows


def pick(rows):
    picked, seen = [], {}
    for row in sorted(rows, reverse=True):
        if seen.get(row[1], 0) < PER_REPO and len(picked) < SIZE:
            seen[row[1]] = seen.get(row[1], 0) + 1
            picked.append(row)
    return picked


def render(rows):
    def plain(s):  # titles are text, never Markdown, HTML or mentions
        return re.sub(r"([\\`*_\[\]|<>~#@])", lambda m: f"&#{ord(m[1])};", s)
    lines = []
    for when, repo, text, url in rows:
        day = dt.date.fromisoformat(when[:10])
        lines.append(f"- {day.day} {day:%b}, **{plain(repo)}**: [{plain(text[0].upper() + text[1:])}]({url})")
    return "\n".join(lines)


def insert(page, block):
    page, n = re.subn(r"(<!-- log:start -->\n).*?(<!-- log:end -->)", lambda m: f"{m[1]}{block}\n{m[2]}", page, flags=re.S)
    if n != 1:
        raise SystemExit("README.md needs exactly one pair of log markers")
    return page


def main():
    token = os.environ.get("GITHUB_TOKEN") or subprocess.check_output(["gh", "auth", "token"], text=True).strip()
    rows = pick(fetch(token))
    if not rows:
        raise SystemExit("GitHub returned nothing, so README.md is unchanged")
    with open(README, encoding="utf-8") as fh:
        page = insert(fh.read(), render(rows))
    with open(README, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(page)


if __name__ == "__main__":
    main()
