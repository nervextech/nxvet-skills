# NxVET API notes for the staff messages digest

Base URL `https://app.nx.vet`. Every call carries `Authorization: Bearer nxvet_sk_...`. Full
reference: https://api.nx.vet (API Reference → Staff messages) and
https://api.nx.vet/llms-full.txt section 2.17.

## The two calls this tool makes

| Call | Why |
|---|---|
| `GET /api/auth/me` | Who the key acts as. `apiKey.organizationId` is the organization; `userId` is the person. Called once, then kept in `config.json`. |
| `GET /api/nxhub/organizations/{org}/staff-messages?limit=200&before=...` | The person's messages, newest first. |

Nothing else. In particular the tool does **not** call `POST .../staff-messages` (send),
`POST .../staff-messages/read` (mark read), `GET .../{id}/audio` (download audio) or anything
under `/check-in` (device check-in).

## Paging

The list is newest first. `limit` is 200 at most. The answer carries `nextBefore`; pass it as
`before` for the older page, until a message is older than the start of your period or
`nextBefore` is null. `unreadCount` on the answer is the person's unread total across all days.

## A message

```json
{ "id": "…", "createdAt": "2026-12-08T15:04:05Z", "source": "device",
  "fromUserId": null, "fromName": "Sam Patel", "fromDeviceName": "Treatment",
  "toKind": "person", "toName": "Alex Rivera",
  "text": "Ask Alex if the lab results are back", "durationMs": 2100,
  "sentByMe": false, "toMe": true, "unread": true,
  "recipients": [ { "name": "Alex Rivera", "state": "inbox" } ] }
```

| Field | Meaning |
|---|---|
| `createdAt` | UTC. Convert to the clinic's timezone before you group by day. |
| `source` | `badge` (said on an Extero badge), `portal` (the Messages page), `api` (sent by a program) |
| `fromDeviceName` | The badge it was said on, for `badge` messages |
| `toKind` | `person` or `group` |
| `text` | What was typed, or what the badge heard. **Null for a recording** sent from the page or the API |
| `toMe`, `sentByMe` | Whether it is for the key's person, and whether they sent it |
| `unread` | For the person, and neither heard on their badge nor opened |
| `recipients[].state` | `heard`, `read`, `waiting`, `sending`, `missed`, `inbox` (see SKILL.md, Phase 3) |

## Errors

| Status | Meaning |
|---|---|
| `401` | The key is wrong, revoked or expired |
| `402` | The organization has no plan |
| `403` | A scoped key without `staff-messages:read` |
| `429` | Too many requests. Wait for `Retry-After` |
