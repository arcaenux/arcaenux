#!/usr/bin/env python3
"""Refresh the "Lately" cards in README.md with the newest public work.

Runs daily in .github/workflows/profile.yml. Standard library only.
Uses GITHUB_TOKEN, or the GitHub CLI's login when run by hand.
"""
import datetime as dt
import html
import json
import os
import re
import subprocess
import textwrap
import urllib.request

LOGIN = "arcaenux"
ROOT = os.path.dirname(os.path.abspath(__file__))
README = os.path.join(ROOT, "README.md")
SIZE, PER_REPO = 4, 2  # an even number fills the two-column grid
MONO = "ui-monospace,SFMono-Regular,'JetBrains Mono',Menlo,Consolas,monospace"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Inter,Roboto,Helvetica,Arial,sans-serif"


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


def words(row):
    when, repo, text, _ = row
    day = dt.date.fromisoformat(when[:10])
    return f"{day.day} {day:%b}", repo, text[0].upper() + text[1:]


def card(row):
    """One 600 x 136 panel. Titles are escaped, so they can only ever be text."""
    day, repo, text = words(row)
    lines = textwrap.wrap(text, 46, max_lines=2, placeholder="...")
    title = "".join(f'<text x="48" y="{82 + i * 28}" font-family="{SANS}" font-size="21" fill="#F4F0E8">{html.escape(line)}</text>'
                    for i, line in enumerate(lines))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 136" role="img" aria-label="{html.escape(f"{day}, {repo}: {text}")}">'
            '<rect x="1" y="1" width="598" height="134" rx="14" fill="#0A0A0C" stroke="#26262C" stroke-width="2"/>'
            '<path d="M29 58V108" stroke="#3A3A42" stroke-width="2"/><rect x="23" y="36" width="12" height="12" fill="#E63956"/>'
            f'<text x="48" y="48" font-family="{MONO}" font-size="17" font-weight="600" fill="#E63956">{html.escape(repo)}</text>'
            f'<text x="570" y="48" font-family="{MONO}" font-size="16" fill="#9C9CA3" text-anchor="end">{day}</text>{title}</svg>\n')


def render(rows):
    lines = ['<p align="center">']
    for i, row in enumerate(rows, 1):
        day, repo, text = words(row)
        lines.append(f'<a href="{html.escape(row[3])}"><img src="./assets/log-{i}.svg" width="415" alt="{html.escape(f"{day}, {repo}: {text}")}"></a>')
    return "\n".join(lines + ["</p>"])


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
    for i, row in enumerate(rows, 1):
        with open(os.path.join(ROOT, "assets", f"log-{i}.svg"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(card(row))
    with open(README, encoding="utf-8") as fh:
        page = insert(fh.read(), render(rows))
    with open(README, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(page)


if __name__ == "__main__":
    main()
