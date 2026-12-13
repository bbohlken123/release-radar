"""Reads the input data: accounts, opportunities, releases and call transcripts.

Every other part of the program gets its data through these four functions, so if the
data ever comes from somewhere else (like Gong), only this file has to change.

Try it:  uv run python -m release_radar.data_sources
"""

import csv
import json
import re

from release_radar import config


def load_accounts():
    """Return the priority accounts as a list of dicts, one per row of accounts.csv.

    Example item: {"account_id": "ACC-001", "account_name": "Halcyon Health", ...}
    Only the first TOP_N_ACCOUNTS are returned.
    """
    with open(config.ACCOUNTS_FILE, newline="", encoding="utf-8") as f:
        accounts = list(csv.DictReader(f))
    return accounts[: config.TOP_N_ACCOUNTS]


def load_opportunities():
    """Return a dict that maps each account_id to its opportunity (one per account).

    Example: {"ACC-001": {"opp_id": "OPP-1001", "stage": "Closed Lost", ...}, ...}
    """
    with open(config.OPPORTUNITIES_FILE, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    return {row["account_id"]: row for row in rows}


def load_releases(since=None):
    """Return the product releases from the Slack export as a list of dicts.

    Each release gets these keys:
      release_id  e.g. "R01"
      date        e.g. "2026-11-03"
      stage       the label before the colon in the title: "GA", "Beta", "Pilot",
                  "Limited availability" or "Pricing"
      title       e.g. "Automatic PII redaction for recordings and transcripts"
      text        the full Slack message, unchanged

    since: optional date string like "2026-12-01"; if given, only releases on or
    after that date are returned.
    """
    with open(config.RELEASES_FILE, encoding="utf-8") as f:
        messages = json.load(f)

    releases = []
    for message in messages:
        date = message["ts"][:10]  # "2026-11-03T16:02:00Z" -> "2026-11-03"
        if since and date < since:
            continue

        # The headline is the bold part between asterisks, e.g. "*GA: PII redaction*".
        headline_match = re.search(r"\*([^*]+)\*", message["text"])
        headline = headline_match.group(1) if headline_match else ""
        if ":" in headline:
            stage, title = headline.split(":", 1)
        else:
            stage, title = "Unknown", headline

        releases.append({
            "release_id": message["release_id"],
            "date": date,
            "stage": stage.strip(),
            "title": title.strip(),
            "text": message["text"],
        })
    return releases


def load_transcripts(account_id):
    """Return the call transcripts for one account, oldest first.

    Each transcript is a dict: {"filename": ..., "date": ..., "text": ...}.
    Returns an empty list if the account has no calls.

    The DATA_SOURCE setting decides where transcripts come from. Only "mock"
    (files in data/transcripts/) works today.
    """
    if config.DATA_SOURCE == "mock":
        return _load_transcripts_from_files(account_id)
    if config.DATA_SOURCE == "gong":
        raise NotImplementedError("Gong is not connected yet. Set DATA_SOURCE=mock in .env.")
    raise ValueError(f"Unknown DATA_SOURCE {config.DATA_SOURCE!r}. Use 'mock' or 'gong'.")


def _load_transcripts_from_files(account_id):
    """Find the transcript files whose 'ACCOUNT:' line names this account.

    We match on the ACCOUNT line inside the file rather than the file name, because
    file names are shortened (Orchard Retail Group's file says "orchard-retail").
    """
    account_names = {a["account_id"]: a["account_name"] for a in load_accounts()}
    account_name = account_names.get(account_id)
    if account_name is None:
        return []

    transcripts = []
    for path in sorted(config.TRANSCRIPTS_DIR.glob("*.txt")):
        text = path.read_text(encoding="utf-8")
        header = _read_header(text)
        if header.get("ACCOUNT") == account_name:
            transcripts.append({
                "filename": path.name,
                "date": header.get("DATE", ""),
                "text": text,
            })
    transcripts.sort(key=lambda t: t["date"])
    return transcripts


def _read_header(text):
    """Read the 'KEY: value' lines at the top of a transcript, up to the '---' line."""
    header = {}
    for line in text.splitlines():
        if line.strip() == "---":
            break
        if ":" in line and not line.startswith(" "):
            key, value = line.split(":", 1)
            header[key.strip()] = value.strip()
    return header


# This part only runs when you start the file directly, as a quick check.
if __name__ == "__main__":
    print(f"DATA_SOURCE = {config.DATA_SOURCE}\n")

    accounts = load_accounts()
    opportunities = load_opportunities()
    print(f"{len(accounts)} accounts:")
    for account in accounts:
        account_id = account["account_id"]
        transcripts = load_transcripts(account_id)
        opp = opportunities.get(account_id, {})
        print(
            f"  {account_id}  {account['account_name']:<24}"
            f"  transcripts: {len(transcripts)}"
            f"  opportunity: {opp.get('stage', '-')}"
        )

    releases = load_releases()
    print(f"\n{len(releases)} releases:")
    for r in releases:
        print(f"  {r['release_id']}  {r['date']}  {r['stage']:<20}  {r['title']}")
