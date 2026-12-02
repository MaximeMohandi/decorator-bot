# 07: Discord adapter and slash commands

**What to build:** Implement the real Discord gateway adapter and French slash commands: decorate, restore, redecorate, décorer tout, restore all. Restrict them to members with the manage-server permission, show clear permission errors, read the bot token from an environment variable and ship a runnable Docker image with the SQLite volume.

**Blocked by:** 04, 05, 06

**Status:** ready-for-agent

- [ ] All commands call the decoration service and answer in French with the report
- [ ] Commands are refused for members without manage-server permission
- [ ] Rename failures from missing permission or role hierarchy are reported clearly
- [ ] Docker image runs the bot with the database on a volume
- [ ] Handlers stay thin; no new test seam

Parent spec: `.scratch/decorator-bot/spec.md`. Use the vocabulary of `GLOSSARY.md` and respect ADR 0001.
