"""
Temporal worker for Whale Pulse
"""
import asyncio
from temporalio.client import Client
from temporalio.worker import Worker

from .workflows.whale_monitor import WhaleMonitorWorkflow, ProcessSingleTransactionWorkflow
from .activities.blockchain_monitor import (
    fetch_large_transactions,
    get_transaction_details,
)
from .activities.enrichment import enrich_transaction
from .activities.ai_analysis import analyze_with_ai
from .activities.storage import store_alert, check_transaction_exists
from .utils.config import Config
from .database.schema import initialize_database


async def main():
    """
    Main worker function
    """
    print("🚀 Starting Whale Pulse Worker...")

    # Initialize database
    print(f"📊 Initializing database at {Config.DATABASE_PATH}...")
    await initialize_database(Config.DATABASE_PATH)

    # Connect to Temporal server
    print(f"🔌 Connecting to Temporal at {Config.TEMPORAL_ADDRESS}...")
    client = await Client.connect(
        Config.TEMPORAL_ADDRESS,
        namespace=Config.TEMPORAL_NAMESPACE,
    )
    print("✅ Connected to Temporal")

    # Create worker
    worker = Worker(
        client,
        task_queue=Config.TEMPORAL_TASK_QUEUE,
        workflows=[WhaleMonitorWorkflow, ProcessSingleTransactionWorkflow],
        activities=[
            fetch_large_transactions,
            get_transaction_details,
            enrich_transaction,
            analyze_with_ai,
            store_alert,
            check_transaction_exists,
        ],
    )

    print(f"👷 Worker started on task queue: {Config.TEMPORAL_TASK_QUEUE}")
    print("🐋 Whale Pulse is ready to monitor blockchain!")
    print("\nPress Ctrl+C to stop\n")

    # Run the worker
    await worker.run()


if __name__ == "__main__":
    asyncio.run(main())
