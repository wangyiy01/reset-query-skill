#!/usr/bin/env python3
"""Query ChatGPT reset credits and print only a sanitized summary."""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo


API_URL = "https://chatgpt.com/backend-api/wham/rate-limit-reset-credits"
DEFAULT_PROXY = "http://127.0.0.1:10910"
USER_AGENT = "codex-cli/0.142.5"
BEIJING = ZoneInfo("Asia/Shanghai")


def load_credentials(auth_path: Path) -> tuple[str, str]:
    try:
        auth = json.loads(auth_path.read_text())
    except FileNotFoundError:
        raise SystemExit(f"Auth file not found: {auth_path}")
    except json.JSONDecodeError as exc:
        raise SystemExit(f"Auth file is not valid JSON: {exc}")

    tokens = auth.get("tokens") or {}
    access_token = tokens.get("access_token")
    account_id = tokens.get("account_id")

    if not access_token:
        raise SystemExit("Missing tokens.access_token in auth file.")
    if not account_id:
        raise SystemExit("Missing tokens.account_id in auth file.")

    return access_token, account_id


def parse_time(value: object) -> str | None:
    if value in (None, ""):
        return None

    dt: datetime
    if isinstance(value, (int, float)):
        seconds = value / 1000 if value > 10_000_000_000 else value
        dt = datetime.fromtimestamp(seconds, tz=timezone.utc)
    elif isinstance(value, str):
        text = value.strip()
        if text.isdigit():
            seconds = int(text)
            seconds = seconds / 1000 if seconds > 10_000_000_000 else seconds
            dt = datetime.fromtimestamp(seconds, tz=timezone.utc)
        else:
            if text.endswith("Z"):
                text = text[:-1] + "+00:00"
            dt = datetime.fromisoformat(text)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
    else:
        return str(value)

    return dt.astimezone(BEIJING).strftime("%Y-%m-%d %H:%M:%S 北京时间")


def fetch_reset_credits(access_token: str, account_id: str, proxy: str | None) -> dict:
    request = urllib.request.Request(
        API_URL,
        headers={
            "Authorization": f"Bearer {access_token}",
            "ChatGPT-Account-Id": account_id,
            "Accept": "application/json",
            "User-Agent": USER_AGENT,
        },
        method="GET",
    )

    if proxy:
        opener = urllib.request.build_opener(
            urllib.request.ProxyHandler({"http": proxy, "https": proxy})
        )
    else:
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

    try:
        with opener.open(request, timeout=30) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        raise SystemExit(f"Request failed: HTTP {exc.code} {exc.reason}")
    except urllib.error.URLError as exc:
        raise SystemExit(f"Request failed: {exc.reason}")
    except json.JSONDecodeError as exc:
        raise SystemExit(f"Response was not valid JSON: {exc}")


def sanitize(data: dict) -> dict:
    cards = []
    for item in data.get("credits") or []:
        cards.append(
            {
                "status": item.get("status"),
                "resetType": item.get("reset_type"),
                "grantedAt": parse_time(item.get("granted_at")),
                "expiresAt": parse_time(item.get("expires_at")),
            }
        )

    return {
        "queryTime": datetime.now(BEIJING).strftime("%Y-%m-%d %H:%M:%S 北京时间"),
        "availableCount": data.get("available_count"),
        "credits": cards,
    }


def format_summary(summary: dict) -> str:
    lines = [
        f"查询时间：{summary['queryTime']}",
        f"availableCount: {summary.get('availableCount')}",
    ]

    for index, card in enumerate(summary.get("credits") or [], start=1):
        detail = []
        if card.get("status"):
            detail.append(f"status={card['status']}")
        if card.get("resetType"):
            detail.append(f"resetType={card['resetType']}")
        detail.append(f"发放 {card.get('grantedAt') or '未提供'}")
        detail.append(f"过期 {card.get('expiresAt') or '未提供'}")
        lines.append(f"卡 {index}：" + "，".join(detail))

    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Query ChatGPT reset credits and print a sanitized summary."
    )
    parser.add_argument(
        "--auth-path",
        default=str(Path.home() / ".codex" / "auth.json"),
        help="Path to Codex auth.json. Defaults to ~/.codex/auth.json.",
    )
    parser.add_argument(
        "--proxy",
        default=os.environ.get("RESET_QUERY_PROXY", DEFAULT_PROXY),
        help="HTTP(S) proxy URL. Use 'none' to disable.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print sanitized JSON instead of a readable summary.",
    )
    args = parser.parse_args()

    proxy = None if str(args.proxy).lower() in {"", "none", "false", "0"} else args.proxy
    access_token, account_id = load_credentials(Path(args.auth_path).expanduser())
    raw = fetch_reset_credits(access_token, account_id, proxy)
    summary = sanitize(raw)

    if args.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    else:
        print(format_summary(summary))

    return 0


if __name__ == "__main__":
    sys.exit(main())
