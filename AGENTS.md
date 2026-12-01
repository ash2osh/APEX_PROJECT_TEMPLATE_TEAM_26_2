# Team APEX agent contract

This branch is the APEX 26.2 / APEXlang team template; APEX operations require
SQLcl 26.3.0.0 or newer. APEX 26.1 projects use the separate
`APEX_PROJECT_TEMPLATE_26_1` repository. The template
repository follows its normal branch and pull-request process: its `main`
is protected, so a change goes through a branch and a pull request, and
`python3 scripts/pre_push_check.py` runs before the push (see
[docs/ci-checks.md](docs/ci-checks.md)). That rule is for the template
repository only; how a downstream repository handles its own `main` is its
owner's choice. A project
created from it gives each developer a separate Git repository; the team
shares its development Oracle database and APEX workspace, not Git history.
Never exchange downstream commits or assume a colleague's repository changes
are present locally. A Git branch does not isolate shared database or Builder
state.

At the start of every agent task, follow the mandatory weekly Oracle skills
refresh below and report its status to the developer in the current chat.

## Conversation style

At the start of every conversation, before your first reply:

1. Read `AGENT_STYLE` (default `standard`; one of `standard`, `concise`, `teaching`,
   `asharif-style`) and `AGENT_STYLE_LEARNING` (default `on`) from the root `.env`.
2. Read `.agents/styles/<AGENT_STYLE>.md` and follow it for the whole conversation.
3. Read `.agents/styles/personal.md` if it exists and apply it over the style.
4. Open your first reply with one line: `Style: <name>`, plus ` + personal layer (N entries)`
   when `personal.md` has entries. If the value is invalid or a file is missing,
   fall back to `standard` and say so in that line.
5. **Session-start release picker:** When the user starts a session without naming a
   release folder, run `scripts/team.sh release list` (offline). If open `draft` release
   folders exist under `releases/`, ask which folder to work on as a numbered list:
   `1- <folder a>`, `2- <folder b>`, ..., `N- Create a new release folder`.

Precedence, highest first: this file, `.agents/rules/agent-safety.md` and the project rules; then
`personal.md`; then the style. A style or a personal entry never relaxes a gate (commits and
pushes, database writes, release applies, imports, claiming a check that did not run).

Learning, unless `AGENT_STYLE_LEARNING=off`: when the developer states a preference or corrects your
format, or makes the same choice three times, add one dated line to `personal.md` under the matching
heading and say `Recorded in personal.md: <entry>` in the same reply. Never record silently. Replace
an entry that the new one contradicts. Keep the file under about 40 lines. Never record credentials,
hosts, customer, employee or business data, project or schema names, or anything that loosens a
safety rule. Never commit or push `personal.md` on your own initiative. See
[.agents/styles/README.md](.agents/styles/README.md).

## Optional workflow packs

Read `.agent-skills.json` at task startup (missing means `none`; it records
`selection` and `primary`). Apply only an enabled repository workflow pack; with
`both`, the primary pack's process is the default. Direct user instructions and
project safety rules take precedence over any pack. Set up packs only when
requested (`scripts/team.sh skills setup <selection>`; `skills status` shows the
installation offline). Selection covers repository-managed copies, not global
skills or app plugins. The 13 template-authored domain/setup skills and the
mandatory Oracle refresh are independent of the packs. Keep a pack's project
guidance in `AGENTS.project.md`, not in template-owned `AGENTS.md`/`CLAUDE.md`. See
[workflow skill setup](docs/workflow-skills.md).

## Configuration and application source

- Copy `.env.example` to root `.env`, set `DEVELOPER_NAME` to the developer's
  uppercase name, use SQLcl saved connection names, and after local validation keep
  this credential-free file in each developer's own downstream repository. Never put
  credentials in `.env` or tracked files. The table, code and APEX profiles default
  to one DEV connection; keys accept position-aligned comma lists, `--schema <NAME>`
  narrows a command, and `doctor` and `backup-db` default to all schemas. The
  optional `ORDS_*` profile (all three or none) enables the read-only ORDS export. Setup:
  [docs/GETTING_STARTED.md](docs/GETTING_STARTED.md).
- Use numeric APEX application IDs in commands and descriptors. Store each
  app's APEXlang source and `deployments/{dev,staging,prod}.json` under
  `apps/<parsing-schema>/<app-id>/`. `apps/templates/deployments/` has
  descriptor examples. Each descriptor names the target workspace, numeric
  app ID, and parsing schema explicitly.
- Keep APEXlang and SQL files in LF line endings. Review generated source and
  database mirror changes before committing.
- The shared database is the runtime source of truth. Do not add custom team
  metadata tables, mutexes, checkout rosters, or database-backed release
  ledgers.

Supported commands may use a SQLcl login different from the target schema;
owner-only commands retain their owner-login checks. See
[docs/login-acts-as-schema.md](docs/login-acts-as-schema.md).

## Team workflow

- **Builder-first:** Coordinate with teammates before editing a shared app in
  Builder. Run `scripts/team.sh export <app-id>`, review the APEXlang diff, and
  commit it. Export records the observed Builder state; do not import as part
  of this route.
- **File-first:** Edit the exact APEXlang source; committing before publish is
  optional, since publish imports the files on disk. Before importing to shared DEV,
  tell the team which numeric app ID is being published and check for in-progress
  Builder edits (the drift guard cannot see unsaved ones). Run
  `scripts/team.sh publish <app-id> --env dev`. It refuses to overwrite newer Builder
  work or a teammate's import (export and reconcile, then retry), stamps
  `[DEVELOPER_NAME-YYYY-MM-DDrNNN]` onto the version in `application.apx` (commit it;
  `deploy` ships it unchanged), and advances the DEV baseline only after a re-export
  proves normalized equality (`--strict-bytes` asks for byte equality). Use `--force`
  only when the user explicitly directs an override after review. When publish
  refuses, follow [docs/publish-rules.md](docs/publish-rules.md).
- **Native DEV locks:** `APEX_WORKSPACE_USERNAME` is your Builder login. DEV
  publish holds a committed application lock through import and re-export; any
  preexisting lock, your own included, refuses publish, and `--force` never breaks a
  lock. `app-lock` / `app-unlock <id> --env dev` lock and release explicitly. SQLcl
  imports bypass native locks, so keep coordinating; after an ambiguous import,
  inspect and reconcile before unlocking or retrying. Details:
  [docs/publish-rules.md](docs/publish-rules.md).
- **Selected DEV pages:** `publish <id> --file pages/<file>.apx` (repeatable, DEV
  only, no `--force`, never falls back to a full import) publishes existing
  non-global pages and refuses unselected local edits and selected-page drift. It
  still needs team coordination; `--no-team-notice` asserts separate workspace
  accounts and an agreed guarded workflow, plus unchanged pre-edit Builder locks you
  own on every selected page and a live-matching checksum salt and URL cutoff, and
  proves no page lock or account exclusivity. Creation, full or global changes and
  promotion always need coordination; tell the team about an ambiguous partial write
  or a retained lock. Review all synchronized source. Follow
  [docs/partial-publish.md](docs/partial-publish.md).
- **Runtime verification:** Publish and promotion observe automations, workflows and
  tasks before and after import and re-enable exactly the automations that were
  ACTIVE (`--no-restore-automations` opts out of the re-enable only). Attention or an
  unavailable post-read keeps the old baseline, lock and recovery evidence: inspect
  `sourceVerified` and `lifecycleStatus` first. Never resume a workflow or repair a
  task automatically; `--force` does not bypass this gate. See
  [docs/publish-rules.md](docs/publish-rules.md#runtime-verification-after-import).
- **Release bundles (`releases/<slug>/`):** One folder per release with
  `release.json`, `01-ddl/`, `02-code/`, `03-ords/` and `04-verify/`.
  `scripts/team.sh release new|collect|check|run|status|adopt|order` creates, fills,
  previews, applies and orders them; the read-only `check` comes before any apply.
  `release` commands have **zero interactive `[y/N]` prompts**. `run` backs up,
  applies in phase order, verifies and records `state/<env>.json` (commit it); production needs a matching staging record
  (`--no-staging-proof` only on the developer's word). Two bundles installing one
  object are refused until linked with `supersedes`/`supersededBy`. Read
  [docs/release-workflow.md](docs/release-workflow.md) before running one.
- **Release target confirmation:** `release run <bundle> --env <dev|staging|prod>
  --confirm-target <db_unique_name>` requires explicit user authorization for that
  write and fails closed if live `DB_UNIQUE_NAME` does not match. For DEV, staging or
  disposable/test targets, an agent supplies `--confirm-target` only when the
  developer asked in this conversation to run that target write, reading
  `db_unique_name` from that same target in that run with a read-only query
  (`SELECT SYS_CONTEXT('USERENV','DB_UNIQUE_NAME') FROM DUAL` through
  `scripts/team.sh query`) — never guessing or copying from a log or earlier run. For
  production, an agent passes `--confirm-target` only with the exact name the
  developer typed for that run. Make a staging copy of production inert with
  `staging-neutralize` before any rehearsal write there; its `--apply` follows the
  same target-name rule.
- **Schema comparison:** `scripts/team.sh compare-schema --env staging --object
  CUSTOMERS` (or `--from dev --to prod --pattern 'HR_*'`) reports live catalog drift.
  Schemas are large; never compare a whole schema: name the
  objects the change touches (`--object`, repeated) or use a narrow pattern. For a
  readiness check, one read-only query over those objects (`all_objects`,
  `all_synonyms`, `dba_source`) is enough; check synonym and source before calling an
  object missing.
- **Daily change record:** For each day with code work, keep `ai_generate/YYYY-MM-DD/`
  with readable diffs against `database/<SCHEMA>/` and one `WALKTHROUGH.md`, and
  commit it with the work. See [docs/daily-change-record.md](docs/daily-change-record.md).
- **Promotion:** With a deployment descriptor in the application source, use
  `scripts/team.sh deploy <app-id> --env staging|prod` (or list app IDs in
  `release.json` `apps`). It writes to the target workspace and parsing schema, and
  each direct import needs the `[y/N]` confirmation typed at a terminal, or `-y` /
  `--confirm-target`. For DEV, staging or a test target, `-y` / `--yes`
  (`deploy`, `staging-neutralize`, `mcp setup`, `automations enable|disable|run-once`)
  and `--confirm-target` follow the target-confirmation rule above: authorized in this
  conversation, name read from that target. `--manual` prints a DBA runbook without
  connecting.
- **Checks and shared-target reads:** Use `scripts/team.sh release check` for
  bundle preflight. For ad-hoc shared-target reads, use
  `scripts/team.sh query` with a named configured profile and identity guards;
  do not improvise a raw SQLcl read. Do not lower or remove a reviewed assertion just to make a
  command pass. The explicitly approved disposable-fixture route in
  [local qualification](docs/local-qualification.md) remains scoped to its
  named local target and cleanup.
- **Other commands:** `doctor` (read-only identity check), `query` (bounded
  read-only), `targets` and `verify-local` (offline), `template-status` (no network
  unless `--upstream --ref <ref>`), `backup-db` (table, code and ORDS mirrors) and
  `backup-ords`, which only exports ORDS metadata: no REST enabling, import,
  configuration or metadata change, grant, commit, OAuth client or secret
  ([docs/ords-export.md](docs/ords-export.md)). `automations list|check` read app
  states. `enable|disable|run-once` need one static ID and confirmation
  (`--yes` supplies it, records `acknowledgedBy: --yes`, and on production also needs
  `--confirm-target`); an ambiguous `run-once` is `unknown` and is never replayed.
  These commands never repair workflow or task state, and creating or deleting a
  session may run the app's session code. See [README.md](README.md).

## Optional Tooling

Browser MCPs are optional and selected per checkout with scripts/team.sh mcp setup. The choice is Chrome, Firefox, both, or none; scripts/team.sh mcp status shows it. Setup writes ignored local client configuration and starts no browser or MCP process. Codex loads project settings only for trusted checkouts. When Chrome's direct MCP is selected, never start or call the Chrome daemon for the same session. Follow docs/browser-mcp.md and the selected browser skill.

[Playwright acceptance testing](docs/playwright-testing.md) is optional for repeatable multi-user checks in DEV. Use the [Playwright skill](.agents/skills/playwright-browser-testing/SKILL.md) and follow project-owned browser rules.


`graphify` (a knowledge-graph indexer writing the ignored `graphify-out/`) is
optional; every script works without it, and the rules in
[`.agents/rules/graphify.md`](.agents/rules/graphify.md) and
[`.agents/workflows/graphify.md`](.agents/workflows/graphify.md) are gated on
`graphify-out/graph.json` existing. Use only the project-isolated offline wrapper:
`python3 scripts/graphify_project.py setup` (pinned packages in ignored
`.venv-graphify/`, Python 3.12+), `verify` (read-only) and `extract` (rebuild). Never
patch a global installation or another project, and never update the graph with the
skill or MCP. The corpus is a domain allowlist of `apps/`,
`database/` and `app_context/`, and the graph shows this repository's files, not
shared Builder state. When the graph exists, each new conversation starts a
background incremental `extract` (guards in the graphify rules).

## Mandatory weekly Oracle skills refresh

- At the start of **every task**, including planning, reviews and non-database
  work, read SQLcl's user-local `~/.dbtools/skills/skills.json`. Resolve `~`
  against the current user's home on each platform. SQLcl owns this file;
  never copy it into a project, edit its dates, or create an extra timestamp file.
- Check the Oracle repository's `repositories[].lastSync` and the
  `installations[].installedAt` records for all Oracle skill roots in the actual
  skill directories loaded by this agent. Match expanded `targetPath` values,
  not only agent labels, and deduplicate identical records for a shared path.
  Conflicting duplicates are invalid. Discover expected roots from the synced
  Oracle catalog (currently `apex`, `db`, `fusion`, `graal` and `oci`); require
  each installation record and its installed `SKILL.md`. Do not use file mtimes
  or a fresh repository timestamp as proof of fresh installed skills.
- If the registry/catalog or required records/files are missing, unreadable or
  malformed, or any relevant UTC timestamp is invalid, in the future or seven
  days old or older, automatically refresh all Oracle roots. Start SQLcl without
  a database connection (`sql /nolog`), then issue `skills sync -force`.
  SQLcl MCP `skills_sync(force=true)` with all roots selected is equivalent.
  This instruction authorizes a due refresh; do not ask again.
- Check the current run completed successfully with no conflicts, then reread
  SQLcl's native registry and confirm the relevant repository/installation dates
  and installed files are current. Never manually advance or repair its records.
  Notify the developer in the **current chat**: "I automatically ran Oracle
  skills sync with -force and verified SQLcl's native installation dates."
  Include the verified date and available installation count.
- If already current, report "Oracle skills are current; recorded installation
  date: <date>." Use the oldest relevant installation date. Do not claim a new
  sync ran. The native registry does not persist a force flag or a complete-run
  conflict/success verdict; its dates establish freshness, not proof that an
  earlier run used `-force` or completed entirely without conflicts.
- A failed/conflicted run or unverifiable registry blocks Oracle/APEX
  implementation and live operations for this task; report it as failed or
  unavailable. Read-only investigation/planning may continue. SQLcl may advance
  some native dates during an unsuccessful run: those dates never override an
  observed failure in the current task. Do not synthesize a success receipt.
- Preserve project-authored `.agents/skills/` and `.claude/skills/`, compare Git
  status before/after refresh and report unexpected changes. This authorization
  covers Oracle-maintained installed skills only. Do not put credentials or
  full SQLcl logs in tracked files or status notifications.
- Use APEXlang skills matching the target release; do not mix 26.1 and 26.2.
  Notification does not authorize messages to teammates or external channels.

## Template update check

At the start of every new conversation, run `python3 scripts/check_template_update.py`
once in the background (read-only; it compares the lock's commit with its
`templateRef`). If it prints an update notice, include it once, in the first reply or
the next progress update, without delaying a reply for it; otherwise stay silent.
Never run the upgrade or commit on your own initiative; the developer decides.

## Project instructions

- After cloning into a new downstream project, follow the
  [post-clone cleanup](docs/GETTING_STARTED.md#post-clone-cleanup) instructions:
  establish `.template-lock.json`, then remove inherited template-maintenance
  tests, GitHub workflows/Dependabot and historical planning documents. This
  cleanup applies to downstream projects, not the original template repository,
  which retains its tests and CI. Preserve project-specific regression tests
  when cleaning an existing project. Keep `.env`, operational scripts, agent
  guidance, the manifest and upgrade lock.
- `AGENTS.md`, `CLAUDE.md`, `README.md`, and `.agents/rules/agent-safety.md`
  belong to the template; `scripts/team.sh upgrade-template` replaces them.
  Put project-specific agent instructions in `AGENTS.project.md`, project
  rules in `.agents/rules/project.md`, and the project overview in
  `PROJECT.md`. The upgrade never overwrites those files.
- Read `AGENTS.project.md` and `.agents/rules/project.md` after this file.
  When they conflict with this file, ask the user which applies.

## Rules for coding agents

- **Upstream template feedback:** For a confirmed inherited-template issue,
  check [known limitations](docs/known-limitations.md), record sanitized
  evidence and local status in project-owned [TODO.md](TODO.md), and follow
  [the feedback guide](docs/template-feedback.md). Resolve the repository from
  `.template-lock.json`, then `template-manifest.json`; never use the downstream
  `origin`. Search existing upstream issues/PRs first and link a match, or open
  a concise sanitized issue in the verified upstream by default. A focused PR
  requires current-task authorization for its upstream-only commit and push.
  If provenance, access or safe disclosure is unclear, keep the entry queued
  with the reason and continue safe local work. Never disclose credentials,
  project source/data or full logs; never auto-merge, deploy, or upgrade from a
  report.

- Before reporting a defect or changing behaviour in a review or test run,
  check [docs/known-limitations.md](docs/known-limitations.md). The behaviour
  listed there is deliberate: do not report or "fix" it again unless it no
  longer matches that page.
- Before writing PL/SQL for APEX automations, workflow activities, task
  actions, or background execution chains, read
  `.agents/skills/apex-background/SKILL.md`.
- Read the `.apx`, APEXlang, SQL, release bundle, and deployment descriptor files
  before editing them. Preserve the app's numeric ID and explicit workspace
  mapping. Do not invent a live workspace, schema, connection, or release
  result.
- Treat export, release, publish, and deployment commands according to
  their database effects. Do not run `release run`, import, or deployment unless
  the user requested that operation. Export only when requested because it
  refreshes tracked source from shared Builder state.
- Coordinate shared DEV app imports with the human team, except the explicitly
  qualified routine page-only policy above. Never claim that
  team communication or a live database check happened unless it did.
- **Existing database objects:** before editing one (its source here, or on a
  database: alter, replace, compile, drop, grant, change data), stop, name all in
  one message, e.g. `XX_SAMPLE_PKG@dev, XX_TABLE@dev will be edited. Please
  notify the team.`, and wait for confirmation. Ask again for any other. List new
  ones too (`XX_NEW@dev will be created`), without waiting.
- Do not commit or push silently. Follow explicit instructions for commits;
  do not push unless asked.
- If SQLcl, the database, or a requested environment is unavailable, report
  the check as unknown or unavailable rather than passed.
- Before writing version-dependent SQL or PL/SQL, obtain database version and
  compatibility information for the intended target through the configured,
  identity-guarded read-only flow. `scripts/team.sh doctor` (or `team.ps1 doctor`)
  reports the full database version and `COMPATIBLE` for each checked DEV target;
  existing schema-comparison observations also record a database
  version, but do not establish its compatibility setting. Do not infer staging
  or production capabilities from DEV. For code intended for several targets,
  use features supported by all of them, within their compatibility settings.
  Use modern SQL and PL/SQL when supported and appropriate; preserve behavior,
  established interfaces and data conventions. Do not rewrite working code only
  to modernize it or assume different constructs have identical semantics.
  Check Oracle documentation or the `db` skill for feature-specific requirements;
  a version observation alone does not prove every feature is enabled or usable.
  If the target is unavailable or its compatibility is unknown, report that and
  ask once for the required compatibility level before choosing version-dependent
  features; continue unrelated work. Never guess or maintain a database-version
  setting in `.env`, and never change database compatibility to fit the code.

See [README.md](README.md) for setup and command examples, and
[docs/release-workflow.md](docs/release-workflow.md) for the Release Bundle contract.
