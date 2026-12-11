"""2026-12-11 route prune: /v1/second-opinion is no longer sold."""
import asyncio, os
from token_verdict_mcp import client
from token_verdict_mcp.schemas import ROUTE_SCHEMAS
from token_verdict_mcp.server import build_client, mcp

def test_four_routes_only(monkeypatch):
    for k in list(os.environ):
        if k.lower().endswith("_proxy"): monkeypatch.delenv(k)
    assert set(ROUTE_SCHEMAS) == {"/v1/verdict", "/v1/pre-trade", "/v1/batch-verdict", "/v1/verdict-watch"}
    assert {t.name for t in asyncio.run(mcp.list_tools())} == {
        "token_verdict", "token_pre_trade", "token_batch_verdict", "token_verdict_watch"}
    assert not hasattr(client, "SECOND_OPINION_PATH")
    assert build_client({}).verdict_watch_max_amount_units == 30_000
