#!/usr/bin/env python3
"""Generate assets/activity.svg, a self-hosted GitHub activity card.

Run by .github/workflows/activity.yml every day. Uses only the standard
library. Reads GITHUB_TOKEN and GITHUB_USER from the environment.

Manual run with fixed numbers (for previews):
    python scripts/generate_activity.py --demo
"""
import json
import os
import sys
import urllib.request
from datetime import datetime, timezone

USER = os.environ.get("GITHUB_USER", "binath4")
OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "activity.svg")

QUERY = """
query($login: String!, $from: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from) { totalCommitContributions }
    pullRequests { totalCount }
    repositoriesContributedTo(
      first: 1
      includeUserRepositories: false
      contributionTypes: [COMMIT, PULL_REQUEST, ISSUE, PULL_REQUEST_REVIEW]
    ) { totalCount }
  }
}
"""


def fetch(year):
    token = os.environ["GITHUB_TOKEN"]
    body = json.dumps({
        "query": QUERY,
        "variables": {"login": USER, "from": f"{year}-01-01T00:00:00Z"},
    }).encode()
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=body,
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if "errors" in data:
        raise RuntimeError(data["errors"])
    u = data["data"]["user"]
    return (
        u["contributionsCollection"]["totalCommitContributions"],
        u["pullRequests"]["totalCount"],
        u["repositoriesContributedTo"]["totalCount"],
    )


def render(year, commits, prs, repos):
    font = "Segoe UI, Ubuntu, Helvetica, Arial, sans-serif"
    rows = [(f"Total Commits ({year})", commits), ("Total PRs", prs), ("Contributed to", repos)]
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="300" height="160" viewBox="0 0 300 160" '
        f'role="img" aria-label="GitHub activity: {commits} commits in {year}, {prs} pull requests, '
        f'contributed to {repos} repositories">',
        '<rect width="300" height="160" rx="6" fill="#0d1117"/>',
        f'<text x="24" y="40" fill="#e6edf3" font-family="{font}" font-size="20" font-weight="600">Activity</text>',
    ]
    for i, (label, value) in enumerate(rows):
        y = 76 + i * 28
        parts.append(f'<text x="24" y="{y}" fill="#c9d1d9" font-family="{font}" font-size="14" font-weight="600">{label}</text>')
        parts.append(f'<text x="276" y="{y}" text-anchor="end" fill="#e6edf3" font-family="{font}" font-size="14" font-weight="600">{value}</text>')
    parts.append("</svg>\n")
    return "\n".join(parts)


def main():
    year = datetime.now(timezone.utc).year
    if "--demo" in sys.argv:
        commits, prs, repos = 48, 1, 1
    else:
        commits, prs, repos = fetch(year)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(render(year, commits, prs, repos))
    print(f"wrote {os.path.normpath(OUT)}: {commits} commits, {prs} PRs, {repos} repos")


if __name__ == "__main__":
    main()
