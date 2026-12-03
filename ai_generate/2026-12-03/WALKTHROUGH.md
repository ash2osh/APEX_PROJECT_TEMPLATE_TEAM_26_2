# Walkthrough 2026-12-03

- Fixed the eleven findings in the [full project review](../../docs/superpowers/reviews/2026-12-03-full-project-review.md). The [working-tree diff](review-fixes.patch) contains the script and regression-test changes.
- Release state now verifies the ordered staging plan and binds reused work to the database and PDB per schema. Resume preserves the original invalid-object baseline and checks touched schemas even when no write steps remain.
- APEXlang conversion passes the full identity to the import driver. Conversion and selected-page publish release the DEV lock on failures before writer dispatch. Full publish retains verified import evidence when the local baseline write fails.
- Template upgrades preserve newly project-owned placeholders and report when installation completed before an interruption. Browser MCP setup validates rendered TOML on Python 3.11 and later. Graphify rejects stale in-domain nodes, and workflow-pack rollback handles an interruption immediately after a new skill directory is installed.

## Verification

- `PYTHONPATH=tests python3 -m unittest tests.test_release tests.test_release_state tests.test_upgrade_apexlang tests.test_partial_publish tests.test_publish_lifecycle_gate tests.test_upgrade_template tests.test_browser_mcp tests.test_graphify_project tests.test_workflow_skills -v` passed all 334 tests, including both publish shells.
- `PYTHONPATH=tests python3 -m unittest tests.test_release tests.test_release_state -v` passed all 109 tests after extending the post-apply check to schemas referenced only by smoke scripts.
- `ruff check $(git diff --name-only -- '*.py')`, `bash -n scripts/publish_app.sh`, and `git diff --check` passed. Changed Python files parse with Python 3.10 grammar. Changed files use LF.
- Verification used local fixtures and fakes. Live Oracle, APEX, browser and full-suite behavior were outside this run.

## Review of the Codex changes (Claude)

- Restored the `env != "prod"` guard on the state database check: production always runs the whole bundle and its gate compares files, not databases (the 2026-11-26 rule).
- The resumed post-apply check now leaves out superseded steps, as a normal run does.
- Older state records without `CON_NAME` heal on the next run (matched on `DB_UNIQUE_NAME`, with a `NOTE`, then rewritten) instead of forcing `--full`; a partial record without it still refuses `--resume`. Developer decision, 2026-12-03. Tests: `test_database_conflicts_legacy_state_records_match_on_database_only`, and the updated `test_completed_steps_are_bound_to_the_pdb` and `test_state_from_another_database_is_refused_unless_full`.
- `docs/release-workflow.md` documents the PDB binding, the staging execution plan and the resume baseline.
- The core files (release_*, browser_mcp, workflow_skills and their tests) were moved into APEX_TEMPLATE_CORE and synced back with `sync_core.py sync`; 26.1 received the same sync.
- The new tests passed text I/O without `encoding=`, which tripped the portability ratchet (`test_no_file_exceeds_its_portability_baseline`, 117 lines in six test files). They now pass `encoding="utf-8"`; the baseline is unchanged.

## Verification after review

- Full suites before the encoding fix: TEAM `Ran 2572 tests`, 26.1 `Ran 2261 tests`; the only failure in each was the portability ratchet, fixed above.
- After the fix: the six touched modules `Ran 191 tests ... OK`, the ratchet test `OK`, `ruff check tests/` clean, and `python3 scripts/pre_push_check.py` passed in both templates (TEAM's only refusal was these untracked files; ShellCheck is not installed locally, CI runs it).
- `sync_core.py check .` reports 178 shared files matching core 3125907 in both templates.

## Live check on local Docker (local-apex261, FREE / FREEPDB1, Oracle Free with APEX 26.1)

Scratch clone of this branch, throwaway users `TPL_LIVE_DEV`/`TPL_LIVE_STG` (dropped afterwards), isolated SQLcl home.

- Staging run of a 2-DDL + verify bundle succeeded and recorded `conName: FREEPDB1` and the ordered `executionPlan`.
- With `conName` removed from `staging.json`, the next staging run printed the older-record `NOTE`, skipped both steps and wrote `conName` back.
- Prod check on the original order: `Staging proof: matched staging`. After reversing the two DDL steps, `release run --env prod` refused in preflight: `bundle differs from what staging received: execution plan changed`.
- DEV bundle where step 2 drops a column a view uses and step 3 fails: the partial record held `beforeInvalids: {TPL_LIVE_DEV: []}` and `CON_NAME`. After fixing step 3, `--resume` refused `New invalid objects appeared in TPL_LIVE_DEV: VIEW B_V`; resuming again with all three steps finished (nothing to apply) refused the same way.
- Not covered live: APEX publish/conversion paths (findings 4-6) and the tooling findings (7-11); those are covered by the fake-SQLcl and fixture tests only.

## Live check of findings 7-11 (Codex CLI gpt-6.2-sol medium, reviewed by Claude)

Scratch clone at 3c7c503, real CLI entry points, no mocks; logs kept locally under `scratch/live-2026-12-03-findings-7-11/` (not committed).

- **7 PASS:** a Git fixture moved two paths from template-owned to placeholder; `upgrade_template.py --dry-run` and the real run both printed `KEEP-PLACEHOLDER` for them and no `DELETE`, and both files kept their bytes.
- **8 PASS:** a real `kill -TERM` during the slow post-upgrade refresh exited 130 with `template upgrade was installed; optional post-upgrade refresh was interrupted`, with lock and files at the new commit. A SIGTERM before installation printed `the project was left as it was`, and the lock was unchanged.
- **9 PASS:** with `[mcp_servers.'chrome-devtools']` outside the managed block, setup refused (`already defines chrome-devtools outside the managed block`) instead of duplicating it; inside the block, setup and status succeeded and `tomllib` found one table; invalid TOML made setup and status exit 2 (`has invalid TOML`). The real `codex mcp list` (isolated CODEX_HOME) loaded the rendered config.
- **10 PASS:** real `graphify extract` on SQL fixtures; after deleting one source without re-extracting, `verify --refresh-corpus` and `verify` both exited 1 naming the deleted file.
- **11 PASS:** a real `skills setup superpowers` (pinned commits fetched); KeyboardInterrupt injected right after the first real rename of a new skill exited 130, left no pack directory or mutex and selection `none`, and a normal retry installed 15 skills per agent.
- **Findings 4-6 not run live:** this PC only has APEX 26.1.5 available (the 26.2 doctor refuses it with ORA-20018). A Windows prompt for the 26.2 instance is in `scratch/windows-live-findings-4-6-prompt.md`.
