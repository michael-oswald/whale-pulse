"""
Script to start and schedule the Whale Monitor workflow
"""
import asyncio
from temporalio.client import Client
from src.workflows.whale_monitor import WhaleMonitorWorkflow
from src.utils.config import Config


async def main():
    """
    Start the whale monitoring workflow with scheduling
    """
    print("🐋 Whale Pulse - Starting Workflow Scheduler")
    print("=" * 50)

    # Connect to Temporal
    print(f"🔌 Connecting to Temporal at {Config.TEMPORAL_ADDRESS}...")
    client = await Client.connect(
        Config.TEMPORAL_ADDRESS,
        namespace=Config.TEMPORAL_NAMESPACE,
    )
    print("✅ Connected to Temporal")

    # Start workflow with cron schedule
    workflow_id = "whale-monitor-scheduled"

    print(f"\n📅 Starting scheduled workflow:")
    print(f"   Workflow ID: {workflow_id}")
    print(f"   Schedule: Every {Config.POLL_INTERVAL_MINUTES} minutes")
    print(f"   Task Queue: {Config.TEMPORAL_TASK_QUEUE}")

    try:
        handle = await client.start_workflow(
            WhaleMonitorWorkflow.run,
            id=workflow_id,
            task_queue=Config.TEMPORAL_TASK_QUEUE,
            # Run every N minutes
            cron_schedule=f"*/{Config.POLL_INTERVAL_MINUTES} * * * *",
        )

        print(f"\n✅ Workflow started successfully!")
        print(f"   Workflow ID: {handle.id}")
        print(f"\n🔍 Monitor at: http://localhost:8233")
        print(f"   Namespace: {Config.TEMPORAL_NAMESPACE}")
        print(f"   Workflow ID: {workflow_id}")
        print("\n💡 The workflow will run automatically on schedule.")
        print("   Press Ctrl+C to stop this script (workflow will continue).")

        # Keep script running to show status
        while True:
            await asyncio.sleep(60)

    except KeyboardInterrupt:
        print("\n\n👋 Workflow continues running in the background")
        print("   To stop it, use the Temporal Web UI")
    except Exception as e:
        print(f"\n❌ Error starting workflow: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure Temporal server is running: temporal server start-dev")
        print("2. Make sure the worker is running: python -m src.worker")
        print("3. Check your .env file has correct configuration")


if __name__ == "__main__":
    asyncio.run(main())
