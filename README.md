# enforcement-test-001
Enforcement test repo

Merge gate: `.github/workflows/team-gate.yml` runs `tools/merge_gate_check.py` on
real PR + comment data (read-only, checker taken from the default branch, never the
PR head). It re-runs on PR changes, on leaving draft, and on comment create/edit/delete
so the gate reacts to the real Delta/Gamma verdict board. Allowed verdict accounts are
hardcoded and disjoint in the checker. See `tools/test_merge_gate.py` for S0-S9, the
bypass cases, and the workflow-config guards.
