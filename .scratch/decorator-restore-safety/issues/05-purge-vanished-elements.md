# 05: Purge records of Éléments deleted from the server

**What to build:** During a bulk run, a record whose Élément no longer exists in the server is deleted silently and not counted as a failure; the report gets one line "N éléments disparus purgés".

**Blocked by:** none

**Status:** ready-for-agent

- [ ] A record for a deleted Élément is removed by restore all
- [ ] It is not counted as failed or skipped
- [ ] The report mentions the number purged, only when greater than zero

Parent spec: `.scratch/decorator-restore-safety/spec.md`. ADR: `docs/adr/0002-never-drop-records-without-restore.md`.
