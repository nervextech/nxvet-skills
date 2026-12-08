# NxVET Skills

Ready-made, agent-neutral **recipes** for building integrations on top of the
[NxVET API](https://api.nx.vet). Each skill is a small, self-contained bundle — a
Markdown brief (`SKILL.md`), a few dependency-free helper scripts, and reference notes.
Hand one to an AI coding assistant (Claude Code, Codex, Cursor, or any LLM) and it builds
the tool for you.

This repo supports both the **Claude Code plugin marketplace** and
**[OpenClaw through ClawHub](OPENCLAW.md)**, so you can install a skill by name.

## Install as a Claude Code plugin

In Claude Code:

```
/plugin marketplace add nervextech/nxvet-skills
/plugin install voice-notes-to-reminders@nxvet
```

Then invoke it anytime with `/voice-notes-to-reminders:voice-notes-to-reminders`.
Run `/plugin marketplace update nxvet` later to pick up new or updated skills.

## Install with OpenClaw

The skills are published on ClawHub:

```bash
openclaw skills install @talnirnx/voice-notes-to-reminders
openclaw skills install @talnirnx/clinic-activity-report
```

See [OpenClaw and ClawHub support](OPENCLAW.md) for credential setup, invocation,
security boundaries, global installation, updates, and maintainer publishing notes.

## Use with any other assistant (no install)

Open a skill's folder in your assistant and say:

> Read SKILL.md and implement it. Start with Phase 0.

Each skill's `INSTALL.md` has per-agent notes (Claude Code, Codex, Cursor, plain chat).

## Skills

| Skill | What it does |
|---|---|
| [voice-notes-to-reminders](voice-notes-to-reminders/) | Turn NxVET voice notes into **local** reminders, calendar events (`.ics`), and a daily triage note — entirely on your own machine, no send paths. |
| [clinic-activity-report](clinic-activity-report/) | A weekly plain-English **clinic activity report** for owners/managers — recording volume, per-device and per-day breakdown, week-over-week trend, and health flags (silent devices, old firmware, failing webhooks). Read-only and local. |
| [staff-messages-digest](staff-messages-digest/) | A plain-English **daily digest of your staff messages** (Extero badges and the Messages page): what colleagues sent you, unread first, and what you sent and whether it was heard. Read-only and local: nothing is sent and no message is marked as read. |

Browse them on the [NxVET Skills gallery](https://api.nx.vet/skills.html).

## What you'll need

1. **A NxVET account.** These skills work with data from the NxVET veterinary platform. If your
   clinic isn't set up yet, create an account at **[app.nx.vet](https://app.nx.vet/)**.
2. **A NxVET API key** — [app.nx.vet → Integrations → API Keys](https://app.nx.vet/integrations)
   (starts `nxvet_sk_`). Keep it private; the skills store it locally and never send it anywhere
   but `app.nx.vet`.
3. **An NxHUB device** (for the voice-note skill). NxHUB is the ambient recording device that
   captures the voice notes and conversations these skills turn into reminders and records. Get
   one at **[nx.vet/products/nxhub](https://nx.vet/products/nxhub)**.
4. Optionally, the hosted [NxVET MCP server](https://api.nx.vet/mcp.html) so your assistant can
   call the API as tools.

> **Building on NxVET?** The whole platform is designed for open, AI-friendly integration — see
> the [developer portal](https://api.nx.vet/), grab the [AI-agent reference](https://api.nx.vet/llms-full.txt),
> and connect the [MCP server](https://api.nx.vet/mcp.html). Don't have hardware yet? Start at
> [app.nx.vet](https://app.nx.vet/) and add an [NxHUB](https://nx.vet/products/nxhub).

## Safety

Skills are plain Markdown + standard-library Python — nothing runs at install time, and you (or
your assistant) can read every line before running it. The `voice-notes-to-reminders` skill is
local-only: its only network calls are authenticated reads to `https://app.nx.vet`, and it never
sends email or messages on your behalf. The same holds for `clinic-activity-report` and
`staff-messages-digest`: every skill here is read-only, with no send path.

## License

[MIT](LICENSE) © NerveX
