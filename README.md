# reset-query

Codex skill for safely querying ChatGPT reset-credit availability from local Codex credentials.

The skill reads `~/.codex/auth.json` at runtime and sends the ChatGPT reset-credit request with the local access token and account id. It prints only a sanitized summary: query time, available count, card status, reset type, granted time, and expiry time.

## Files

- `SKILL.md`: skill instructions and safety rules.
- `scripts/query_reset_credits.py`: reset-credit query script.
- `agents/openai.yaml`: Codex-facing display metadata.

## Install

Copy this folder to:

```bash
~/.codex/skills/reset-query
```

Then invoke the skill as `reset-query` or `重置查询`.

## Safety

Do not print or commit `~/.codex/auth.json`, access tokens, refresh tokens, id tokens, cookies, or full account identifiers.

