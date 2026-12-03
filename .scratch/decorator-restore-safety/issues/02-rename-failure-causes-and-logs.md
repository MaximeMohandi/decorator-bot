# 02: Name the cause of a failed rename and log it

**What to build:** Replace the single "forbidden" message with distinct causes (server owner, bot role at or below the target, missing permission, other) determined in the Discord adapter, and log every failed rename server-side (Élément, kind, cause). The server owner is reported as impossible to decorate, not as an error to fix.

**Blocked by:** none

**Status:** ready-for-agent

- [ ] Each cause has its own French message
- [ ] Every failure produces one log line with the Élément, its kind and the cause
- [ ] Equal role position counts as "role below", as Discord refuses it
- [ ] The cause logic is testable without a live Discord connection

Parent spec: `.scratch/decorator-restore-safety/spec.md`.
