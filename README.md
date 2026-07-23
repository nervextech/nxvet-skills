# NxVET Skills

Ready-made, agent-neutral **recipes** for building integrations on top of the
[NxVET API](https://api.nx.vet). Each skill is a small, self-contained bundle — a
Markdown brief (`SKILL.md`), a few dependency-free helper scripts, and reference notes.
Hand one to an AI coding assistant (Claude Code, Codex, Cursor, or any LLM) and it builds
the tool for you.

This repo is also a **Claude Code plugin marketplace**, so you can install a skill by name.

## Install as a Claude Code plugin

In Claude Code:

```
/plugin marketplace add nervextech/nxvet-skills
/plugin install voice-notes-to-reminders@nxvet
```

Then invoke it anytime with `/voice-notes-to-reminders:voice-notes-to-reminders`.
Run `/plugin marketplace update nxvet` later to pick up new or updated skills.

## Use with any other assistant (no install)

Open a skill's folder in your assistant and say:

> Read SKILL.md and implement it. Start with Phase 0.

Each skill's `INSTALL.md` has per-agent notes (Claude Code, Codex, Cursor, plain chat).

## Skills

| Skill | What it does |
|---|---|
| [voice-notes-to-reminders](voice-notes-to-reminders/) | Turn NxVET voice notes into **local** reminders, calendar events (`.ics`), and a daily triage note — entirely on your own machine, no send paths. |

Browse them on the [NxVET Skills gallery](https://api.nx.vet/skills.html).

## What you'll need

- A NxVET API key — [app.nx.vet → Integrations → API Keys](https://app.nx.vet/integrations)
  (starts `nxvet_sk_`). Keep it private; the skills store it locally and never send it anywhere
  but `app.nx.vet`.
- Optionally, the hosted [NxVET MCP server](https://api.nx.vet/mcp.html) so your assistant can
  call the API as tools.

## Safety

Skills are plain Markdown + standard-library Python — nothing runs at install time, and you (or
your assistant) can read every line before running it. The `voice-notes-to-reminders` skill is
local-only: its only network calls are authenticated reads to `https://app.nx.vet`, and it never
sends email or messages on your behalf.

## License

[MIT](LICENSE) © NerveX
