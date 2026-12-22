---
title: Keep the AI context file and decision records in the Obsidian vault
date: 2026-12-14
status: accepted
---

# ADR: Keep the AI context file and decision records in the Obsidian vault

## Context

Project knowledge (rules for the AI assistant, current state, decisions, specs, bugs and retros) is easier to keep
current and to link together when it lives in one place. Claude Code only loads instructions automatically from the
root `CLAUDE.md`.

## Decision

- The AI context file is `.obsidian-vault/CLAUDE.md`. The root `CLAUDE.md` imports it with `@.obsidian-vault/CLAUDE.md`.
- Architecture decision records live in `.obsidian-vault/decisions/` as `NNNN-short-title.md`, using `_template-adr.md`.
- Specs, bugs, daily notes and retros live in their vault folders.

## Consequences

- Edit only `.obsidian-vault/CLAUDE.md`. Removing the import from the root file means sessions start without the project rules.
- **Current State** only helps if it is kept current: update it at the start or end of each session.
- Commit `.obsidian-vault/` to Git. Machine-specific workspace files (`.obsidian/workspace*.json`) are ignored.
