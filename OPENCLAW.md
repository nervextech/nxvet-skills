# OpenClaw and ClawHub support

NxVET Skills supports OpenClaw as user-invocable skills distributed through
[ClawHub](https://clawhub.ai). The same source folders continue to work as Claude Code
plugins and as agent-neutral skill recipes.

## Published skills

| Skill | ClawHub listing |
|---|---|
| Voice notes to reminders | [@talnirnx/voice-notes-to-reminders](https://clawhub.ai/talnirnx/skills/voice-notes-to-reminders) |
| Clinic activity report | [@talnirnx/clinic-activity-report](https://clawhub.ai/talnirnx/skills/clinic-activity-report) |

The listings are published from the public
[`nervextech/nxvet-skills`](https://github.com/nervextech/nxvet-skills) repository.
The ClawHub publisher account identifies the registry owner; it does not change the
source repository or its ownership.

## Requirements

- OpenClaw with ClawHub skill installation support
- Python 3 on the OpenClaw host
- A NxVET account and `NXVET_API_KEY`
- An NxHUB device for the voice-note workflow

Create an API key at [app.nx.vet → Integrations](https://app.nx.vet/integrations).
Keep the key out of prompts, source control, logs, and published skill files.

Both skills declare `python3` and `NXVET_API_KEY` through
`metadata.openclaw.requires`. OpenClaw may withhold a skill from the active skill list
until these requirements are available.

## Install

Install a skill into the current OpenClaw workspace:

```bash
openclaw skills install @talnirnx/voice-notes-to-reminders
openclaw skills install @talnirnx/clinic-activity-report
```

Add `--global` to make a skill available to all local agents:

```bash
openclaw skills install @talnirnx/voice-notes-to-reminders --global
openclaw skills install @talnirnx/clinic-activity-report --global
```

Configure `NXVET_API_KEY` as an environment variable or through OpenClaw's per-skill
credential configuration. Do not put a real key in `SKILL.md` or `openclaw.json`
plaintext committed to a repository.

## Invoke

OpenClaw exposes both skills as slash commands:

```text
/voice-notes-to-reminders process today's new NxHUB voice notes
/clinic-activity-report generate this week's clinic activity report
```

Natural requests work as well:

```text
Check my latest NxHUB voice notes and create local reminders.
Generate a read-only clinic activity report for the last seven days.
```

The skills use OpenClaw's `{baseDir}` placeholder to locate their bundled Python
helpers regardless of where OpenClaw installs them.

## Update and verify

```bash
openclaw skills update --all
openclaw skills verify @talnirnx/voice-notes-to-reminders
openclaw skills verify @talnirnx/clinic-activity-report
```

Review each ClawHub security audit before installing or updating. Pin an installed
version when an environment requires controlled upgrades.

## Security boundaries

- The voice-note skill makes authenticated NxVET reads and creates local Markdown and
  `.ics` files. It does not send email, messages, or calendar invitations.
- The clinic-report skill is read-only and writes its report locally.
- Runtime API credentials go only to NxVET endpoints described in each skill's
  `reference/security.md`.
- Installing these skills does not require GitHub OAuth. GitHub/ClawHub authentication
  is only needed by maintainers publishing releases.
- ClawHub performs automated review, but registry scanning is not a substitute for
  reading the skill and its bundled scripts.

## Optional NxVET MCP connection

The hosted NxVET MCP server can expose authenticated API operations as tools:

```text
https://mcp.nx.vet/mcp
```

Use Streamable HTTP and send `Authorization: Bearer ${NXVET_API_KEY}` through secret
configuration. Never paste a live credential into a skill or chat transcript.

## Maintainer publishing notes

Each skill folder also contains `.claude-plugin/plugin.json`. ClawHub's CLI currently
identifies a folder containing that manifest as a plugin before applying
`.clawhubignore`. Stage a clean skill bundle without `.claude-plugin`, `INSTALL.md`, or
Python cache files before publishing, while preserving source attribution:

```bash
stage_root="$(mktemp -d)"
skill="voice-notes-to-reminders"
mkdir -p "$stage_root/$skill"
rsync -a \
  --exclude ".claude-plugin" \
  --exclude "INSTALL.md" \
  --exclude "__pycache__" \
  "$skill/" "$stage_root/$skill/"

clawhub skill publish "$stage_root/$skill" \
  --slug "$skill" \
  --name "NxHUB Voice Notes to Reminders" \
  --source-repo nervextech/nxvet-skills \
  --source-commit "$(git rev-parse HEAD)" \
  --source-ref main \
  --source-path "$skill" \
  --dry-run
```

Remove `--dry-run` only after checking the resolved files, source commit, version, and
publisher identity. Repeat with `clinic-activity-report` and its display name.

Publishing a skill through ClawHub releases that registry artifact under MIT-0. The
source repository remains licensed under its root [MIT license](LICENSE).
