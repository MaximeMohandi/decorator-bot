# 04: One bulk run per server, with a per-rename timeout

**What to build:** A second bulk command on a guild that already has one running is refused with a message. Each rename has a maximum wait; past it the Élément fails with "délai dépassé" and the run continues. No confirmation prompt.

**Blocked by:** 02

**Status:** ready-for-agent

- [ ] Concurrent bulk commands on the same guild: the second is refused, a different guild is not affected
- [ ] The guard is released when a run ends, including on error
- [ ] A rename exceeding the timeout is reported as failed and the run continues

Parent spec: `.scratch/decorator-restore-safety/spec.md`.
