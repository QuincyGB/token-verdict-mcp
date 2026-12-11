<!-- mcp-name: io.github.QuincyGB/token-verdict-mcp -->
# token-verdict-mcp

[![M8ven Score](https://m8ven.ai/badge/mcp/quincygb/token-verdict-mcp)](https://m8ven.ai/mcp/quincygb/token-verdict-mcp?s=readme)
[![M8ven Score](https://m8ven.ai/badge/mcp/quincygb-token-verdict-mcp-nglh21?v=c6307ba86e2a37fcc8bfe1b7374c94a4)](https://m8ven.ai/mcp/quincygb-token-verdict-mcp-nglh21?s=readme)

> **Standalone home:** This server was split out of `QuincyGB/token-verdict-tools` so each MCP server has its own GitHub repository for directory ingestion and maintenance. The PyPI package name (`token-verdict-mcp`), version, and install command are unchanged.

An [MCP](https://modelcontextprotocol.io) server (stdio transport) that
exposes **Token Verdict** as a native tool for any MCP host — Claude
Desktop, Cursor, or your own agent runtime.

Token Verdict is a pay-per-call token risk screen for AI agents: send a
token contract address, get back a verdict (**SOLID / CAUTION /
DANGER**), a 0–100 risk score, six weighted market-structure signals
explained in plain English, and a written analyst take. It costs
**$0.02 USDC per call on Base**, paid via the
[x402 protocol](https://x402.org) — no accounts, no API keys; the
payment is the authentication.

## The tools

Four tools, one per priced route on the service (the verdict tool was
the original; pre-trade and batch were added 2026-11-19 so the wrapper
covers the stall's full route list):

**`token_verdict`** — the service's core contract:

| Input | Type | Notes |
|---|---|---|
| `address` | string (required) | Token contract address (`0x...`) |
| `chain` | string, default `"base"` | `base` · `ethereum` · `solana` — which token market to analyze. Payment always settles in USDC on Base. |

Output is the service's verdict JSON: `token`, `verdict`, `score`,
`signals` (exactly six), `take`, and `market` (the raw data the verdict
derives from, so callers can re-check the math). Market-structure
analysis only — honeypot simulation and holder concentration are not
checked, and the product says so in every take.

**`token_pre_trade`** — `POST /v1/pre-trade`, **$0.03**: screen a
planned trade before it executes. Required `token_address`; optional
`chain` (default `"base"`), `wallet_address` (adds the wallet leg:
sanctions, age, poisoning), `spender` (with a wallet, adds the
allowance leg), and `mode` (`"full"` default, or `"compact"`).

**`token_batch_verdict`** — `POST /v1/batch-verdict`, **$0.10**:
verdicts for 1–25 Base token addresses in one call (`token_addresses`,
required; duplicates screened once server-side), with the same
`mode` option.

**`token_second_opinion`** — `POST /v1/second-opinion`, **$0.03**:
the standard verdict for one token plus an independent consensus
second opinion, so a caller can see whether two reads agree before
acting on either. Same inputs as `token_verdict` (`address`,
optional `chain`). Added 2026-12-05 (package 0.1.5) when the wrapper
was refreshed to the fleet's current 61-route registry.

## Install

```bash
pip install token-verdict-mcp

# Or from a checkout of this repository:
pip install .
```

Requires Python ≥ 3.10. The server pins the MCP v1 SDK API
(`mcp>=1.2,<2`).

## Configuration

All configuration is the **operator's own environment** — whoever runs
this server supplies their own wallet. No key material ships in this
package, and the package author never sees your key.

| Env var | Required | Purpose |
|---|---|---|
| `AGENT_PRIVATE_KEY` | for paid calls | EVM private key (`0x...`) of a wallet holding USDC on Base. Used locally to sign the x402 EIP-3009 authorization. |
| `AGENT_KEY_FILE` | alternative | Path to a file containing that key. |
| `TOKEN_VERDICT_URL` | no | Service base URL override (default: production). |
| `TOKEN_VERDICT_MAX_AMOUNT_UNITS` | no | Spend guard per verdict call in USDC micro-units (default `20000` = $0.02, the known price). The client refuses to sign anything priced above it. |
| `TOKEN_VERDICT_PRE_TRADE_MAX_AMOUNT_UNITS` | no | Spend guard per pre-trade call (default `30000` = $0.03). |
| `TOKEN_VERDICT_BATCH_MAX_AMOUNT_UNITS` | no | Spend guard per batch-verdict call (default `100000` = $0.10). |
| `TOKEN_VERDICT_SECOND_OPINION_MAX_AMOUNT_UNITS` | no | Spend guard per second-opinion call (default `30000` = $0.03). |

**Without a signer configured the tool never pays.** On a 402 it
returns the parsed challenge as a structured error — `error:
"payment_required"` with the full `accepts` array (scheme, network,
asset, amount, payTo) — so the calling agent can see the price and
decide what to do, or settle the challenge with its own x402 client.

## MCP host configuration

Claude Desktop (`claude_desktop_config.json`) — same shape for other
stdio MCP hosts:

```json
{
  "mcpServers": {
    "token-verdict": {
      "command": "token-verdict-mcp",
      "env": {
        "AGENT_PRIVATE_KEY": "0xYOUR_OWN_WALLET_KEY"
      }
    }
  }
}
```

From a checkout instead of an install:

```json
{
  "mcpServers": {
    "token-verdict": {
      "command": "python",
      "args": ["-m", "token_verdict_mcp"],
      "env": {
        "PYTHONPATH": "/path/to/token-verdict-mcp/src",
        "AGENT_KEY_FILE": "/path/to/your/agent.key"
      }
    }
  }
}
```

Prefer `AGENT_KEY_FILE` over inlining a key in a config file when your
host setup allows it.

## How payment works

The client mirrors the standard x402 v2 flow (the same flow used for
the service's own live cataloging payment):

1. `POST /v1/verdict` unpaid → HTTP 402, challenge base64-encoded in the
   `payment-required` header.
2. Pick the `exact` / `eip155:8453` entry from `accepts`.
3. Build an EIP-3009 `TransferWithAuthorization` (`validAfter: 0`,
   `validBefore: now + maxTimeoutSeconds`, random 32-byte nonce) and
   sign it as EIP-712 typed data against the USDC domain the challenge
   advertises (`extra.name` / `extra.version`).
4. Retry the identical POST with the payload in the `PAYMENT-SIGNATURE`
   header. The service verifies and settles through its facilitator
   (PayAI) server-side; the settlement receipt comes back in the
   `payment-response` header.

## Tests

```bash
pip install -e ".[dev]"
pytest
```

All payments mocked (httpx `MockTransport`, throwaway signer
generated at test time). The 402 fixture is the real challenge captured
from production; the paid-flow test verifies the EIP-712 signature
actually recovers to the signer address.

## Security notes

- Your private key is read from your environment at runtime and used
  only to sign payment authorizations locally. It is never transmitted —
  the x402 payload contains a signature, not a key.
- Each route has its own spend guard, capped at that route's known
  price by default ($0.02 / $0.03 / $0.10 / $0.03).
- Run this with a dedicated agent wallet holding only working funds,
  the same way you would fund any agent.

## Route added in this candidate

`token_verdict_watch` — `POST /v1/verdict-watch`, $0.03: first call stores a baseline, later calls return only what changed plus the current verdict. Default host is the verdictrow.com name.
