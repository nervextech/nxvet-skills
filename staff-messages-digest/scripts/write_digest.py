#!/usr/bin/env python3
"""
write_digest.py — turn the JSON from collect_messages.py into a plain-English markdown digest.

Stdlib only. No network. Reads JSON on stdin, writes markdown to --out (or stdout).

Usage:
    python3 collect_messages.py | python3 write_digest.py --out output/MessagesDigest_2026-12-07.md
"""
import argparse
import json
import os
import sys

STATE_WORDS = {
    "heard": "heard on their badge",
    "read": "read in Messages",
    "waiting": "on their badge, not played yet",
    "sending": "on its way to their badge",
    "missed": "MISSED on their badge (still in their Messages)",
    "inbox": "in their Messages, not opened yet",
}


def clean(text):
    """One line of someone else's words, safe to put in markdown."""
    text = " ".join(str(text or "").split())
    for ch in ("\\", "`", "*", "_", "[", "]", "<", ">", "|", "#"):
        text = text.replace(ch, "\\" + ch)
    return text


def where(message):
    if message["source"] == "device":
        return "on %s" % clean(message["fromDevice"]) if message.get("fromDevice") else "on a badge"
    return "from an app" if message["source"] == "api" else "from the Messages page"


def body(message):
    if message.get("text"):
        return "“%s”" % clean(message["text"])
    return "(a recording of %s s with no text: listen to it in Messages)" % message.get("seconds", 0)


def plural(n, one, many=None):
    return "%d %s" % (n, one if n == 1 else (many or one + "s"))


def render(data):
    c = data["counts"]
    day = data["from"][:10] if data["from"][:10] == data["to"][:10] else "%s to %s" % (data["from"][:10], data["to"][:10])
    lines = ["# Staff messages: %s" % day, "",
             "%s · %s to %s (%s)" % (clean(data["organization"]), data["from"], data["to"], data["timezone"]), ""]

    lines += ["## At a glance", ""]
    if c["received"] == 0 and c["sent"] == 0:
        lines += ["No messages to you or from you in this period.", ""]
    else:
        lines.append("- %s for you, %s still unread." % (plural(c["received"], "message"), c["receivedUnread"] or "none"))
        if c["receivedFromDevices"]:
            lines.append("- %s said on a badge." % c["receivedFromDevices"])
        lines.append("- %s sent by you." % plural(c["sent"], "message"))
        if c["sentMissedOnABadge"]:
            lines.append("- **%s you sent %s missed on a badge.** See below." % (c["sentMissedOnABadge"], "was" if c["sentMissedOnABadge"] == 1 else "were"))
        lines.append("")
    if c["unreadInAll"] > c["receivedUnread"]:
        lines += ["You have %s unread in all, counting earlier days." % c["unreadInAll"], ""]

    # Over several days a time alone does not say which day.
    several = data["from"][:10] != data["to"][:10]
    for m in data["received"] + data["sent"]:
        m["when"] = m["at"][5:] if several else m["at"][11:]
    unread = [m for m in data["received"] if m["unread"]]
    seen = [m for m in data["received"] if not m["unread"]]
    if unread:
        lines += ["## Still unread", ""]
        lines += ["- %s · **%s** %s%s: %s" % (m["when"], clean(m["from"]), where(m),
                                                " (to %s)" % clean(m["to"]) if m["toKind"] == "group" else "", body(m)) for m in unread]
        lines.append("")
    if seen:
        lines += ["## Heard or read", ""]
        lines += ["- %s · **%s** %s%s: %s" % (m["when"], clean(m["from"]), where(m),
                                                " (to %s)" % clean(m["to"]) if m["toKind"] == "group" else "", body(m)) for m in seen]
        lines.append("")

    if data["sent"]:
        lines += ["## Sent by you", ""]
        for m in data["sent"]:
            lines.append("- %s · to **%s**: %s" % (m["when"], clean(m["to"]), body(m)))
            for r in m["recipients"]:
                lines.append("  - %s: %s" % (clean(r["name"]), STATE_WORDS.get(r["state"], r["state"])))
        lines.append("")

    if data.get("truncated"):
        lines += ["> This period holds more messages than the digest reads at once. The oldest are missing.", ""]
    lines += ["---", "Read-only: nothing was sent, and no message was marked as read."]
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", help="write the digest here (default: stdout)")
    args = parser.parse_args()
    try:
        data = json.load(sys.stdin)
    except json.JSONDecodeError:
        sys.exit("ERROR: expected the JSON from collect_messages.py on stdin")
    text = render(data)
    if not args.out:
        sys.stdout.write(text)
        return
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(text)
    # Messages hold names and clinical details: readable by you only.
    try:
        os.chmod(args.out, 0o600)
    except OSError:
        pass
    print("Wrote %s" % args.out)


if __name__ == "__main__":
    main()
