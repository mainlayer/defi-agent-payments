"""Tests for DeFi agent — Mainlayer SDK is mocked."""
from __future__ import annotations

import sys
import os
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))


@pytest.fixture
def mock_feeds():
    return [
        {"pair": "ETH/USD", "pool": "pool-a", "price": "2000.00"},
        {"pair": "ETH/USD", "pool": "pool-b", "price": "2010.00"},
        {"pair": "BTC/USD", "pool": "pool-a", "price": "60000.00"},
    ]


def test_arb_strategy_finds_opportunities(mock_feeds):
    from strategies.arb_strategy import ArbStrategy

    strategy = ArbStrategy(max_slippage=0.001, dry_run=True)
    opps = strategy.find_opportunities(mock_feeds)
    assert len(opps) >= 1
    eth_opp = next((o for o in opps if o.token_pair == "ETH/USD"), None)
    assert eth_opp is not None
    assert eth_opp.spread == pytest.approx(0.005, rel=0.01)


def test_arb_strategy_no_opportunities():
    from strategies.arb_strategy import ArbStrategy

    feeds = [{"pair": "ETH/USD", "pool": "pool-a", "price": "2000.00"}]
    strategy = ArbStrategy()
    opps = strategy.find_opportunities(feeds)
    assert opps == []


@pytest.mark.asyncio
async def test_arb_execute_dry_run(mock_feeds):
    from strategies.arb_strategy import ArbStrategy

    strategy = ArbStrategy(dry_run=True)
    opps = strategy.find_opportunities(mock_feeds)
    assert opps
    result = await strategy.execute(opps[0])
    assert result.success is True


@pytest.mark.asyncio
async def test_agent_status():
    from agent import DeFiAgent, AgentConfig

    config = AgentConfig(mainlayer_api_key="test-key", dry_run=True)

    with patch("agent.MainlayerDataClient") as MockClient:
        mock_instance = MagicMock()
        mock_instance.get_price_feeds = AsyncMock(return_value=[])
        MockClient.return_value = mock_instance

        agent = DeFiAgent(config)
        status = agent.status()
        assert status["running"] is False
        assert status["dry_run"] is True
