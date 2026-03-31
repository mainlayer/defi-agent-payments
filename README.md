# defi-agent-payments
![CI](https://github.com/mainlayer/defi-agent-payments/actions/workflows/ci.yml/badge.svg) ![License](https://img.shields.io/badge/license-MIT-blue)

AI agent that monitors DeFi protocols and executes arbitrage strategies, paying for premium real-time data via Mainlayer payments.

## Install

```bash
pip install mainlayer
pip install ".[dev]"   # for tests
```

## Quickstart

```python
import asyncio
from src.agent import DeFiAgent, AgentConfig

config = AgentConfig(
    mainlayer_api_key="ml_your_key_here",
    poll_interval=5.0,
    dry_run=True,
)
agent = DeFiAgent(config)
asyncio.run(agent.start())
```

Set `dry_run=False` and configure your transaction provider to enable live execution.

## How it works

1. The agent calls `MainlayerDataClient.get_price_feeds()` on each tick
2. Each data call is metered via Mainlayer — you pay only for what you use
3. `ArbStrategy` scans the feeds for price discrepancies and ranks opportunities
4. Profitable opportunities are executed (or logged in dry-run mode)

## Configuration

| Variable | Description |
|----------|-------------|
| `MAINLAYER_API_KEY` | Your Mainlayer API key |
| `poll_interval` | Seconds between strategy ticks (default: 5) |
| `max_slippage` | Maximum acceptable slippage (default: 0.5%) |
| `dry_run` | Simulate without executing trades |

📚 [mainlayer.fr](https://mainlayer.fr)
