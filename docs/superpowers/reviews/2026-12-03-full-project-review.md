# APEX 26.2 full project review

Reviewed 2026-12-03 at `main` commit `c51a649cebda32aeb95f283bc610d517af4f6cb4`. Prioritize the release checks, then the APEXlang import and publish recovery paths.

## Release and APEX findings

1. **High · Production accepts a step order that staging never ran.**
   - With fake SQLcl, staging ran `001 → 002`. After changing only the manifest order, production ran `002 → 001` and reported `matched staging`. Include the ordered execution plan in the staging fingerprint. [Fingerprint construction](../../../scripts/release_gate.py#L43) · [Staging comparison](../../../scripts/release_state.py#L170)
2. **High · Resume can mark a release staged while the invalid object persists.**
   - In a mocked DDL-only release, `--resume` skipped the finished SQL and the invalid-object check, then recorded zero new invalids. Persist the original invalid-object baseline and recheck affected schemas even when no SQL remains. [Apply selection](../../../scripts/release_run.py#L497) · [Partial record](../../../scripts/release_run.py#L645)
3. **High · Release state can carry completed steps across PDBs.**
   - Changing the mocked `CON_NAME` while keeping `DB_UNIQUE_NAME` caused staging preflight to skip both DDL files. Bind successful and partial records to the database, PDB, and schema. [Target comparison](../../../scripts/release_preflight.py#L243) · [Partial identity](../../../scripts/release_state.py#L348)
4. **High · File-mode APEXlang upgrade omits required import arguments.**
   - The generated driver passes eight arguments and the SQL script requires sixteen, including the pre-import identity. The failure path can retain the DEV lock. Reuse the full-publish identity arguments and test the generated driver directly. [Upgrade driver](../../../scripts/upgrade_apexlang.py#L147) · [SQL contract](../../../scripts/publish_app.sql#L1)
5. **Medium · Selected-page publish retains a lock after a read-only failure.**
   - An injected failure during the final page-lock read retained the application lock with zero writer dispatches. Mark the import attempt at writer dispatch. [Selected-page import](../../../scripts/partial_publish.py#L349)
6. **Medium · Full publish discards evidence if the baseline write fails.**
   - An injected baseline replacement failure discarded verification evidence after successful mock imports in Bash and PowerShell. Retain the evidence until the baseline is recorded and report local and target outcomes separately. [Bash](../../../scripts/publish_app.sh#L674) · [PowerShell](../../../scripts/publish_app.ps1#L631)

## Template and tooling findings

7. **Medium · Upgrade can delete a file as ownership passes downstream.**
   - A temporary Git fixture produced both `DELETE` and `KEEP-PLACEHOLDER` for the same path and exited successfully with the file gone. Resolve ownership transfers before planning deletions. [Upgrade planner](../../../scripts/upgrade_template.py#L572)
8. **Medium · An interrupted upgrade can falsely report rollback.**
   - A real Linux `SIGTERM` during an optional refresh left the new files and lock installed while the command reported that the project was unchanged. Report whether installation completed before interruption. [Upgrade handler](../../../scripts/upgrade_template.py#L905)
9. **Medium · Browser MCP setup can invalidate valid Codex TOML.**
   - A valid single-quoted browser table became a duplicate. Setup and status exited successfully while the TOML parser rejected the result. Parse the rendered config before writing. [Table detection](../../../scripts/browser_mcp.py#L57) · [Config write](../../../scripts/browser_mcp.py#L302)
10. **Medium · Graphify can certify deleted source as current.**
    - A fixture with a node for a removed source passed corpus refresh and offline verification. Check for unexpected source paths as well as missing ones. [Corpus validation](../../../scripts/graphify_project.py#L218)
11. **Low · Interrupted workflow-pack setup can leave an unmanaged skill.**
    - An interrupt injected after a real directory rename left selection at `none` and blocked retry. Record the intended move before renaming and reconcile both paths during rollback. [Workflow-pack installer](../../../scripts/workflow_skills.py#L314)

## Verification and improvement suggestions

- **Local.** The Linux suite ran 2,555 tests with 39 skips and zero failures or errors. The separate pinned Graphify run passed 190 tests. Pre-push checks passed with ShellCheck unavailable locally. All 178 stamped files matched the shared core.
- **Hosted.** The latest scheduled run passed all 10 jobs. The previous failed run had a cancelled macOS job. Make the dedicated Graphify integration job a required branch check. [Latest run](https://github.com/ash2osh/APEX_PROJECT_TEMPLATE_TEAM_26_2/actions/runs/47005949022) · [Previous run](https://github.com/ash2osh/APEX_PROJECT_TEMPLATE_TEAM_26_2/actions/runs/46728504940)
- **Cross-release.** Parity against 26.1 found 2 unreviewed differences, 30 changed classifications, 2 stale entries, and zero entries classified as missed ports. Refresh classifications before selecting fixes to port. [Parity guide](../template-parity.md)
- **Live limits.** No targets were configured. Oracle, APEX Builder, ORDS, and browser behavior remain unverified. After the release fixes, rehearse failure and resume, plan reordering, and PDB changes on an authorized disposable target. [Qualification checklist](../../local-qualification.md#lean-release-bundle-disposable-target-qualification-checklist)
