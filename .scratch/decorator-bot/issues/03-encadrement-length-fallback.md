# 03: Encadrement and length fallback

**What to build:** Use an Encadrement when the maximum name length allows it, fall back to a Préfixe otherwise, and skip with a reported reason when even a Préfixe does not fit. The maximum length depends on the Élément kind.

**Blocked by:** 01

**Status:** ready-for-agent

- [ ] Encadrement is used when the result fits the maximum length
- [ ] Falls back to Préfixe when Encadrement would be too long
- [ ] Skips with a reason when a Préfixe would be too long; names are never truncated
- [ ] Boundary lengths are tested

Parent spec: `.scratch/decorator-bot/spec.md`. Use the vocabulary of `GLOSSARY.md` and respect ADR 0001.
