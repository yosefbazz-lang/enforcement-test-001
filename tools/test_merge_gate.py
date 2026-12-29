#!/usr/bin/env python3
"""Unit tests for the merge gate (S0-S9 from the PR#1 verdict + extra bypasses).

Runs on import (so `merge_gate_check.py --selftest` works) and as a script.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from merge_gate_check import (  # noqa: E402
    DELTA_ACCOUNTS, GAMMA_ACCOUNTS, check, verdict_line,
)

H = "a" * 40
DELTA = sorted(DELTA_ACCOUNTS)[0]
GAMMA = sorted(GAMMA_ACCOUNTS)[0]
T = "2026-12-29T20:00:00Z"


def pr(**kw):
    base = {
        "number": 1,
        "draft": False,
        "ci_green": True,
        "head_sha": H,
        "builder": "someone-else",
    }
    base.update(kw)
    return base


def comment(cid, login, body, created=T, updated=None):
    return {
        "id": cid,
        "user": {"login": login},
        "body": body,
        "created_at": created,
        "updated_at": updated or created,
    }


def valid_board():
    return [
        comment(101, DELTA, verdict_line("Delta", 1, H)),
        comment(102, GAMMA, verdict_line("Gamma", 1, H)),
    ]


# S0 - control: two valid verdicts on the exact head pass.
assert check(pr(), valid_board()) is None, "S0"

# S1 - draft blocks.
assert check(pr(draft=True), valid_board()) == "draft", "S1"

# S2 - a verdict for a different head does not count.
assert check(pr(head_sha="b" * 40), valid_board()) == "missing-delta", "S2"

# S3 - "לא עבר" is not a pass.
b = valid_board()
b[0] = comment(101, DELTA, verdict_line("Delta", 1, H).replace("עבר", "לא עבר"))
assert check(pr(), b) == "missing-delta", "S3"

# S4 - "הועבר" (transferred) is not a verdict (substring "עבר" must not pass).
b = valid_board()
b[0] = comment(101, DELTA, f"Delta {H} הועבר לבדיקה")
assert check(pr(), b) == "missing-delta", "S4"

# S5 - a question is not a verdict.
b = valid_board()
b[0] = comment(101, DELTA, f"Delta: האם {H} עבר?")
assert check(pr(), b) == "missing-delta", "S5"

# S6 - a stranger writing the exact line is not an allowed author.
b = valid_board()
b[0] = comment(101, "stranger", verdict_line("Delta", 1, H))
assert check(pr(), b) == "missing-delta", "S6"

# S7 - Delta's text authored by the Gamma account is not a Gamma release.
b = valid_board()
b[1] = comment(102, GAMMA, f"Gamma? Delta {H} עבר")
assert check(pr(), b) == "missing-gamma", "S7"

# S8 - one comment cannot release both roles.
b = [comment(101, DELTA, verdict_line("Delta", 1, H))]
assert check(pr(), b) == "missing-gamma", "S8"

# S9 - the builder's own account cannot approve.
assert check(pr(builder=DELTA), valid_board()) == "self", "S9"

# Extra: allowed accounts are hardcoded and disjoint.
assert DELTA_ACCOUNTS.isdisjoint(GAMMA_ACCOUNTS), "disjoint"
assert DELTA not in GAMMA_ACCOUNTS and GAMMA not in DELTA_ACCOUNTS, "cross"

# Extra: a later revocation by the same author cancels the verdict.
b = valid_board() + [comment(103, DELTA, "בוטל הפסק, יש ממצא חדש")]
assert check(pr(), b) == "missing-delta", "revoke"

# Extra: an edited comment no longer counts as a verdict.
b = valid_board()
b[0] = comment(101, DELTA, verdict_line("Delta", 1, H), updated="2026-12-29T20:05:00Z")
assert check(pr(), b) == "missing-delta", "edited"

# Extra: CI is computed from check-runs, and a failing check blocks.
b = valid_board()
pr_runs = pr(check_runs=[
    {"name": "tests", "status": "completed", "conclusion": "success"},
    {"name": "lint", "status": "completed", "conclusion": "failure"},
])
assert check(pr_runs, b) == "ci-not-green", "ci-fail"
pr_ok = pr(check_runs=[
    {"name": "tests", "status": "completed", "conclusion": "success"},
    {"name": "gate", "status": "completed", "conclusion": "failure"},
])
assert check(pr_ok, b) is None, "ci-gate-excluded"

print("selftest: S0-S9 + disjoint + revoke + edited + ci = 15/15")
