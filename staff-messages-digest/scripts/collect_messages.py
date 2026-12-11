#!/usr/bin/env python3
"""
collect_messages.py — gather one day of your NxVET staff messages (the walkie-talkie messages
staff send each other on Extero badges and the Messages page of app.nx.vet).

Read-only. Stdlib only (no pip installs). The only network calls are authenticated GETs to
https://app.nx.vet. It never sends a message, never marks one as read, never downloads audio,
and never prints the API key.

The API key acts as the person who created it, so "your messages" are that person's: the ones
sent to them (directly or through a staff group) and the ones they sent.

Output: one JSON object on stdout that write_digest.py (or your assistant) turns into a digest.

Usage:
    python3 collect_messages.py                      # today so far, timezone from config.json
    python3 collect_messages.py --date 2026-12-07    # one whole day
    python3 collect_messages.py --days 3             # the last 3 days up to now
    python3 collect_messages.py --tz America/Toronto
"""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

try:
    from zoneinfo import ZoneInfo
except ImportError:  # pragma: no cover
    ZoneInfo = None

BASE_URL = "https://app.nx.vet"
PROJECT = os.getcwd()
CONFIG_PATH = os.path.join(PROJECT, "config.json")
PAGE_SIZE = 200          # the API's maximum
MAX_PAGES = 25           # 5,000 messages: far more than a day holds; a stop, not a target


def load_env_key():
    key = os.environ.get("NXVET_API_KEY")
    if not key:
        env_path = os.path.join(PROJECT, ".env")
        if os.path.exists(env_path):
            with open(env_path) as f:
                for line in f:
                    line = line.strip()
                    if line.startswith("NXVET_API_KEY="):
                        key = line.split("=", 1)[1].strip().strip('"').strip("'")
                        break
    if not key:
        sys.exit("ERROR: NXVET_API_KEY not found in the environment or ./.env")
    key = key.strip()
    if not key.startswith("nxvet_sk_"):
        sys.exit("ERROR: NXVET_API_KEY does not look like an NxVET API key (they start with nxvet_sk_)")
    return key


def base_url():
    """https://app.nx.vet, or NXVET_API_BASE for a test server on this computer only."""
    override = os.environ.get("NXVET_API_BASE", "").rstrip("/")
    if not override:
        return BASE_URL
    host = urllib.parse.urlparse(override).hostname or ""
    if host not in ("localhost", "127.0.0.1", "::1"):
        sys.exit("ERROR: NXVET_API_BASE may only point at this computer (the key is never sent elsewhere)")
    return override


def load_config():
    if os.path.exists(CONFIG_PATH):
        with open(CONFIG_PATH) as f:
            return json.load(f)
    return {}


def get(path, key, params=None, attempts=4):
    """One authenticated GET. Retries 429 and 5xx with backoff; anything else is final."""
    url = base_url() + path
    if params:
        url += "?" + urllib.parse.urlencode({k: v for k, v in params.items() if v is not None})
    for attempt in range(attempts):
        request = urllib.request.Request(url, headers={
            "Authorization": "Bearer " + key,
            "Accept": "application/json",
            "User-Agent": "nxvet-skill-staff-messages-digest",
        })
        try:
            with urllib.request.urlopen(request, timeout=20) as response:
                return json.loads(response.read().decode("utf-8") or "null")
        except urllib.error.HTTPError as error:
            body = error.read().decode("utf-8", "replace")[:300]
            if error.code in (429, 502, 503, 504) and attempt < attempts - 1:
                wait = error.headers.get("Retry-After")
                time.sleep(min(float(wait), 30) if wait and wait.isdigit() else 2 ** attempt)
                continue
            hints = {
                401: "the API key was not accepted (wrong, revoked or expired)",
                402: "this organization has no plan, so the API is closed to it",
                403: "this key is not allowed to read staff messages",
                404: "not found (is the organization id in config.json right?)",
            }
            sys.exit("ERROR: GET %s -> %s: %s" % (path, error.code, hints.get(error.code, body)))
        except (urllib.error.URLError, TimeoutError) as error:
            if attempt < attempts - 1:
                time.sleep(2 ** attempt)
                continue
            sys.exit("ERROR: could not reach NxVET: %s" % error)


def parse_time(value):
    """An API timestamp (ISO 8601, UTC) as an aware datetime."""
    text = str(value).replace("Z", "+00:00")
    # Python before 3.11 accepts at most 6 fractional digits.
    if "." in text:
        head, rest = text.split(".", 1)
        digits = "".join(ch for ch in rest if ch.isdigit())
        tail = rest[len(digits):]
        text = head + "." + digits[:6] + tail
    parsed = datetime.fromisoformat(text)
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)


def window(args, tz):
    now = datetime.now(tz)
    if args.date:
        try:
            start = datetime.strptime(args.date, "%Y-%m-%d").replace(tzinfo=tz)
        except ValueError:
            sys.exit("ERROR: --date must look like 2026-12-07")
        return start, min(start + timedelta(days=1), now) if start.date() == now.date() else start + timedelta(days=1)
    start_today = now.replace(hour=0, minute=0, second=0, microsecond=0)
    return start_today - timedelta(days=max(args.days, 1) - 1), now


def identity(key, config):
    """Who the key acts as. Read once and kept in config.json so later runs skip the call."""
    if config.get("organizationId") and config.get("userId"):
        return config
    me = get("/api/auth/me", key)
    config = dict(config)
    config["organizationId"] = (me.get("apiKey") or {}).get("organizationId") or me.get("organizationId")
    config["organizationName"] = me.get("organizationName") or ""
    config["userId"] = me.get("userId")
    if not config["organizationId"] or not config["userId"]:
        sys.exit("ERROR: NxVET did not say who this key belongs to")
    try:
        with open(CONFIG_PATH, "w") as f:
            json.dump(config, f, indent=2)
    except OSError:
        pass
    return config


def collect(key, config, start, end):
    """Every message of yours created in [start, end), newest first, a page at a time."""
    path = "/api/nxhub/organizations/%s/staff-messages" % config["organizationId"]
    before = end.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")
    messages, unread_total, truncated = [], 0, False
    for page_number in range(MAX_PAGES):
        page = get(path, key, {"limit": PAGE_SIZE, "before": before}) or {}
        if page_number == 0:
            unread_total = page.get("unreadCount", 0)
        batch = page.get("messages") or []
        reached_start = False
        for message in batch:
            created = parse_time(message["createdAt"])
            if created < start:
                reached_start = True
                break
            if created < end:
                messages.append(message)
        before = page.get("nextBefore")
        if reached_start or not before or not batch:
            break
    else:
        truncated = True
    return messages, unread_total, truncated


def slim(message, tz):
    """What the digest needs from a message, with its time in the clinic's timezone."""
    created = parse_time(message["createdAt"]).astimezone(tz)
    return {
        "id": message.get("id"),
        "at": created.strftime("%Y-%m-%d %H:%M"),
        "source": message.get("source"),                  # device | portal | api
        "from": message.get("fromName") or message.get("fromDeviceName") or "A badge",
        "fromDevice": message.get("fromDeviceName"),
        "toKind": message.get("toKind"),                  # person | group
        "to": message.get("toName"),
        "text": (message.get("text") or "").strip() or None,
        "seconds": round((message.get("durationMs") or 0) / 1000),
        "sentByMe": bool(message.get("sentByMe")),
        "toMe": bool(message.get("toMe")),
        "unread": bool(message.get("unread")),
        "recipients": [{"name": r.get("name"), "state": r.get("state")} for r in (message.get("recipients") or [])],
    }


def main():
    parser = argparse.ArgumentParser(description="Collect your NxVET staff messages for a digest (read-only).")
    parser.add_argument("--date", help="one whole day, YYYY-MM-DD (clinic timezone)")
    parser.add_argument("--days", type=int, default=1, help="the last N days up to now (default 1 = today)")
    parser.add_argument("--tz", help="IANA timezone; default from config.json, else America/New_York")
    args = parser.parse_args()

    key = load_env_key()
    config = load_config()
    tz_name = args.tz or config.get("timezone") or "America/New_York"
    if ZoneInfo is None:
        sys.exit("ERROR: this needs Python 3.9 or newer (zoneinfo)")
    try:
        tz = ZoneInfo(tz_name)
    except Exception:
        sys.exit("ERROR: unknown timezone %r (use an IANA name such as America/Toronto)" % tz_name)

    config = identity(key, config)
    start, end = window(args, tz)
    messages, unread_total, truncated = collect(key, config, start, end)
    items = [slim(m, tz) for m in sorted(messages, key=lambda m: m["createdAt"])]
    received = [m for m in items if m["toMe"] and not m["sentByMe"]]
    sent = [m for m in items if m["sentByMe"]]
    states = [r["state"] for m in sent for r in m["recipients"]]
    json.dump({
        "organization": config.get("organizationName") or config["organizationId"],
        "timezone": tz_name,
        "from": start.strftime("%Y-%m-%d %H:%M"),
        "to": end.strftime("%Y-%m-%d %H:%M"),
        "counts": {
            "received": len(received),
            "receivedUnread": sum(1 for m in received if m["unread"]),
            "receivedFromDevices": sum(1 for m in received if m["source"] == "device"),
            "receivedWithoutText": sum(1 for m in received if not m["text"]),
            "sent": len(sent),
            "sentHeardOnABadge": states.count("heard"),
            "sentRead": states.count("read"),
            "sentMissedOnABadge": states.count("missed"),
            "sentStillWaiting": states.count("waiting") + states.count("sending") + states.count("inbox"),
            "unreadInAll": unread_total,
        },
        "received": received,
        "sent": sent,
        "truncated": truncated,
    }, sys.stdout, indent=2)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
