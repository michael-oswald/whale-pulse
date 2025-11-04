"""
Storage activities for Whale Pulse
"""
from temporalio import activity
from ..database.models import EnrichedTransaction, AIAnalysis
from ..database.operations import Database
from ..utils.config import Config


@activity.defn
async def store_alert(
    enriched_tx: EnrichedTransaction, analysis: AIAnalysis
) -> bool:
    """
    Store whale alert to database

    Args:
        enriched_tx: Enriched transaction data
        analysis: AI analysis results

    Returns:
        True if stored successfully
    """
    activity.logger.info(
        f"💾 Storing alert for {enriched_tx.tx_hash[:10]}..."
    )

    try:
        db = Database(Config.DATABASE_PATH)

        # Check if transaction already exists
        exists = await db.transaction_exists(enriched_tx.tx_hash)
        if exists:
            activity.logger.info(
                f"⏭️  Transaction {enriched_tx.tx_hash[:10]}... already exists, skipping"
            )
            return True

        # Store transaction and analysis
        success = await db.store_transaction(enriched_tx, analysis)

        if success:
            activity.logger.info(
                f"✅ Alert stored: {analysis.trading_signal} signal"
            )
        else:
            activity.logger.error(f"❌ Failed to store alert")

        return success

    except Exception as e:
        activity.logger.error(f"❌ Error storing alert: {e}")
        raise


@activity.defn
async def check_transaction_exists(tx_hash: str) -> bool:
    """
    Check if a transaction already exists in database

    Args:
        tx_hash: Transaction hash to check

    Returns:
        True if exists, False otherwise
    """
    try:
        db = Database(Config.DATABASE_PATH)
        exists = await db.transaction_exists(tx_hash)
        return exists
    except Exception as e:
        activity.logger.error(f"❌ Error checking transaction: {e}")
        return False
