# Installing this recipe into your agent

This bundle is **agent-neutral**: it's `SKILL.md` (the recipe) + `scripts/` (two dependency-free
Python 3 files) + `reference/` (the API/security/state notes). Any capable coding agent can read
`SKILL.md` and implement it. Pick your agent below.

In every case, the operator's part is the same three things first:

1. Get a NxVET API key — **app.nx.vet → Integrations → API Keys** (starts `nxvet_sk_`).
2. Unzip this bundle into a project folder (e.g. `~/voice-notes-to-reminders/`).
3. Start your agent in that folder and tell it to read `SKILL.md` and build it.

The agent stores the key in a local `.env` — never hard-coded, never committed, never pasted
into a chat that leaves your machine.

---

## Claude Code

**Install as a plugin (recommended)** — installs once, invoke by name, updates later.
In Claude Code, run:

```
/plugin marketplace add nervextech/nxvet-api-portal
/plugin install voice-notes-to-reminders@nxvet
```

Then invoke it anytime with `/voice-notes-to-reminders:voice-notes-to-reminders`.
Later, `/plugin marketplace update nxvet` pulls any new or updated skills.

**Or, no install** — work in the project folder and say:

> Read SKILL.md and implement it. Start with Phase 0.

(Optional) add the NxVET MCP server so the agent can call the API as tools:

```bash
claude mcp add nxvet --transport http https://mcp.nx.vet/mcp \
  --header "Authorization: Bearer nxvet_sk_YOUR_API_KEY"
```

## Codex CLI

Codex reads `AGENTS.md` from the working directory. Point it at the recipe:

```bash
cd voice-notes-to-reminders
printf '%s\n' '# Build task' 'Read SKILL.md in this folder and implement it. Start with Phase 0.' > AGENTS.md
codex
```

(Optional) add the MCP server in `~/.codex/config.toml`:

```toml
[mcp_servers.nxvet]
command = "npx"
args = ["-y", "nxvet-mcp"]
env = { "NXVET_API_KEY" = "nxvet_sk_YOUR_API_KEY" }
```

## Cursor / other editor agents

Put the recipe where the agent auto-loads rules, or just open `SKILL.md` and prompt it.

- Cursor: copy `SKILL.md` into `.cursor/rules/voice-notes.md` (or open it and say "implement this").
- Any editor agent: open the folder, open `SKILL.md`, and prompt: *"Read SKILL.md and the files
  under reference/, then implement it phase by phase starting with Phase 0."*

MCP-capable editors can add `https://mcp.nx.vet/mcp` with a `Bearer nxvet_sk_...` header — see
https://api.nx.vet/mcp.html.

## Any other LLM / plain chat

No skill machinery required. Paste `SKILL.md` (and the `reference/*.md` files) into the chat and
say: *"Build this as described, phase by phase, starting with Phase 0. Ask me for the API key
when you reach it."* The two scripts under `scripts/` are stdlib-only Python 3 — the model can
reproduce or adapt them from the bundle.

---

## What the agent will create in your project folder

```
.env                # NXVET_API_KEY (git-ignored)
config.json         # orgId, deviceId, source, timezone
scripts/            # nxvet_poll.py, make_ics.py (from this bundle)
state/              # processed_ids.json, run.log (git-ignored)
output/
  Reminders_YYYY-MM-DD.md
  events/*.ics
NOTES.md            # what Phase 1 discovery found
```

Nothing here is sent anywhere. The only outbound calls are authenticated `GET`s to
`https://app.nx.vet`. See `reference/security.md`.
