"""
Whale monitoring workflow for Whale Pulse
"""
from temporalio import workflow
from datetime import timedelta
from typing import List

# Import activity types
with workflow.unsafe.imports_passed_through():
    from ..activities.blockchain_monitor import (
        fetch_large_transactions,
        get_transaction_details,
    )
    from ..activities.enrichment import enrich_transaction
    from ..activities.ai_analysis import analyze_with_ai
    from ..activities.storage import store_alert, check_transaction_exists


@workflow.defn
class WhaleMonitorWorkflow:
    """
    Main workflow for monitoring and analyzing whale transactions

    Runs on schedule to:
    1. Fetch large transactions from blockchain
    2. Enrich with labels and context
    3. Analyze with AI
    4. Store alerts in database
    """

    @workflow.run
    async def run(self) -> dict:
        """
        Execute the whale monitoring workflow

        Returns:
            Summary of execution
        """
        workflow.logger.info("🐋 Starting Whale Monitor Workflow")

        try:
            # Activity 1: Fetch large transactions
            workflow.logger.info("Step 1: Fetching large transactions...")
            tx_hashes = await workflow.execute_activity(
                fetch_large_transactions,
                start_to_close_timeout=timedelta(minutes=2),
                retry_policy=workflow.RetryPolicy(
                    maximum_attempts=3,
                    initial_interval=timedelta(seconds=1),
                    backoff_coefficient=2.0,
                ),
            )

            workflow.logger.info(f"Found {len(tx_hashes)} transactions to process")

            processed = 0
            skipped = 0
            errors = 0

            # Process each transaction
            for tx_hash in tx_hashes:
                try:
                    # Check if already processed
                    exists = await workflow.execute_activity(
                        check_transaction_exists,
                        tx_hash,
                        start_to_close_timeout=timedelta(seconds=10),
                    )

                    if exists:
                        workflow.logger.info(
                            f"⏭️  Transaction {tx_hash[:10]}... already processed"
                        )
                        skipped += 1
                        continue

                    # Activity 2: Get transaction details
                    workflow.logger.info(f"Processing {tx_hash[:10]}...")
                    transaction = await workflow.execute_activity(
                        get_transaction_details,
                        tx_hash,
                        start_to_close_timeout=timedelta(seconds=30),
                        retry_policy=workflow.RetryPolicy(
                            maximum_attempts=3,
                            initial_interval=timedelta(seconds=2),
                        ),
                    )

                    if not transaction:
                        workflow.logger.warning(
                            f"Could not fetch details for {tx_hash}"
                        )
                        errors += 1
                        continue

                    # Activity 3: Enrich transaction
                    enriched = await workflow.execute_activity(
                        enrich_transaction,
                        transaction,
                        start_to_close_timeout=timedelta(seconds=30),
                    )

                    # Activity 4: AI Analysis
                    analysis = await workflow.execute_activity(
                        analyze_with_ai,
                        enriched,
                        start_to_close_timeout=timedelta(seconds=30),
                        retry_policy=workflow.RetryPolicy(
                            maximum_attempts=2,
                            initial_interval=timedelta(seconds=1),
                        ),
                    )

                    # Activity 5: Store alert
                    stored = await workflow.execute_activity(
                        store_alert,
                        enriched,
                        analysis,
                        start_to_close_timeout=timedelta(seconds=10),
                    )

                    if stored:
                        processed += 1
                        workflow.logger.info(
                            f"✅ Processed {tx_hash[:10]}: {analysis.trading_signal}"
                        )
                    else:
                        errors += 1

                except Exception as e:
                    workflow.logger.error(
                        f"❌ Error processing transaction {tx_hash}: {e}"
                    )
                    errors += 1
                    continue

            # Return summary
            summary = {
                "total_found": len(tx_hashes),
                "processed": processed,
                "skipped": skipped,
                "errors": errors,
                "status": "success" if errors == 0 else "partial_success",
            }

            workflow.logger.info(
                f"🏁 Workflow complete: {processed} processed, {skipped} skipped, {errors} errors"
            )

            return summary

        except Exception as e:
            workflow.logger.error(f"❌ Workflow failed: {e}")
            raise


@workflow.defn
class ProcessSingleTransactionWorkflow:
    """
    Workflow for processing a single transaction (useful for testing)
    """

    @workflow.run
    async def run(self, tx_hash: str) -> dict:
        """
        Process a single transaction

        Args:
            tx_hash: Transaction hash to process

        Returns:
            Processing result
        """
        workflow.logger.info(f"🔍 Processing single transaction: {tx_hash}")

        try:
            # Check if already processed
            exists = await workflow.execute_activity(
                check_transaction_exists,
                tx_hash,
                start_to_close_timeout=timedelta(seconds=10),
            )

            if exists:
                return {
                    "status": "skipped",
                    "message": "Transaction already processed",
                }

            # Get transaction details
            transaction = await workflow.execute_activity(
                get_transaction_details,
                tx_hash,
                start_to_close_timeout=timedelta(seconds=30),
            )

            if not transaction:
                return {
                    "status": "error",
                    "message": "Could not fetch transaction details",
                }

            # Enrich
            enriched = await workflow.execute_activity(
                enrich_transaction,
                transaction,
                start_to_close_timeout=timedelta(seconds=30),
            )

            # Analyze
            analysis = await workflow.execute_activity(
                analyze_with_ai,
                enriched,
                start_to_close_timeout=timedelta(seconds=30),
            )

            # Store
            stored = await workflow.execute_activity(
                store_alert,
                enriched,
                analysis,
                start_to_close_timeout=timedelta(seconds=10),
            )

            if stored:
                return {
                    "status": "success",
                    "message": f"Transaction processed: {analysis.trading_signal}",
                    "classification": analysis.classification,
                    "trading_signal": analysis.trading_signal,
                    "summary": analysis.summary,
                }
            else:
                return {"status": "error", "message": "Failed to store alert"}

        except Exception as e:
            workflow.logger.error(f"❌ Error: {e}")
            return {"status": "error", "message": str(e)}
