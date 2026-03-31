# defi-agent-payments

Autonomous AI agent that monitors DeFi protocols in real-time and executes arbitrage strategies. Pay per data feed via Mainlayer—only pay for what you use.

## Features

- **Autonomous Monitoring**: Continuously scans DeFi protocols for price discrepancies
- **Arbitrage Detection**: Identifies profitable trading opportunities with configurable slippage
- **Pay-Per-Use Data**: Premium real-time price feeds via Mainlayer's metered payment system
- **Dry-Run Mode**: Test strategies without executing live trades
- **Wallet Integration**: Each agent owns its own wallet for autonomous transactions

## Install

```bash
pip install mainlayer
pip install ".[dev]"   # for tests and dev dependencies
```

## Quickstart

```python
import asyncio
from src.agent import DeFiAgent, AgentConfig
from src.data import MainlayerDataClient

config = AgentConfig(
    name="ArbitrageBot",
    mainlayer_api_key="ml_your_key_here",
    poll_interval=5.0,
    max_slippage_percent=0.5,
    dry_run=True,
)

agent = DeFiAgent(config)
asyncio.run(agent.start())
```

## Environment Setup

Create a `.env` file:

```bash
MAINLAYER_API_KEY=ml_your_api_key
AGENT_NAME=MyArbitrageBot
POLL_INTERVAL_SECONDS=5
MAX_SLIPPAGE_PERCENT=0.5
DRY_RUN=true
```

Load with: `python -m dotenv load` or use `python-dotenv`.

## How It Works

1. **Data Feed Access**: Agent uses Mainlayer's metered data client to fetch real-time price feeds from multiple DEXs
2. **Meter-Based Billing**: Each `get_price_feeds()` call is metered—you're billed only for feeds actually used
3. **Opportunity Scanning**: Built-in `ArbStrategy` analyzes price discrepancies across liquidity pools
4. **Execution**: Profitable trades execute automatically (or log in dry-run mode)

## Configuration Reference

| Variable | Description | Default |
|----------|-------------|---------|
| `MAINLAYER_API_KEY` | Your Mainlayer API key | Required |
| `AGENT_NAME` | Unique agent identifier | `ArbitrageBot` |
| `poll_interval` | Seconds between ticks | `5` |
| `max_slippage_percent` | Max acceptable slippage % | `0.5` |
| `dry_run` | Simulate without executing | `true` |
| `transaction_provider` | RPC endpoint or provider | Uses public RPCs |

## Example: Setting Custom Parameters

```python
from src.strategy import ArbStrategy

config = AgentConfig(
    mainlayer_api_key="ml_...",
    poll_interval=10,
    max_slippage_percent=1.0,
    dry_run=False,  # Live execution
)

strategy = ArbStrategy(
    min_profit_percent=0.2,  # Only consider >0.2% profit opportunities
    max_position_size=100,    # Max 100 USD per trade
)
```

## Testing

```bash
pytest tests/ -v
pytest tests/ -k "arbitrage" --async
```

## Production Considerations

- Monitor Mainlayer balance and set spending limits
- Start in dry-run mode to validate strategy
- Use dedicated wallet with limited funds for initial testing
- Configure alerts for failed transactions
- Monitor data feed costs via Mainlayer dashboard

📚 [Mainlayer Docs](https://docs.mainlayer.fr) | [Examples](./examples)
