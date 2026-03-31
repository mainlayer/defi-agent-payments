"""
DeFi agent with Mainlayer-powered premium data feeds.
"""
from __future__ import annotations

import asyncio
import logging
import os
from dataclasses import dataclass, field
from typing import Any

from mainlayer_data import MainlayerDataClient
from strategies.arb_strategy import ArbStrategy

logger = logging.getLogger(__name__)


@dataclass
class AgentConfig:
    mainlayer_api_key: str = field(default_factory=lambda: os.environ["MAINLAYER_API_KEY"])
    poll_interval: float = 5.0
    max_slippage: float = 0.005
    dry_run: bool = False


class DeFiAgent:
    """
    AI agent that monitors DeFi protocols and executes strategies.
    Premium price feeds are sourced via Mainlayer payments.
    """

    def __init__(self, config: AgentConfig | None = None) -> None:
        self.config = config or AgentConfig()
        self.data_client = MainlayerDataClient(api_key=self.config.mainlayer_api_key)
        self.strategy = ArbStrategy(
            max_slippage=self.config.max_slippage,
            dry_run=self.config.dry_run,
        )
        self._running = False

    async def start(self) -> None:
        """Start the agent event loop."""
        self._running = True
        logger.info("DeFi agent started (dry_run=%s)", self.config.dry_run)
        while self._running:
            try:
                await self._tick()
            except Exception as exc:  # noqa: BLE001
                logger.error("Tick error: %s", exc)
            await asyncio.sleep(self.config.poll_interval)

    async def stop(self) -> None:
        self._running = False
        logger.info("DeFi agent stopped")

    async def _tick(self) -> None:
        feeds = await self.data_client.get_price_feeds()
        opportunities = self.strategy.find_opportunities(feeds)
        for opp in opportunities:
            result = await self.strategy.execute(opp)
            logger.info("Opportunity result: %s", result)

    def status(self) -> dict[str, Any]:
        return {
            "running": self._running,
            "dry_run": self.config.dry_run,
            "poll_interval": self.config.poll_interval,
        }
