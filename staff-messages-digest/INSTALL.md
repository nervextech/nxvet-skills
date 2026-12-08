# Installing this recipe into your agent

This bundle is **agent-neutral**: it's `SKILL.md` (the recipe) + `scripts/` (two dependency-free
Python 3 files) + `reference/` (API + security notes). Any capable coding agent can read
`SKILL.md` and implement it. Pick your agent below.

First, the operator's part is the same:

1. Get a NxVET API key — **app.nx.vet → Integrations → API Keys** (starts `nxvet_sk_`).
2. Put this skill in a project folder.
3. Start your agent there and tell it to read `SKILL.md` and build it.

The agent stores the key in a local `.env` — never hard-coded, never committed, never pasted
into a chat that leaves your machine.

## Claude Code

**Install as a plugin (recommended)** — installs once, invoke by name, updates later.
In Claude Code, run:

```
/plugin marketplace add nervextech/nxvet-skills
/plugin install staff-messages-digest@nxvet
```

Then invoke it anytime with `/staff-messages-digest:staff-messages-digest`.
Later, `/plugin marketplace update nxvet` pulls any new or updated skills.

**Or, no install** — work in the project folder and say:

> Read SKILL.md and implement it. Start with Phase 0.

(Optional) add the NxVET MCP server so the agent can call the API as tools:

```bash
claude mcp add nxvet --transport http https://mcp.nx.vet/mcp \
  --header "Authorization: Bearer nxvet_sk_YOUR_API_KEY"
```

## Codex CLI

Codex reads `AGENTS.md` from the working directory:

```bash
cd staff-messages-digest
printf '%s\n' '# Build task' \
  'Read SKILL.md in this folder and implement it. Start with Phase 0.' > AGENTS.md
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

- Cursor: copy `SKILL.md` into `.cursor/rules/messages-digest.md` (or open it and say "implement
  this").
- Any editor agent: open the folder, open `SKILL.md` and the files under `reference/`, and
  prompt: *"Read SKILL.md and implement it phase by phase, starting with Phase 0."*

## Any other LLM / plain chat

Paste `SKILL.md` (and the `reference/*.md` files) into the chat and say: *"Build this as
described, phase by phase, starting with Phase 0. Ask me for the API key when you reach it."*
The two scripts under `scripts/` are stdlib-only Python 3.

## What the agent will create in your project folder

```
.env                              # NXVET_API_KEY (git-ignored)
config.json                       # timezone, organizationId, organizationName, userId
scripts/                          # collect_messages.py, write_digest.py (from this bundle)
output/
  MessagesDigest_2026-12-07.md    # the day's digest, readable by you only
```

Nothing here is sent anywhere, and no message is marked as read. The only outbound calls are
authenticated **read-only** `GET`s to `https://app.nx.vet`. See `reference/security.md`.
