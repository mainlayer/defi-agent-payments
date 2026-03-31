"""
Quick-start: run the DeFi agent with a 10-second demo loop.

    export MAINLAYER_API_KEY=ml_...
    python examples/basic_agent.py
"""
import asyncio
import logging
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from agent import DeFiAgent, AgentConfig

logging.basicConfig(level=logging.INFO)


async def main() -> None:
    config = AgentConfig(
        mainlayer_api_key=os.environ.get("MAINLAYER_API_KEY", "demo-key"),
        poll_interval=2.0,
        dry_run=True,
    )
    agent = DeFiAgent(config)

    # Run for 10 seconds then stop
    task = asyncio.create_task(agent.start())
    await asyncio.sleep(10)
    await agent.stop()
    task.cancel()

    print("Agent status:", agent.status())


if __name__ == "__main__":
    asyncio.run(main())
