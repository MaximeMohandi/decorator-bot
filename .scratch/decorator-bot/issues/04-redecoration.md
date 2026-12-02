# 04: Redécoration with a one-hour limit

**What to build:** Redécorer an Élément to get a new random Icône different from the current one. Refuse within one hour of the last decoration of that Élément and report the remaining wait. If a human renamed the Élément, the current name becomes the new Nom original.

**Blocked by:** 01

**Status:** ready-for-agent

- [ ] Redécoration swaps the Icône for a different one
- [ ] Refused under one hour with the remaining time; allowed at exactly one hour
- [ ] A human-renamed Élément keeps its human name as the new Nom original
- [ ] Uses the injected clock

Parent spec: `.scratch/decorator-bot/spec.md`. Use the vocabulary of `GLOSSARY.md` and respect ADR 0001.
