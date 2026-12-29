# enforcement-test-001
Enforcement test repo

Merge gate: `.github/workflows/team-gate.yml` runs `tools/merge_gate_check.py` on
real PR + comment data (read-only, from the base commit). Allowed verdict accounts
are hardcoded and disjoint in the checker. See `tools/test_merge_gate.py` for S0-S9.
