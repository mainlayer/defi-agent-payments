"""
Mainlayer-powered premium price feed client.

Each call to `get_price_feeds()` is metered via Mainlayer payments,
giving access to low-latency, high-fidelity market data.
"""
from __future__ import annotations

import httpx
import logging
from typing import Any

logger = logging.getLogger(__name__)

MAINLAYER_BASE_URL = "https://api.mainlayer.fr/v1"


class MainlayerDataClient:
    """
    Fetch premium price feeds billed via Mainlayer.

    Mainlayer handles metering, billing, and access control —
    you only pay for the data you consume.
    """

    def __init__(self, api_key: str, base_url: str = MAINLAYER_BASE_URL) -> None:
        self.api_key = api_key
        self.base_url = base_url
        self._http = httpx.AsyncClient(
            headers={"Authorization": f"Bearer {api_key}"},
            timeout=10.0,
        )

    async def get_price_feeds(
        self,
        pairs: list[str] | None = None,
        pools: list[str] | None = None,
    ) -> list[dict[str, Any]]:
        """
        Retrieve real-time price feeds across DEX pools.

        Each successful response is metered by Mainlayer.
        """
        params: dict[str, Any] = {}
        if pairs:
            params["pairs"] = ",".join(pairs)
        if pools:
            params["pools"] = ",".join(pools)

        response = await self._http.get(
            f"{self.base_url}/data/price-feeds",
            params=params,
        )
        response.raise_for_status()
        data = response.json()
        logger.debug("Received %d price feed entries", len(data.get("feeds", [])))
        return data.get("feeds", [])

    async def get_liquidity(self, pool: str) -> dict[str, Any]:
        """Get current liquidity depth for a pool."""
        response = await self._http.get(
            f"{self.base_url}/data/liquidity",
            params={"pool": pool},
        )
        response.raise_for_status()
        return response.json()

    async def close(self) -> None:
        await self._http.aclose()

    async def __aenter__(self) -> "MainlayerDataClient":
        return self

    async def __aexit__(self, *_: Any) -> None:
        await self.close()
