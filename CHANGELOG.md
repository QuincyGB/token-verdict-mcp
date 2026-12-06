# Changelog

## 0.1.5 — 2026-12-05
- Refreshed to the fleet's current 61-route registry: pre-trade is now
  $0.03 (was $0.05), batch-verdict $0.10 (was $0.20); spend guards
  updated to match (30000 / 100000 units).
- New tool: `token_second_opinion` for POST /v1/second-opinion ($0.03),
  with its own spend guard (TOKEN_VERDICT_SECOND_OPINION_MAX_AMOUNT_UNITS).

## 0.1.4
- Added pre-trade and batch-verdict tools (full route coverage at the time).
