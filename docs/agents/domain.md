# Domain Docs

How the engineering skills should consume this repo's domain documentation when exploring the codebase.

Layout: **single-context**. One glossary at the repo root. Decision records live in the Obsidian vault (ADR 0001), not `docs/adr/`.

## Before exploring, read these

- **`GLOSSARY.md`** at the repo root.
- **`.obsidian-vault/decisions/`**: the ADRs (`NNNN-short-title.md`). Read the ones that touch the area you're about to work in.
- **`.obsidian-vault/CLAUDE.md`**: project rules, current state and the Do Not list (already loaded through the root `CLAUDE.md`).

If any of these files don't exist, **proceed silently**. Don't flag their absence, and don't suggest creating them upfront. The `/domain-modeling` skill (reached through `/grill-with-docs` and `/improve-codebase-architecture`) creates them lazily when terms or decisions actually get resolved.

## File structure

```
/
├── GLOSSARY.md
├── .obsidian-vault/
│   ├── CLAUDE.md
│   └── decisions/
│       ├── _template-adr.md          ← use this for new ADRs
│       └── 0001-claude-context-in-vault.md
└── src/
```

New ADRs go in `.obsidian-vault/decisions/` with the next four-digit number and the front matter from `_template-adr.md` (title, date, status).

## Use the glossary's vocabulary

When your output names a domain concept (in an issue title, a refactor proposal, a hypothesis or a test name), use the term as defined in `GLOSSARY.md`. Don't drift to synonyms the glossary explicitly avoids.

If the concept you need isn't in the glossary yet, that's a signal. Either you're inventing language the project doesn't use (reconsider), or there's a real gap (note it for `/domain-modeling`).

## Flag ADR conflicts

If your output contradicts an existing ADR, say so explicitly rather than silently overriding it:

> _Contradicts ADR-0003 (multi-company tenancy), but worth reopening because…_
