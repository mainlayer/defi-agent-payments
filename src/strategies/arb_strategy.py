"""
Arbitrage strategy: find price discrepancies across DEX pools.
"""
from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Any

logger = logging.getLogger(__name__)


@dataclass
class Opportunity:
    token_pair: str
    buy_pool: str
    sell_pool: str
    spread: float
    estimated_profit_usd: float


@dataclass
class ExecutionResult:
    success: bool
    opportunity: Opportunity
    profit_usd: float
    tx_hash: str | None = None
    error: str | None = None


class ArbStrategy:
    """
    Identifies arbitrage opportunities from premium price feed data
    delivered via Mainlayer.
    """

    MIN_SPREAD = 0.002  # 0.2%

    def __init__(self, max_slippage: float = 0.005, dry_run: bool = False) -> None:
        self.max_slippage = max_slippage
        self.dry_run = dry_run

    def find_opportunities(self, feeds: list[dict[str, Any]]) -> list[Opportunity]:
        """Scan price feeds and return actionable arbitrage opportunities."""
        opportunities: list[Opportunity] = []
        seen: dict[str, dict[str, float]] = {}

        for feed in feeds:
            pair = feed.get("pair", "")
            pool = feed.get("pool", "")
            price = float(feed.get("price", 0))

            if pair not in seen:
                seen[pair] = {}
            seen[pair][pool] = price

        for pair, pool_prices in seen.items():
            if len(pool_prices) < 2:
                continue
            pools = list(pool_prices.items())
            for i in range(len(pools)):
                for j in range(i + 1, len(pools)):
                    low_pool, low_price = pools[i]
                    high_pool, high_price = pools[j]
                    if low_price > high_price:
                        low_pool, low_price, high_pool, high_price = (
                            high_pool, high_price, low_pool, low_price
                        )
                    spread = (high_price - low_price) / low_price
                    if spread >= self.MIN_SPREAD:
                        estimated = (spread - self.max_slippage) * 1000  # notional $1k
                        opportunities.append(
                            Opportunity(
                                token_pair=pair,
                                buy_pool=low_pool,
                                sell_pool=high_pool,
                                spread=spread,
                                estimated_profit_usd=max(0.0, estimated),
                            )
                        )

        opportunities.sort(key=lambda o: o.estimated_profit_usd, reverse=True)
        return opportunities

    async def execute(self, opp: Opportunity) -> ExecutionResult:
        """Execute an arbitrage trade (or simulate in dry-run mode)."""
        if self.dry_run:
            logger.info("[DRY RUN] Would arb %s spread=%.3f%%", opp.token_pair, opp.spread * 100)
            return ExecutionResult(success=True, opportunity=opp, profit_usd=opp.estimated_profit_usd)

        # Production: submit transaction via your preferred provider
        logger.warning("Live execution not implemented — integrate your tx provider here")
        return ExecutionResult(
            success=False,
            opportunity=opp,
            profit_usd=0.0,
            error="Live execution not configured",
        )
