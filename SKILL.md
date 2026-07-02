---
name: reset-query
description: Query ChatGPT wham rate-limit reset credits from the local Codex ChatGPT credentials and return only a safe summary. Use when the user asks for "重置查询", reset credits, rate-limit reset credits, available reset count, available_count, or to "再跑一次" for the ChatGPT reset-credit check.
---

# 重置查询

## Workflow

Use this skill to query the user's ChatGPT reset-credit balance from the local Codex auth file without exposing credentials.

Run the bundled script:

```bash
python3 /Users/wangyiy/.codex/skills/reset-query/scripts/query_reset_credits.py
```

The script reads `~/.codex/auth.json`, uses `tokens.access_token` for `Authorization: Bearer ...`, and uses `tokens.account_id` for `ChatGPT-Account-Id`. It sends:

- `GET https://chatgpt.com/backend-api/wham/rate-limit-reset-credits`
- `Accept: application/json`
- `User-Agent: codex-cli/0.142.5`
- proxy `http://127.0.0.1:10910` by default

## Safety Rules

- Never print or quote `access_token`, `refresh_token`, `id_token`, cookies, or full account identifiers.
- Do not dump raw response bodies unless they have been explicitly sanitized.
- Return only the safe summary: query time, `availableCount`, and per-card `status`, `reset_type`, `granted_at`, and `expires_at` converted to Beijing time.
- If the request fails, report the HTTP status or connection problem without printing credentials or request headers.

## Useful Overrides

- Set `RESET_QUERY_PROXY` to override the default proxy.
- Set `RESET_QUERY_PROXY=none` to disable the proxy if the network no longer needs it.
- Pass `--json` to emit sanitized JSON instead of the default readable summary.
