# 01: Keep the record when Restauration finds an external rename

**What to build:** `restore` (and so `/restaurer-tout`) no longer deletes the record when the current name differs from the Nom décoré. The Élément is skipped with the existing message and the record stays intact. Decorate and redécorate keep treating the current name as the new Nom original.

**Blocked by:** none

**Status:** ready-for-agent

- [ ] After a skipped restore, the record is still in the store with its original name
- [ ] After that skipped restore, decorating again uses the current name as the new Nom original
- [ ] A restore that succeeds still deletes the record
- [ ] Covered by tests at the service seam

Parent spec: `.scratch/decorator-restore-safety/spec.md`. ADR: `docs/adr/0002-never-drop-records-without-restore.md`.
