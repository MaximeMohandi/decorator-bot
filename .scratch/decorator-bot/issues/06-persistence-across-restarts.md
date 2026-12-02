# 06: Persistence across restarts

**What to build:** Records live in a SQLite file so a new service instance on the same file can still restore, per ADR 0001.

**Blocked by:** 01

**Status:** ready-for-agent

- [ ] File-backed SQLite store with schema creation on first start
- [ ] A test creates a new service on the same database file and restores successfully
- [ ] Database path is configurable, for the Docker volume

Parent spec: `.scratch/decorator-bot/spec.md`. Use the vocabulary of `GLOSSARY.md` and respect ADR 0001.
