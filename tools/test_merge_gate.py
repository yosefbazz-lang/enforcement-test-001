#!/usr/bin/env python3
"""Unit tests for the merge gate (S0-S9 from the PR#1 verdict + extra bypasses).

Runs on import (so `merge_gate_check.py --selftest` works) and as a script.
Each case is counted, so the summary is exact.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from merge_gate_check import (  # noqa: E402
    DELTA_ACCOUNTS, GAMMA_ACCOUNTS, check, verdict_line,
)

H = "a" * 40
DELTA = sorted(DELTA_ACCOUNTS)[0]
GAMMA = sorted(GAMMA_ACCOUNTS)[0]
T = "2026-12-29T20:00:00Z"

_results = []


def expect(name, cond):
    _results.append((name, bool(cond)))
    if not cond:
        raise AssertionError(name)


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
expect("S0-control", check(pr(), valid_board()) is None)

# S1 - draft blocks.
expect("S1-draft", check(pr(draft=True), valid_board()) == "draft")

# S2 - a verdict for a different head does not count.
expect("S2-other-head", check(pr(head_sha="b" * 40), valid_board()) == "missing-delta")

# S3 - "לא עבר" is not a pass.
b = valid_board()
b[0] = comment(101, DELTA, verdict_line("Delta", 1, H).replace("עבר", "לא עבר"))
expect("S3-not-passed", check(pr(), b) == "missing-delta")

# S4 - "הועבר" (transferred) is not a verdict (substring "עבר" must not pass).
b = valid_board()
b[0] = comment(101, DELTA, f"Delta {H} הועבר לבדיקה")
expect("S4-transferred", check(pr(), b) == "missing-delta")

# S5 - a question is not a verdict.
b = valid_board()
b[0] = comment(101, DELTA, f"Delta: האם {H} עבר?")
expect("S5-question", check(pr(), b) == "missing-delta")

# S6 - a stranger writing the EXACT line is not an allowed author (isolated author check).
b = valid_board()
b[0] = comment(101, "stranger", verdict_line("Delta", 1, H))
expect("S6-stranger-exact-line", check(pr(), b) == "missing-delta")

# S7 - Delta's text authored by the Gamma account is not a Gamma release.
b = valid_board()
b[1] = comment(102, GAMMA, f"Gamma? Delta {H} עבר")
expect("S7-delta-text-as-gamma", check(pr(), b) == "missing-gamma")

# S8 - one comment cannot release both roles.
b = [comment(101, DELTA, verdict_line("Delta", 1, H))]
expect("S8-one-comment", check(pr(), b) == "missing-gamma")

# S9 - the builder's own account cannot approve.
expect("S9-self-approve", check(pr(builder=DELTA), valid_board()) == "self")

# Extra: allowed accounts are hardcoded and disjoint.
expect("disjoint", DELTA_ACCOUNTS.isdisjoint(GAMMA_ACCOUNTS))
expect("cross", DELTA not in GAMMA_ACCOUNTS and GAMMA not in DELTA_ACCOUNTS)

# Extra: the SAME account cannot satisfy both roles (isolated cross-role tests).
b = valid_board()
b[1] = comment(102, DELTA, verdict_line("Gamma", 1, H))
expect("same-account-delta-as-gamma", check(pr(), b) == "missing-gamma")
b = valid_board()
b[0] = comment(101, GAMMA, verdict_line("Delta", 1, H))
expect("same-account-gamma-as-delta", check(pr(), b) == "missing-delta")

# Extra: a later revocation by the same author cancels the verdict.
b = valid_board() + [comment(103, DELTA, "בוטל הפסק, יש ממצא חדש")]
expect("revoke", check(pr(), b) == "missing-delta")

# Extra: a stranger's revocation does not cancel a valid verdict.
b = valid_board() + [comment(103, "stranger", "בוטל הפסק")]
expect("revoke-foreign-ignored", check(pr(), b) is None)

# Extra: an edited comment no longer counts as a verdict.
b = valid_board()
b[0] = comment(101, DELTA, verdict_line("Delta", 1, H), updated="2026-12-29T20:05:00Z")
expect("edited", check(pr(), b) == "missing-delta")

# Extra: CI is computed from check-runs, and a failing check blocks.
b = valid_board()
pr_runs = pr(check_runs=[
    {"name": "tests", "status": "completed", "conclusion": "success"},
    {"name": "lint", "status": "completed", "conclusion": "failure"},
])
expect("ci-fail", check(pr_runs, b) == "ci-not-green")
pr_ok = pr(check_runs=[
    {"name": "tests", "status": "completed", "conclusion": "success"},
    {"name": "gate", "status": "completed", "conclusion": "failure"},
])
expect("ci-gate-excluded", check(pr_ok, b) is None)

# Extra: the enforcement workflow is configured per condition 1 (base code only,
# real comment board, least privilege). Guards against regressions to `pull_request`.
_wf = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", ".github", "workflows", "team-gate.yml"
)
if os.path.exists(_wf):
    wf = open(_wf, encoding="utf-8").read()
    expect("wf-pull_request_target", "pull_request_target:" in wf)
    expect("wf-issue_comment", "issue_comment:" in wf)
    expect("wf-no-plain-pull_request", re.search(r"^  pull_request:\s*$", wf, re.M) is None)
    expect("wf-contents-read", re.search(r"^\s*contents:\s*read", wf, re.M) is not None)
    expect("wf-pull-requests-read", re.search(r"^\s*pull-requests:\s*read", wf, re.M) is not None)
    expect("wf-checks-read", re.search(r"^\s*checks:\s*read", wf, re.M) is not None)
    expect("wf-no-write-perms", re.search(r":\s*write", wf) is None)

failed = [n for n, ok in _results if not ok]
if failed:
    raise SystemExit("FAILED: " + ", ".join(failed))
print(f"selftest: {len(_results)}/{len(_results)} passed")
