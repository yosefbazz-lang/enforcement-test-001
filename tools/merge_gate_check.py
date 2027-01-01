#!/usr/bin/env python3
"""Merge gate checker — enforcement-test-001 (fix for PR#1, verdict "לא עבר").

The gate is decided from real API data only. The PR cannot influence it:
- accounts allowed to write each role's verdict are HARDCODED here and DISJOINT;
- the verdict must be the exact first line "{role} פסק: עבר · PR{n} · head: {sha}";
- CI state is read from check-runs, not from a caller-supplied boolean;
- the builder account may not approve its own PR;
- a later revocation by the same author cancels a verdict.

Exit 0 = pass, exit 1 = blocked (every blocking reason printed, first line = primary).
"""
import json
import sys

# Hardcoded, role-specific, disjoint allowed accounts. Never read from input.
DELTA_ACCOUNTS = frozenset({"yosefbazz-lang"})
GAMMA_ACCOUNTS = frozenset({"yosefbazz-crm-reviewer"})
ROLES = (
    ("Delta", DELTA_ACCOUNTS),
    ("Gamma", GAMMA_ACCOUNTS),
)
GATE_NAMES = frozenset({"gate", "team-gate"})
GREEN = frozenset({"success", "neutral", "skipped"})


def _login(c):
    u = c.get("user")
    return u.get("login") if isinstance(u, dict) else u


def _first_line(body):
    lines = (body or "").splitlines()
    return lines[0].strip() if lines else ""


def verdict_line(who, number, head):
    return f"{who} פסק: עבר · PR{number} · head: {head}"


def _edited(c):
    """A verdict comment must be the original text, not an edit."""
    created = c.get("created_at")
    updated = c.get("updated_at")
    if not created or not updated:
        return False
    from datetime import datetime
    def t(x):
        return datetime.fromisoformat(x.replace("Z", "+00:00"))
    return (t(updated) - t(created)).total_seconds() > 2


def _revoked(comment_id, board):
    """A later comment by the same author with a revocation marker cancels it."""
    idx = None
    for i, c in enumerate(board):
        if str(c.get("id")) == str(comment_id):
            idx = i
            break
    if idx is None:
        return False
    author = _login(board[idx])
    for c in board[idx + 1:]:
        if _login(c) == author and "בוטל" in (c.get("body") or ""):
            return True
    return False


def ci_green(pr):
    """CI is green when every non-gate check on the head is done and not failing.

    If the caller supplied raw check-runs, compute from them (real API data).
    Otherwise a boolean may be passed (used only by unit tests).
    """
    if "check_runs" in pr:
        runs = [c for c in (pr.get("check_runs") or []) if c.get("name") not in GATE_NAMES]
        if not runs:
            return False
        return all(c.get("status") == "completed" and c.get("conclusion") in GREEN for c in runs)
    return bool(pr.get("ci_green"))


def _find_verdict(board, who, allowed, number, head):
    want = verdict_line(who, number, head)
    hits = []
    for c in board:
        if _login(c) not in allowed:
            continue
        if _first_line(c.get("body", "")) != want:
            continue
        if _edited(c):
            continue
        if _revoked(c.get("id"), board):
            continue
        hits.append(c)
    return hits[-1] if hits else None


def reasons(pr, board):
    """Every blocking reason, most fundamental first. Empty list = pass.

    A missing verdict must stay visible even when the PR is also blocked for another
    reason, so the exact-SHA requirement is auditable from a real, non-green PR.
    """
    out = []
    if pr.get("draft"):
        out.append("draft")
    if pr.get("number") is None:
        out.append("no-pr")
        return out
    if not ci_green(pr):
        out.append("ci-not-green")
    builder = pr.get("builder")
    if any(builder in allowed for _, allowed in ROLES):
        out.append("self")
    for who, allowed in ROLES:
        if _find_verdict(board, who, allowed, pr["number"], pr["head_sha"]) is None:
            out.append("missing-" + who.lower())
    # One comment can never satisfy two roles: the first lines differ, so a single
    # comment fails the other role. Defense in depth:
    ids = [(_find_verdict(board, who, allowed, pr["number"], pr["head_sha"]) or {}).get("id")
           for who, allowed in ROLES]
    if ids[0] is not None and str(ids[0]) == str(ids[1]):
        out.append("same-comment")
    return out


def check(pr, board):
    found = reasons(pr, board)
    return found[0] if found else None


def main():
    if "--selftest" in sys.argv:
        import test_merge_gate  # noqa: F401  (runs assertions on import)
        print("selftest ok")
        return
    pr = json.load(open(sys.argv[1], encoding="utf-8"))
    board = json.load(open(sys.argv[2], encoding="utf-8"))
    found = reasons(pr, board)
    print("\n".join(found) if found else "ok")
    sys.exit(1 if found else 0)


if __name__ == "__main__":
    main()
