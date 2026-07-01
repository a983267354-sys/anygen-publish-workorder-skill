#!/usr/bin/env python3
"""Create a public pending task in the Xibu SM field log app.

The bearer token is intentionally read from the runtime environment or CLI,
not from this repository.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request


DEFAULT_URL = "https://swszion.work:886/api/tasks/from-bot"


def compact(value: str | None) -> str | None:
    if value is None:
        return None
    clean = value.strip()
    return clean or None


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Publish an AnyGen/Lark mention as a draft workorder task.")
    parser.add_argument("--api-url", default=os.environ.get("WORKORDER_API_URL", DEFAULT_URL))
    parser.add_argument("--token", default=os.environ.get("WORKORDER_BOT_TOKEN"))
    parser.add_argument("--json", help="JSON object payload. CLI fields override this payload when provided.")
    parser.add_argument("--store-name")
    parser.add_argument("--store-address")
    parser.add_argument("--store-mid")
    parser.add_argument("--case-type", action="append", dest="case_types")
    parser.add_argument("--source-message")
    parser.add_argument("--notes")
    parser.add_argument("--source", default="lark_mention")
    parser.add_argument("--dry-run", action="store_true")
    return parser.parse_args()


def build_payload(args: argparse.Namespace) -> dict[str, object]:
    payload: dict[str, object] = {}
    if args.json:
        try:
            loaded = json.loads(args.json)
        except json.JSONDecodeError as exc:
            raise SystemExit(f"Invalid --json payload: {exc}") from exc
        if not isinstance(loaded, dict):
            raise SystemExit("--json must be a JSON object")
        payload.update(loaded)

    field_map = {
        "store_name": args.store_name,
        "store_address": args.store_address,
        "store_mid": args.store_mid,
        "source_message": args.source_message,
        "notes": args.notes,
        "source": args.source,
    }
    for key, value in field_map.items():
        clean = compact(value)
        if clean is not None:
            payload[key] = clean

    if args.case_types:
        payload["case_types"] = [item.strip() for item in args.case_types if item.strip()]

    if not compact(str(payload.get("store_name", ""))):
        raise SystemExit("store_name is required")

    payload.setdefault("case_types", ["现场支持"])
    payload.setdefault("source", "lark_mention")
    return payload


def post_payload(api_url: str, token: str, payload: dict[str, object]) -> dict[str, object]:
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    request = urllib.request.Request(
        api_url,
        data=data,
        method="POST",
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "anygen-publish-workorder/1.0",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            body = response.read().decode("utf-8")
            return json.loads(body)
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise SystemExit(f"HTTP {exc.code}: {body}") from exc
    except urllib.error.URLError as exc:
        raise SystemExit(f"Request failed: {exc.reason}") from exc


def main() -> int:
    args = parse_args()
    payload = build_payload(args)
    if args.dry_run:
        print(json.dumps({"api_url": args.api_url, "payload": payload}, ensure_ascii=False, indent=2))
        return 0

    token = compact(args.token)
    if token is None:
        raise SystemExit("WORKORDER_BOT_TOKEN is required")

    result = post_payload(args.api_url, token, payload)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
