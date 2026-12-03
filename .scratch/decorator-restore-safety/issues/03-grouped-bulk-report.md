# 03: Group the bulk report by cause

**What to build:** The Décorer tout / restore all report keeps its counters on top, then groups skipped and failed Éléments by cause with their mentions under each, within the 2000-character limit.

**Blocked by:** 02

**Status:** ready-for-agent

- [ ] Counters line unchanged
- [ ] Éléments sharing a cause are listed under one heading
- [ ] Output never exceeds 2000 characters and says how many were left out
- [ ] Covered by message tests

Parent spec: `.scratch/decorator-restore-safety/spec.md`.
