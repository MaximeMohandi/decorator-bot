# 06: Make a missing or wrong database diagnosable

**What to build:** At startup, log the database path and the number of records. The "Non décoré par le bot." message also says the bot may be using a different database.

**Blocked by:** none

**Status:** ready-for-agent

- [ ] Startup logs the resolved database path and the record count
- [ ] The not-decorated message mentions a possibly different database
- [ ] No restoration by detecting icons in names (ADR 0001)

Parent spec: `.scratch/decorator-restore-safety/spec.md`.
