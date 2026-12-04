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

# 2026-12-04: selected-page publish on Windows (`partial_publish.py`)

Found by the Windows APEX 26.2 live run of review findings 4-6 (findings 4, 5 and 6 passed there).
No database objects changed.

- Git Bash rewrote the compiler check's `/nolog` argument into a Windows path before it reached SQLcl, so
  selected-page publish failed with `Bad Filename : set`. The SQLcl launch now passes `MSYS2_ARG_CONV_EXCL`
  with `/nolog` added, keeping any exclusions already set. Harmless outside Git Bash.
- An early failure printed "inspect retained recovery evidence: <path>" for a directory that was never
  created. The message now names the directory only when it exists, otherwise says no evidence was written.
- Tests: four new cases in `tests/test_partial_publish.py` (all fail without the fix). Not yet rerun on Windows.

Patch: `partial-publish-windows.patch`.
