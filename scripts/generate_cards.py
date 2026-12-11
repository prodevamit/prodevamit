#!/usr/bin/env python3
"""Draws the stats, streak, language and trophy cards from real GitHub data.

Standard library only. Runs inside GitHub Actions with GITHUB_TOKEN.
If the API call fails the script exits non-zero, so the previously
published cards stay in place and no made-up numbers are ever shown.
"""
import json, os, re, sys, urllib.request
from datetime import date, datetime, timedelta, timezone
from html import escape

USER = os.environ.get("GH_USER", "prodevamit")
OUT = os.environ.get("OUT_DIR", "dist")
IST = timezone(timedelta(hours=5, minutes=30))
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"


def gql(query, **variables):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": "bearer " + os.environ["GITHUB_TOKEN"],
                 "User-Agent": "profile-cards"},
    )
    with urllib.request.urlopen(req, timeout=30) as res:
        body = json.load(res)
    if body.get("errors"):
        sys.exit("GitHub API error: " + json.dumps(body["errors"]))
    return body["data"]


def fetch():
    user = gql("""query($login:String!){ user(login:$login){
      followers{totalCount} pullRequests{totalCount} issues{totalCount}
      contributionsCollection{contributionYears}
    }}""", login=USER)["user"]

    repos, cursor = [], None
    while True:
        page = gql("""query($login:String!,$after:String){ user(login:$login){
          repositories(first:100, after:$after, ownerAffiliations:OWNER, isFork:false, privacy:PUBLIC){
            pageInfo{hasNextPage endCursor}
            nodes{ stargazerCount languages(first:20){edges{size node{name}}} }
          }}}""", login=USER, after=cursor)["user"]["repositories"]
        repos += page["nodes"]
        if not page["pageInfo"]["hasNextPage"]:
            break
        cursor = page["pageInfo"]["endCursor"]

    days, commits = {}, 0
    for year in user["contributionsCollection"]["contributionYears"]:
        c = gql("""query($login:String!,$from:DateTime!,$to:DateTime!){ user(login:$login){
          contributionsCollection(from:$from,to:$to){
            totalCommitContributions
            contributionCalendar{ weeks{ contributionDays{ date contributionCount } } }
          }}}""", login=USER, **{"from": f"{year}-01-01T00:00:00Z",
                                 "to": f"{year}-12-31T23:59:59Z"})["user"]["contributionsCollection"]
        commits += c["totalCommitContributions"]
        for week in c["contributionCalendar"]["weeks"]:
            for d in week["contributionDays"]:
                days[date.fromisoformat(d["date"])] = d["contributionCount"]

    langs = {}
    for repo in repos:
        for e in repo["languages"]["edges"]:
            name = e["node"]["name"]
            langs[name] = langs.get(name, 0) + e["size"]

    return {
        "commits": commits,
        "contributions": sum(days.values()),
        "repos": len(repos),
        "stars": sum(r["stargazerCount"] for r in repos),
        "prs": user["pullRequests"]["totalCount"],
        "issues": user["issues"]["totalCount"],
        "followers": user["followers"]["totalCount"],
        "days": days,
        "langs": langs,
    }


def streaks(days, today):
    """Return (current, longest) streak lengths in days."""
    longest = run = 0
    prev = None
    for d in sorted(d for d in days if d <= today):
        if days[d]:
            run = run + 1 if prev == d - timedelta(1) else 1
            prev = d
            longest = max(longest, run)
    # A streak stays alive until a whole day passes with no contribution.
    d = today if days.get(today) else today - timedelta(1)
    current = 0
    while days.get(d):
        current += 1
        d -= timedelta(1)
    return current, longest


def txt(x, y, s, size=13, fill="#ddd6fe", weight=400, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" '
            f'font-weight="{weight}" text-anchor="{anchor}">{escape(str(s))}</text>')


def card(title, body, label):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="400" height="200" viewBox="0 0 400 200" '
            f'role="img" aria-label="{escape(label)}" font-family="{FONT}">'
            f'<rect x="1" y="1" width="398" height="198" rx="14" fill="#0b0714" stroke="#2e1a52"/>'
            f'{txt(22, 32, title, 13, "#c4b5fd", 600)}'
            f'<rect x="22" y="42" width="28" height="2" fill="#8b5cf6"/>{body}</svg>')


def stats_card(d):
    rows = [("Total commits", d["commits"]), ("Total contributions", d["contributions"]),
            ("Public repositories", d["repos"]), ("Stars earned", d["stars"]),
            ("Pull requests", d["prs"]), ("Issues", d["issues"])]
    body = "".join(txt(22, 70 + i * 23, k) + txt(378, 70 + i * 23, f"{v:,}", 14, "#ffffff", 700, "end")
                   for i, (k, v) in enumerate(rows))
    return card("GITHUB STATS", body, ", ".join(f"{k}: {v}" for k, v in rows))


def streak_card(d, today):
    current, longest = streaks(d["days"], today)
    body = ('<circle cx="200" cy="106" r="40" fill="none" stroke="#a855f7" stroke-width="4"/>'
            + txt(200, 115, current, 26, "#ffffff", 700, "middle")
            + txt(200, 170, "Current streak (days)", 12, "#e9d5ff", 600, "middle"))
    for x, value, label in ((70, d["contributions"], "Contributions"), (330, longest, "Longest streak")):
        body += txt(x, 112, f"{value:,}", 24, "#c4b5fd", 700, "middle") + txt(x, 140, label, 12, anchor="middle")
    return card("CONTRIBUTION STREAK", body,
                f"Current streak {current} days, longest {longest} days")


def languages_card(d):
    top = sorted(d["langs"].items(), key=lambda kv: -kv[1])[:6]
    total = sum(d["langs"].values())
    if not total:
        return card("MOST USED LANGUAGES", txt(200, 115, "No public code yet", anchor="middle"),
                    "No public code yet")
    body = ('<clipPath id="bar"><rect x="22" y="60" width="356" height="10" rx="5"/></clipPath>'
            '<rect x="22" y="60" width="356" height="10" rx="5" fill="#1c1430"/>')
    x, labels = 22.0, []
    shades = ["#7c3aed", "#c084fc", "#e9d5ff", "#6366f1", "#f0abfc", "#a78bfa"]
    for i, (name, size) in enumerate(top):
        share = size / total
        w = 356 * share
        body += f'<rect x="{x:.2f}" y="60" width="{w:.2f}" height="10" fill="{shades[i]}" clip-path="url(#bar)"/>'
        x += w
        lx, ly = 22 + (i % 2) * 188, 105 + (i // 2) * 30
        body += f'<circle cx="{lx + 5}" cy="{ly - 4}" r="5" fill="{shades[i]}"/>'
        body += txt(lx + 18, ly, name, 12) + txt(lx + 168, ly, f"{share:.1%}", 12, "#ffffff", 600, "end")
        labels.append(f"{name} {share:.1%}")
    return card("MOST USED LANGUAGES", body, ", ".join(labels))


# Thresholds for Bronze, Silver, Gold, Violet. Edit to taste.
TROPHIES = [("Commits", "commits", (10, 100, 500, 2000)),
            ("Repositories", "repos", (5, 15, 30, 60)),
            ("Stars", "stars", (1, 10, 50, 200)),
            ("Pull requests", "prs", (1, 10, 50, 200)),
            ("Issues", "issues", (1, 10, 50, 200)),
            ("Followers", "followers", (1, 10, 50, 200))]
TIERS = [("Locked", "#6b6385"), ("Bronze", "#d9936a"), ("Silver", "#d7d3e6"),
         ("Gold", "#f5cf6b"), ("Violet", "#c084fc")]
CUP = ("M-8 -10H8V-3C8 3 4 6 0 6S-8 3-8-3ZM-8 -8H-12C-12 -2 -10 0 -7 0"
       "M8 -8H12C12 -2 10 0 7 0M0 6V10M-6 11H6")


def trophy_card(d):
    body, labels = "", []
    for i, (name, key, steps) in enumerate(TROPHIES):
        tier, color = TIERS[sum(d[key] >= s for s in steps)]
        cx, y = 75 + (i % 3) * 125, 72 + (i // 3) * 68
        body += (f'<path transform="translate({cx} {y})" d="{CUP}" fill="none" stroke="{color}" '
                 f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>')
        body += txt(cx, y + 27, name, 11, anchor="middle") + txt(cx, y + 40, tier, 10, color, 700, "middle")
        labels.append(f"{name}: {tier}")
    return card("GITHUB TROPHIES", body, ", ".join(labels))


def frame_snake(path):
    """Put a dark card behind the snake so it also reads on GitHub's light theme."""
    if not os.path.exists(path):
        return
    with open(path) as f:
        svg = f.read()
    m = re.search(r'viewBox="([-\d.]+) ([-\d.]+) ([\d.]+) ([\d.]+)"', svg)
    if not m:
        return
    x, y, w, h = m.groups()
    start = svg.index(">", svg.index("<svg")) + 1
    bg = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="#07040f"/>'
    with open(path, "w") as f:
        f.write(svg[:start] + bg + svg[start:])


def main():
    data = fetch()
    today = datetime.now(IST).date()
    os.makedirs(OUT, exist_ok=True)
    for name, svg in (("stats", stats_card(data)), ("streak", streak_card(data, today)),
                      ("languages", languages_card(data)), ("trophies", trophy_card(data))):
        with open(f"{OUT}/{name}.svg", "w") as f:
            f.write(svg)
    frame_snake(f"{OUT}/github-snake.svg")


if __name__ == "__main__":
    main()
