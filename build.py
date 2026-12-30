#!/usr/bin/env python3
"""Refresh the activity panel and the "Lately" cards in README.md.

Runs three times a day in .github/workflows/profile.yml. Standard library only.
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


def calendar(token):
    """Every day since the account opened, oldest first, as (ISO date, contributions)."""
    now = dt.datetime.now(dt.timezone.utc)
    def ask(query):
        request = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": query}).encode(), headers={
            "Authorization": f"Bearer {token}", "User-Agent": "profile-build"})
        with urllib.request.urlopen(request, timeout=30) as response:
            reply = json.load(response)
        if reply.get("errors"):
            raise SystemExit(f"GitHub refused the calendar: {reply['errors'][0]['message']}")
        return reply["data"]["user"]
    years = ask(f'{{user(login:"{LOGIN}"){{contributionsCollection{{contributionYears}}}}}}')["contributionsCollection"]["contributionYears"]
    parts = " ".join(f'y{y}:contributionsCollection(from:"{y}-01-01T00:00:00Z",to:"{y}-12-31T23:59:59Z")'
                     "{contributionCalendar{weeks{contributionDays{date contributionCount}}}}" for y in years)
    data = ask(f'{{user(login:"{LOGIN}"){{{parts}}}}}')
    days = {d["date"]: d["contributionCount"] for year in data.values()
            for week in year["contributionCalendar"]["weeks"] for d in week["contributionDays"]}
    return sorted((date, n) for date, n in days.items() if date <= now.date().isoformat())


def summarise(days):
    """Streaks and totals. A quiet today does not end a streak, because the day is not over."""
    longest = run = 0
    for i, (_, n) in enumerate(days):
        if n:
            run += 1
        elif i < len(days) - 1:
            run = 0
        longest = max(longest, run)
    best = max(days, key=lambda d: d[1])
    return {"streak": run, "longest": longest, "total": sum(n for _, n in days),
            "active": sum(n > 0 for _, n in days[-365:]), "best": best[1], "best_day": short(best[0])}


def short(date):
    day = dt.date.fromisoformat(date[:10])
    return f"{day.day} {day:%b}"


def spoken(s):
    return (f"Current streak {s['streak']} days. Longest streak {s['longest']} days. {s['total']:,} contributions in total. "
            f"Active on {s['active']} of the last 365 days. Best day {s['best']}, on {s['best_day']}.")


def panel(days, wide):
    """Streak and totals above the last 60 (or 30) days, each day a stack of small lights."""
    s, count = summarise(days), 60 if wide else 30
    width, height, left, rows = (1200, 430, 48, 9) if wide else (600, 560, 28, 9)
    text = lambda x, y, size, fill, value, extra="": (
        f'<text x="{x}" y="{y}" font-family="{MONO}" font-size="{size}" fill="{fill}" {extra}>{html.escape(str(value))}</text>')
    unit = "day" if s["streak"] == 1 else "days"
    big = 104 if wide else 92
    out = [text(left, 52, 18, "#9C9CA3", "current streak"),
           text(left - 4, 146 if wide else 138, big, "#E63956", s["streak"], 'font-weight="700"'),
           text(left + len(str(s["streak"])) * big * .6 + 10, 146 if wide else 138, 28, "#F4F0E8", unit)]
    facts = [("longest streak", f"{s['longest']} days"), ("all contributions", f"{s['total']:,}"),
             ("active days, past year", s["active"]), (f"best day, {s['best_day']}", s["best"])]
    for i, (label, value) in enumerate(facts):
        x, y = ((560 + i % 2 * 330, 52 + i // 2 * 74) if wide else (left + i % 2 * 280, 192 + i // 2 * 76))
        out += [text(x, y, 18 if wide else 17, "#9C9CA3", label), text(x, y + 33, 28, "#F4F0E8", value, 'font-weight="600"')]
    recent, floor = days[-count:], height - 52
    step = (width - 2 * left) / count
    size, top = step * .74, max(max(n for _, n in recent), 1)
    for i, (_, n) in enumerate(recent):
        x, lit = left + i * step, max(1, round((n / top) ** .6 * rows)) if n else 0
        for r in range(rows):
            if r < lit:
                fill = "#FF4562" if r == lit - 1 else "#E63956" if r >= lit / 2 else "#A02840"
            elif r == 0:
                fill = "#26262C"
            else:
                continue
            out.append(f'<rect x="{x:.1f}" y="{floor - (r + 1) * step + step - size:.1f}" width="{size:.1f}" height="{size:.1f}" fill="{fill}"/>')
    out += [text(left, height - 20, 16, "#9C9CA3", short(recent[0][0])),
            text(width / 2, height - 20, 16, "#9C9CA3", f"last {count} days", 'text-anchor="middle"'),
            text(width - left, height - 20, 16, "#9C9CA3", short(recent[-1][0]), 'text-anchor="end"')]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-label="{html.escape(spoken(s))}">'
            f'<rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="14" fill="#0A0A0C" stroke="#26262C" stroke-width="2"/>'
            + "".join(out) + "</svg>\n")


def show(days):
    return ('<p>\n<picture>\n<source media="(max-width: 600px)" srcset="./assets/activity-mobile.svg">\n'
            f'<img src="./assets/activity.svg" width="100%" alt="{html.escape(spoken(summarise(days)))}">\n</picture>\n</p>')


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
    return short(when), repo, text[0].upper() + text[1:]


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


def insert(page, block, name="log"):
    page, n = re.subn(rf"(<!-- {name}:start -->\n).*?(<!-- {name}:end -->)", lambda m: f"{m[1]}{block}\n{m[2]}", page, flags=re.S)
    if n != 1:
        raise SystemExit("README.md needs exactly one pair of " + name + " markers")
    return page


def main():
    token = os.environ.get("GITHUB_TOKEN") or subprocess.check_output(["gh", "auth", "token"], text=True).strip()
    rows, days = pick(fetch(token)), calendar(token)
    if not rows or not days:
        raise SystemExit("GitHub returned nothing, so README.md is unchanged")
    for name, wide in (("activity", True), ("activity-mobile", False)):
        with open(os.path.join(ROOT, "assets", name + ".svg"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(panel(days, wide))
    for i, row in enumerate(rows, 1):
        with open(os.path.join(ROOT, "assets", f"log-{i}.svg"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(card(row))
    with open(README, encoding="utf-8") as fh:
        page = insert(insert(fh.read(), render(rows)), show(days), "activity")
    with open(README, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(page)


if __name__ == "__main__":
    main()
