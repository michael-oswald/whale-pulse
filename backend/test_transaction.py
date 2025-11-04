"""
Script to test processing a single transaction
Useful for testing and demonstration
"""
import asyncio
import sys
from temporalio.client import Client
from src.workflows.whale_monitor import ProcessSingleTransactionWorkflow
from src.utils.config import Config


async def main(tx_hash: str):
    """
    Process a single transaction for testing

    Args:
        tx_hash: Transaction hash to process
    """
    print("🧪 Whale Pulse - Test Single Transaction")
    print("=" * 50)
    print(f"Transaction: {tx_hash}\n")

    # Connect to Temporal
    print("🔌 Connecting to Temporal...")
    client = await Client.connect(
        Config.TEMPORAL_ADDRESS,
        namespace=Config.TEMPORAL_NAMESPACE,
    )
    print("✅ Connected\n")

    # Start workflow
    print("🔄 Processing transaction...")
    try:
        result = await client.execute_workflow(
            ProcessSingleTransactionWorkflow.run,
            tx_hash,
            id=f"test-tx-{tx_hash[:10]}",
            task_queue=Config.TEMPORAL_TASK_QUEUE,
        )

        print("\n" + "=" * 50)
        print("📊 RESULT")
        print("=" * 50)
        print(f"Status: {result.get('status')}")
        print(f"Message: {result.get('message')}")

        if result.get('status') == 'success':
            print(f"\n🎯 Classification: {result.get('classification')}")
            print(f"📈 Trading Signal: {result.get('trading_signal')}")
            print(f"\n📝 Summary:")
            print(f"   {result.get('summary')}")

    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure Temporal server is running")
        print("2. Make sure the worker is running")
        print("3. Check if the transaction hash is valid")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python test_transaction.py <tx_hash>")
        print("\nExample:")
        print("  python test_transaction.py 0x1234567890abcdef...")
        sys.exit(1)

    tx_hash = sys.argv[1]
    asyncio.run(main(tx_hash))
