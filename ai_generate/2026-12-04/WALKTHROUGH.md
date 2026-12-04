# 2026-12-04: stale graph sources in `check_graphify_apx.py`

Finding 10 of the 2026-12-03 review was fixed in `graphify_project.py`, but `scripts/check_graphify_apx.py --graph`
still passed a graph that had nodes for deleted `.apx` files. It now fails on any `.apx` node inside the repository
that is no longer an eligible source (the same change as 26.1 PR #130). Paths outside the repository, rooted paths
and non-`.apx` nodes are left alone. No database objects changed.

- Test: `tests/test_check_graphify_stale.py` (fails without the fix).
- Real data: this checkout's October `graphify-out/graph.json` still indexes the deleted `apps/DEMO` sample; the
  check now reports those 214 files, where it used to print OK.
- `.agents/rules/graphify.md` names the new check.

Patch: `graph-check-stale.patch`.
