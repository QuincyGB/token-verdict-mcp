"""Tests for the pre-trade and batch-verdict routes added 2026-11-19.

Same discipline as test_client.py: ALL payments mocked via httpx
MockTransport, throwaway signer, no network, no spend. The 402 fixture
is the real verdict challenge; its $0.02 amount sits under both new
routes' guards, which is fine for exercising the flow — the guard test
uses the batch guard (200000) against a forged 250000 challenge.
"""

from __future__ import annotations

import base64
import json
from pathlib import Path

import httpx
import pytest
from eth_account import Account

from token_verdict_mcp.client import PaymentRequiredError, TokenVerdictClient
from token_verdict_mcp.schemas import BATCH_VERDICT_INPUT_SCHEMA, PRE_TRADE_INPUT_SCHEMA
from token_verdict_mcp.server import run_batch_verdict, run_pre_trade

FIXTURES = Path(__file__).parent / "fixtures"
CHALLENGE = json.loads((FIXTURES / "payment_required.json").read_text())
TOKEN = "0x2821d96B5FC81aEC3763340b375a846a89A3Ec1b"
WALLET = "0x097f9685D1e0752bF8B02d61E5Ce9be7eA0FBA7F"


def _req(url="https://example.test/v1/verdict"):
    return httpx.Request("POST", url)


def challenge_response(challenge=None):
    challenge = CHALLENGE if challenge is None else challenge
    header = base64.b64encode(json.dumps(challenge).encode()).decode()
    return httpx.Response(402, headers={"payment-required": header}, json={}, request=_req())


class Recorder:
    def __init__(self, responses):
        self.responses = list(responses)
        self.requests = []

    def __call__(self, request):
        self.requests.append(request)
        return self.responses.pop(0)


def mock_client(recorder, **kwargs):
    http = httpx.Client(transport=httpx.MockTransport(recorder))
    return TokenVerdictClient(base_url="https://example.test", http=http, **kwargs)


def test_input_schemas_match_service_contract():
    assert PRE_TRADE_INPUT_SCHEMA["required"] == ["token_address"]
    assert set(PRE_TRADE_INPUT_SCHEMA["properties"]) == {
        "token_address", "chain", "wallet_address", "spender", "mode",
    }
    assert BATCH_VERDICT_INPUT_SCHEMA["required"] == ["token_addresses"]
    assert BATCH_VERDICT_INPUT_SCHEMA["properties"]["token_addresses"]["maxItems"] == 25


def test_pre_trade_no_signer_returns_challenge_and_never_retries():
    recorder = Recorder([challenge_response()])
    result = run_pre_trade(TOKEN, wallet_address=WALLET, client=mock_client(recorder, account=None))
    assert result["error"] == "payment_required"
    assert len(recorder.requests) == 1
    body = json.loads(recorder.requests[0].content)
    assert body["token_address"] == TOKEN and body["wallet_address"] == WALLET
    assert str(recorder.requests[0].url).endswith("/v1/pre-trade")


def test_batch_paid_flow_signs_and_retries():
    account = Account.create()
    ok = httpx.Response(200, json={"results": [], "summary": {}}, request=_req())
    recorder = Recorder([challenge_response(), ok])
    client = mock_client(recorder, account=account)
    result = client.get_batch_verdict([TOKEN, TOKEN])
    assert result == {"results": [], "summary": {}}
    assert len(recorder.requests) == 2
    assert "PAYMENT-SIGNATURE" in recorder.requests[1].headers
    assert str(recorder.requests[0].url).endswith("/v1/batch-verdict")


def test_batch_guard_refuses_overpriced_challenge():
    forged = json.loads(json.dumps(CHALLENGE))
    forged["accepts"][0]["amount"] = "250000"  # $0.25 > $0.20 batch guard
    recorder = Recorder([challenge_response(forged)])
    client = mock_client(recorder, account=Account.create())
    with pytest.raises(PaymentRequiredError) as excinfo:
        client.get_batch_verdict([TOKEN])
    assert "exceeds spend guard" in excinfo.value.reason
    assert len(recorder.requests) == 1


def test_run_batch_verdict_validates_size():
    assert run_batch_verdict([])["error"] == "invalid_batch"
    assert run_batch_verdict([TOKEN] * 26)["error"] == "invalid_batch"


def test_run_pre_trade_happy_path_via_fake_client():
    class FakeClient:
        def get_pre_trade(self, token_address, chain="base", wallet_address=None, spender=None, mode="full"):
            return {"decision": "PROCEED", "token_address": token_address}

    result = run_pre_trade(TOKEN, client=FakeClient())
    assert result["decision"] == "PROCEED"
