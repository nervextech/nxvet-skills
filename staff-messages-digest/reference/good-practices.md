# Good practices

## Days are the clinic's days

`createdAt` is UTC. A message sent at 21:30 in Toronto is the next day in UTC. Always convert to
the clinic's timezone (`config.json` → `timezone`, an IANA name such as `America/Toronto`) before
deciding which day a message belongs to. The collector does this.

## Report, do not interpret

- Quote a message as it is. Do not shorten "Ask Alex if the lab results are back" to "lab
  question".
- A recording with no text is "a recording of 7 s with no text". Do not guess.
- `missed` is worth a bold line. `waiting`, `sending` and `inbox` are normal and are not problems.
- Counts come from the JSON. If the period was cut short (`truncated`), say so.

## Do not mark messages as read

The Messages page shows what is unread so the person can deal with it. A digest that marked
messages as read would hide the ones they have not answered. This tool never does.

## Keep it cheap

- One or two runs a day. The list call returns up to 200 messages; a day rarely needs a second page.
- Keep the identity in `config.json` so `/api/auth/me` is called once.
- Do not poll to catch new messages. A program that must react at once uses the event stream.

## What does not belong in this tool

- Sending or answering messages, by hand or by AI.
- Downloading audio.
- A digest of other people's messages. An owner's key can list everyone's (`scope=all`); a
  personal digest should not.

## Testing

Run it for a day you know (`--date`), open app.nx.vet/messages next to the digest, and compare:
the same messages, the same unread ones, and after the run the unread count on the page is
unchanged.
