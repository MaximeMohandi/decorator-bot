# 01: Project skeleton + decorate/restore one member (Préfixe)

**What to build:** Set up the project (language and test runner chosen by the implementer, Docker with a volume for the SQLite file). Build the decoration service with a guild gateway port, a persistence port, a fake gateway and in-memory SQLite. A member can be decorated with a random Icône as a Préfixe, and Restauration brings back the Nom original, including the absence of a nickname. A name changed by a human is left untouched.

**Blocked by:** None (can start immediately)

**Status:** ready-for-agent

- [ ] Decorating a member adds a random Icône as Préfixe and never removes text
- [ ] Original name, icon and exact decorated name are persisted
- [ ] Restauration restores the Nom original when the current name equals the stored decorated name
- [ ] A member with no nickname gets no nickname after Restauration
- [ ] A name changed by a human is left untouched by Restauration
- [ ] Randomness and clock are injected; tests run at the service seam with the fake gateway

Parent spec: `.scratch/decorator-bot/spec.md`. Use the vocabulary of `GLOSSARY.md` and respect ADR 0001.
