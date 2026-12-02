# Spec: Discord Decorator Bot v1

Status: ready-for-agent

## Problem Statement

On our friends' Discord server, names of members, channels, categories and roles are plain text. We want to make them more fun by adding icons, but renaming everything by hand is tedious, and any manual or bot rename risks losing the **Nom original**. Nobody wants to wonder what a channel was called before, or to have a member's own nickname overwritten.

## Solution

A Discord bot that applies a **Décoration** (random **Icônes** as a **Préfixe** or **Encadrement**) around the **Nom original** of any **Élément**, never removing or replacing existing text. It remembers the original name so a **Restauration** can bring it back safely, never touching a name a human changed since. **Décorer tout** decorates the whole server at once, and a **Redécoration** swaps the icon, at most once per hour per **Élément**.

## User Stories

1. As a server member, I want my nickname decorated with an icon, so that my name looks more fun without losing its text.
2. As a server member, I want my original nickname remembered, so that it can be restored exactly.
3. As a member with no server nickname, I want restoration to remove the nickname entirely, so that I return to my initial state.
4. As a member, I want the bot to leave my name alone if I renamed myself after decoration, so that my own choice is never overwritten.
5. As an admin, I want to decorate a text channel, so that it stands out in the sidebar.
6. As an admin, I want to decorate a voice channel, so that it is easy to spot.
7. As an admin, I want to decorate a category, so that sections of the server are visually distinct.
8. As an admin, I want to decorate a role, so that roles are recognizable at a glance.
9. As an admin, I want a "Décorer tout" command, so that every existing Élément is decorated in one action.
10. As an admin, I want Décorer tout to skip Éléments that are already decorated by the bot, so that nothing is double-decorated.
11. As an admin, I want Décorer tout to report how many Éléments were decorated, skipped or failed, so that I know the outcome.
12. As an admin, I want Décorer tout to continue when one Élément fails (missing permission, rate limit), so that one error doesn't block the rest.
13. As a user, I want the Icône chosen randomly, so that decorations are varied and surprising.
14. As a user, I want the Décoration to be a Préfixe by default, so that the original name stays readable.
15. As a user, I want an Encadrement (icon before and after) when the name's maximum length allows, so that decorations look richer when there is room.
16. As a user, I want the bot to fall back to a Préfixe when an Encadrement would exceed the maximum name length, so that the rename never fails because of length.
17. As a user, I want the bot to refuse or skip decoration when even a Préfixe would exceed the maximum length, so that names are never truncated.
18. As an admin, I want to restore an Élément to its Nom original, so that I can undo decoration.
19. As an admin, I want to restore all Éléments at once, so that I can remove the bot's effect on the server.
20. As an admin, I want Restauration to only remove what the bot added, so that human renames are never corrupted.
21. As an admin, I want Restauration to report Éléments skipped because a human renamed them, so that I understand why they stayed unchanged.
22. As a user, I want to Redécorer an Élément to get a new random Icône, so that I can reroll a decoration I dislike.
23. As a user, I want Redécoration limited to once per hour per Élément, so that the bot doesn't spam Discord's rename rate limits.
24. As a user, I want a clear message with the remaining wait time when a Redécoration is refused, so that I know when to retry.
25. As a user, I want a Redécoration to pick an Icône different from the current one, so that the change is visible.
26. As a user, I want Redécoration on an Élément whose name was renamed by a human to treat the new name as the new Nom original, so that my rename is preserved.
27. As a user, I want a human rename of a decorated Élément to be recognized as a new Nom original, so that later decoration builds on it.
28. As an admin, I want the original name, icon and exact decorated name persisted in SQLite, so that restoration works after a bot restart.
29. As an operator, I want the SQLite file kept on a Docker volume, so that redeploying doesn't lose restoration ability.
30. As an operator, I want clear errors when the bot lacks permission to rename an Élément, so that I can fix role hierarchy.
31. As an operator, I want the bot to be unable to rename the server owner without failing the whole run, so that Décorer tout still completes.
32. As a user, I want decoration and restoration commands restricted to people allowed to manage the server, so that strangers can't rename everything.
33. As a user, I want new Éléments created after Décorer tout to remain undecorated until requested, so that behaviour is predictable.
34. As a user, I want decorating an already-decorated Élément to be a no-op with a message pointing to Redécoration, so that I don't stack icons.
35. As a user, I want commands to respond in the server's language (French), so that they match our community.

## Implementation Decisions

- **Decoration service** (deep module): the single place holding all domain behaviour. Operations: decorate an Élément, restore an Élément, redecorate an Élément, decorate all, restore all. It depends only on two ports and is Discord-library agnostic.
- **Guild gateway port**: lists Éléments (members, text channels, voice channels, categories, roles), reads the current name (for members, the server nickname, possibly absent), renames, and exposes the maximum name length per Élément kind. A real adapter wraps the Discord library; a fake records renames for tests.
- **Persistence port** backed by SQLite per ADR 0001: per Élément it stores kind, identifier, Nom original (nullable for a member with no nickname), Icône(s) added, exact decorated name, and last decoration timestamp for the hourly Redécoration limit.
- **Restauration rule**: restore only if the current name equals the stored decorated name; otherwise the Élément is considered renamed by a human, left untouched, and its record is dropped (the human name becomes the new Nom original on next decoration). Restoring a member with no original nickname clears the nickname.
- **Décoration rule**: choose a random Icône; try Encadrement when the resulting name fits the max length, else Préfixe; if Préfixe doesn't fit, skip with a reported reason. Text is never removed or replaced.
- **Redécoration**: restores to the Nom original, then applies a new Icône different from the current one; refused if the last decoration of that Élément is under one hour old. If the name was renamed by a human, the current name becomes the Nom original.
- **Randomness and clock** are injected into the service so behaviour is deterministic in tests.
- **Bulk operations** return a per-Élément result report (decorated / skipped with reason / failed with reason), continue on individual failures, and respect Discord rate limits.
- **Thin Discord command layer**: slash commands (decorate element, décorer tout, restore, restore all, redecorate) that parse input, call the service and format the report in French. Permission gating uses Discord's manage-server style permission.
- **Deployment**: Docker image with the SQLite file on a mounted volume; bot token via environment variable.

## Testing Decisions

- A good test exercises external behaviour only: given a guild state and database state, call a service operation and assert on resulting names in the fake gateway, persisted records and returned report. No assertions on internal helpers or SQL.
- Single seam: the decoration service, with real in-memory SQLite and a fake guild gateway recording renames, plus fake clock and random source.
- Key scenarios: Préfixe vs Encadrement vs length fallback; restore after untouched decoration; restore skipped after human rename; member with no nickname; Redécoration limit boundary at one hour; Décorer tout with mixed successes and failures; idempotent decoration; persistence surviving a new service instance on the same database file.
- Discord command handlers and the real gateway adapter are not unit tested.
- Prior art: none, the repository has no code yet.

## Out of Scope

- Custom or user-chosen Icônes, per-user preferences, icon allowlists.
- Auto-decorating newly created Éléments.
- Web dashboard or any UI beyond slash commands.
- Multi-server specific configuration beyond keeping records per guild.
- Migrating or recovering from a lost SQLite file.
- Testing the Discord adapter against the live API.

## Further Notes

- Vocabulary follows `GLOSSARY.md` (Décoration, Élément, Catégorie, Nom original, Icône, Préfixe, Encadrement, Décorer tout, Restauration, Redécoration); avoid the listed synonyms.
- Consistent with ADR 0001 (persist original names); losing the database makes reliable restoration impossible.
- Language/library choice (e.g. discord.py vs discord.js) is left to the implementer.
