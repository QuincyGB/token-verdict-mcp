"""MCP server (stdio) exposing Token Verdict as five tools.

Run it with an MCP host (Claude Desktop, Cursor, any MCP client):

    token-verdict-mcp            # after pip install
    python -m token_verdict_mcp  # from a checkout

Configuration is entirely from the environment of whoever runs it:

    AGENT_PRIVATE_KEY   EVM private key (0x...) of YOUR wallet holding
                        USDC on Base — used to pay the $0.02/call x402
                        charge automatically. Never shared with the tool
                        author; the key stays on your machine.
    AGENT_KEY_FILE      Alternative: path to a file containing the key.
    TOKEN_VERDICT_URL   Override the service base URL
                        (default: production).
    TOKEN_VERDICT_MAX_AMOUNT_UNITS
                        Spend guard per /v1/verdict call, in USDC
                        micro-units (default 20000 = $0.02).
    TOKEN_VERDICT_PRE_TRADE_MAX_AMOUNT_UNITS
                        Spend guard per /v1/pre-trade call (default
                        30000 = $0.03).
    TOKEN_VERDICT_BATCH_MAX_AMOUNT_UNITS
                        Spend guard per /v1/batch-verdict call
                        (default 100000 = $0.10).
    TOKEN_VERDICT_SECOND_OPINION_MAX_AMOUNT_UNITS
                        Spend guard per /v1/second-opinion call
                        (default 30000 = $0.03).

With no signer configured the tool never pays: it returns the parsed
402 challenge as a structured error so the calling agent can see the
price, asset, network and payTo and decide what to do.
"""

from __future__ import annotations

import os
from typing import Any, Literal

from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations

from .client import (
    DEFAULT_BASE_URL,
    DEFAULT_BATCH_MAX_AMOUNT_UNITS,
    DEFAULT_MAX_AMOUNT_UNITS,
    DEFAULT_PRE_TRADE_MAX_AMOUNT_UNITS,
    DEFAULT_SECOND_OPINION_MAX_AMOUNT_UNITS,
    DEFAULT_VERDICT_WATCH_MAX_AMOUNT_UNITS,
    PaymentRequiredError,
    TokenVerdictClient,
    TokenVerdictError,
    load_account_from_env,
)

mcp = FastMCP("token-verdict")

_CHAINS = ("base", "ethereum", "solana")


def build_client(env: dict | None = None) -> TokenVerdictClient:
    env = os.environ if env is None else env
    def _guard(name: str, default: int) -> int:
        raw = (env.get(name) or "").strip()
        return int(raw) if raw else default

    return TokenVerdictClient(
        base_url=(env.get("TOKEN_VERDICT_URL") or DEFAULT_BASE_URL),
        account=load_account_from_env(env),
        max_amount_units=_guard("TOKEN_VERDICT_MAX_AMOUNT_UNITS", DEFAULT_MAX_AMOUNT_UNITS),
        pre_trade_max_amount_units=_guard(
            "TOKEN_VERDICT_PRE_TRADE_MAX_AMOUNT_UNITS", DEFAULT_PRE_TRADE_MAX_AMOUNT_UNITS
        ),
        batch_max_amount_units=_guard(
            "TOKEN_VERDICT_BATCH_MAX_AMOUNT_UNITS", DEFAULT_BATCH_MAX_AMOUNT_UNITS
        ),
        second_opinion_max_amount_units=_guard(
            "TOKEN_VERDICT_SECOND_OPINION_MAX_AMOUNT_UNITS",
            DEFAULT_SECOND_OPINION_MAX_AMOUNT_UNITS,
    DEFAULT_VERDICT_WATCH_MAX_AMOUNT_UNITS,
        ),
        verdict_watch_max_amount_units=_guard(
            "TOKEN_VERDICT_VERDICT_WATCH_MAX_AMOUNT_UNITS",
            DEFAULT_VERDICT_WATCH_MAX_AMOUNT_UNITS,
        ),
    )


def run_verdict(
    address: str, chain: str = "base", client: TokenVerdictClient | None = None
) -> dict[str, Any]:
    """The tool's logic, kept transport-free so tests can drive it with a
    mock HTTP client. Returns the verdict JSON, or a structured error
    dict (payment_required / invalid_chain / upstream_error)."""
    if chain not in _CHAINS:
        return {
            "error": "invalid_chain",
            "detail": f"chain must be one of {_CHAINS}, got {chain!r}",
        }
    client = client or build_client()
    try:
        return client.get_verdict(address, chain)
    except PaymentRequiredError as exc:
        return exc.structured_error()
    except TokenVerdictError as exc:
        return {
            "error": "upstream_error",
            "status": exc.status,
            "detail": exc.detail,
        }


def _structured(call) -> dict[str, Any]:
    try:
        return call()
    except PaymentRequiredError as exc:
        return exc.structured_error()
    except TokenVerdictError as exc:
        return {"error": "upstream_error", "status": exc.status, "detail": exc.detail}


def run_pre_trade(
    token_address: str,
    chain: str = "base",
    wallet_address: str | None = None,
    spender: str | None = None,
    mode: str = "full",
    client: TokenVerdictClient | None = None,
) -> dict[str, Any]:
    """Transport-free logic for the token_pre_trade tool."""
    if chain not in _CHAINS:
        return {"error": "invalid_chain", "detail": f"chain must be one of {_CHAINS}, got {chain!r}"}
    if mode not in ("full", "compact"):
        return {"error": "invalid_mode", "detail": f"mode must be 'full' or 'compact', got {mode!r}"}
    client = client or build_client()
    return _structured(lambda: client.get_pre_trade(token_address, chain, wallet_address, spender, mode))


def run_second_opinion(
    address: str, chain: str = "base", client: TokenVerdictClient | None = None
) -> dict[str, Any]:
    """Transport-free logic for the token_second_opinion tool."""
    if chain not in _CHAINS:
        return {
            "error": "invalid_chain",
            "detail": f"chain must be one of {_CHAINS}, got {chain!r}",
        }
    client = client or build_client()
    return _structured(lambda: client.get_second_opinion(address, chain))


def run_batch_verdict(
    token_addresses: list[str],
    mode: str = "full",
    client: TokenVerdictClient | None = None,
) -> dict[str, Any]:
    """Transport-free logic for the token_batch_verdict tool."""
    if not token_addresses or len(token_addresses) > 25:
        return {"error": "invalid_batch", "detail": "token_addresses must contain 1-25 addresses"}
    if mode not in ("full", "compact"):
        return {"error": "invalid_mode", "detail": f"mode must be 'full' or 'compact', got {mode!r}"}
    client = client or build_client()
    return _structured(lambda: client.get_batch_verdict(token_addresses, mode))


# Annotations (all four hints, set to match the handler's real
# behaviour): the verdict is a pure read — computed from live market
# data, nothing is written or mutated server-side — so readOnly and,
# judged by server-side effect, idempotent hold; a repeat call simply
# re-derives the verdict (it does settle its own $0.02 x402 charge per
# call, a payment, not a state change). openWorld: the tool reaches
# the external Token Verdict API over the public internet.
@mcp.tool(
    annotations=ToolAnnotations(
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=True,
    )
)
def token_verdict(
    address: str, chain: Literal["base", "ethereum", "solana"] = "base"
) -> dict[str, Any]:
    """Get a risk verdict for a token before buying, swapping, or routing funds into it.

    Calls Token Verdict (POST /v1/verdict, $0.02 USDC on Base via x402).
    Returns verdict (SOLID / CAUTION / DANGER), a 0-100 risk score, six
    weighted market-structure signals (liquidity depth, volume churn,
    sell pressure, price action, trader breadth, pair age), a written
    analyst take, and the raw market data the verdict derives from.

    Args:
        address: Token contract address (0x...).
        chain: Chain label — "base" (default), "ethereum", or "solana".
    """
    return run_verdict(address, chain)


@mcp.tool(
    annotations=ToolAnnotations(
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=True,
    )
)
def token_pre_trade(
    token_address: str,
    chain: Literal["base", "ethereum", "solana"] = "base",
    wallet_address: str | None = None,
    spender: str | None = None,
    mode: Literal["full", "compact"] = "full",
) -> dict[str, Any]:
    """Screen a planned trade before it executes: token + wallet + allowance legs in one call.

    Calls Token Verdict (POST /v1/pre-trade, $0.03 USDC on Base via x402).
    Combines the token risk verdict with, when a wallet is supplied,
    wallet checks (sanctions, age, poisoning) and, when a spender is
    also supplied, the allowance leg. Returns one decision plus the
    per-leg detail (or, in compact mode, the decision, the worst leg,
    and one summary per leg).

    Args:
        token_address: Token contract address (0x...) the trade would buy or receive.
        chain: Chain of the token leg — "base" (default), "ethereum", or "solana" (wallet legs are Base-only).
        wallet_address: Optional Base wallet to check.
        spender: Optional spender contract; with wallet_address adds the allowance leg.
        mode: "full" (default) or "compact".
    """
    return run_pre_trade(token_address, chain, wallet_address, spender, mode)


@mcp.tool(
    annotations=ToolAnnotations(
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=True,
    )
)
def token_batch_verdict(
    token_addresses: list[str],
    mode: Literal["full", "compact"] = "full",
) -> dict[str, Any]:
    """Get risk verdicts for up to 25 Base tokens in one call.

    Calls Token Verdict (POST /v1/batch-verdict, $0.10 USDC on Base via
    x402). Duplicates are screened once server-side. Full mode returns
    every per-token verdict in full; compact mode returns per-token
    address, symbol, verdict and score plus the summary counts.

    Args:
        token_addresses: 1-25 Base token contract addresses (0x...).
        mode: "full" (default) or "compact".
    """
    return run_batch_verdict(token_addresses, mode)


@mcp.tool(
    annotations=ToolAnnotations(
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=True,
    )
)
def token_second_opinion(
    address: str, chain: Literal["base", "ethereum", "solana"] = "base"
) -> dict[str, Any]:
    """Get a second opinion on a token verdict: standard verdict plus consensus view.

    Calls Token Verdict (POST /v1/second-opinion, $0.03 USDC on Base via
    x402). Returns the standard verdict together with an independent
    consensus second opinion, so a caller can see whether two reads of
    the same token agree before acting on either.

    Args:
        address: Token contract address (0x...).
        chain: Chain label — "base" (default), "ethereum", or "solana".
    """
    return run_second_opinion(address, chain)


def run_verdict_watch(address: str, chain: str = "base", client: TokenVerdictClient | None = None) -> dict[str, Any]:
    """Transport-free logic for the token_verdict_watch tool."""
    if chain not in _CHAINS:
        return {"error": "invalid_chain", "detail": f"chain must be one of {_CHAINS}, got {chain!r}"}
    client = client or build_client()
    return _structured(lambda: client.get_verdict_watch(address, chain))


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=False, idempotentHint=False, openWorldHint=True))
def token_verdict_watch(address: str, chain: Literal["base", "ethereum", "solana"] = "base") -> dict[str, Any]:
    """Watch one token's verdict (POST /v1/verdict-watch, $0.03 USDC on Base via x402).

    The first call stores the current verdict as the baseline; later calls
    return only what changed, plus the full current verdict.
    """
    return run_verdict_watch(address, chain)


def main() -> None:
    mcp.run()  # stdio transport


if __name__ == "__main__":
    main()
