# enforcement-test-001
Enforcement test repo

Merge gate: `.github/workflows/team-gate.yml` runs `tools/merge_gate_check.py` on
real PR + comment data (read-only, checker taken from the default branch, never the
PR head). It re-runs on PR changes, on leaving draft, and on comment create/edit/delete
so the gate reacts to the real Delta/Gamma verdict board. Allowed verdict accounts are
hardcoded and disjoint in the checker. The checker prints every blocking reason (first
line = primary), so a missing verdict on the exact head stays visible even when the PR
is also red. See `tools/test_merge_gate.py` for S0-S15, the bypass cases, the exact-SHA
negative tests and the workflow-config guards.
