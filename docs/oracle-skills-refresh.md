# Mandatory weekly Oracle skills refresh

For coding agents. `AGENTS.md` makes this page part of every task.
`python3 scripts/oracle_skills_status.py` does the date check below without changing anything.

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
