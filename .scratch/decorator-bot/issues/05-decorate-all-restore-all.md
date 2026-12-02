# 05: Décorer tout and restore all, with a report

**What to build:** Bulk decoration and bulk Restauration across the server. Already decorated Éléments are skipped, one failure does not stop the run, and a per-Élément report lists decorated, skipped or failed with the reason.

**Blocked by:** 02, 03

**Status:** ready-for-agent

- [ ] Décorer tout decorates every undecorated Élément
- [ ] Restore all restores everything the bot decorated and reports human-renamed Éléments as skipped
- [ ] Failures (permission, rate limit) are reported and the run continues
- [ ] The report contains counts and per-Élément reasons

Parent spec: `.scratch/decorator-bot/spec.md`. Use the vocabulary of `GLOSSARY.md` and respect ADR 0001.
