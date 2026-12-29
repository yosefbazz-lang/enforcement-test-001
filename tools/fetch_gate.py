#!/usr/bin/env python3
"""Fetch the real PR + comments for the merge gate, via the GitHub API.

Writes <out>/pr.json and <out>/comments.json. Read-only; uses GH_TOKEN.
Fields are taken from GitHub, not from the PR body, so the PR cannot set them.
"""
import json
import os
import sys
import urllib.request

API = "https://api.github.com"


def get(path):
    req = urllib.request.Request(
        API + path,
        headers={
            "Authorization": "Bearer " + os.environ["GH_TOKEN"],
            "Accept": "application/vnd.github+json",
            "User-Agent": "team-gate",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def get_all(path, key=None):
    """Read every page, so a long real comment board is not truncated at 100."""
    items = []
    page = 1
    sep = "&" if "?" in path else "?"
    while True:
        data = get(f"{path}{sep}per_page=100&page={page}")
        batch = data.get(key, []) if key else data
        items.extend(batch)
        if len(batch) < 100:
            return items
        page += 1


def main():
    repo, number, out = sys.argv[1], sys.argv[2], sys.argv[3]
    os.makedirs(out, exist_ok=True)
    pull = get(f"/repos/{repo}/pulls/{number}")
    head = pull["head"]["sha"]
    checks = get_all(f"/repos/{repo}/commits/{head}/check-runs", key="check_runs")
    pr = {
        "number": pull["number"],
        "draft": pull["draft"],
        "head_sha": head,
        "builder": pull["user"]["login"],
        "check_runs": checks,
    }
    comments = get_all(f"/repos/{repo}/issues/{number}/comments")
    board = [
        {
            "id": c["id"],
            "user": {"login": c["user"]["login"]},
            "body": c.get("body") or "",
            "created_at": c.get("created_at"),
            "updated_at": c.get("updated_at"),
        }
        for c in comments
    ]
    json.dump(pr, open(os.path.join(out, "pr.json"), "w", encoding="utf-8"), ensure_ascii=False)
    json.dump(board, open(os.path.join(out, "comments.json"), "w", encoding="utf-8"), ensure_ascii=False)
    print(f"fetched PR {number} head {head[:8]}, {len(board)} comments, {len(pr['check_runs'])} checks")


if __name__ == "__main__":
    main()
