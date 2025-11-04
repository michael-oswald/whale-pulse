"""
Blockchain monitoring activities for Whale Pulse
"""
from temporalio import activity
import aiohttp
import asyncio
from typing import List, Optional
from datetime import datetime, timedelta
from ..utils.config import Config
from ..database.models import Transaction


@activity.defn
async def fetch_large_transactions() -> List[str]:
    """
    Fetch large Ethereum transactions from Etherscan

    Returns:
        List of transaction hashes exceeding threshold
    """
    activity.logger.info(
        f"🔍 Fetching large transactions (threshold: ${Config.TRANSACTION_THRESHOLD_USD:,})"
    )

    try:
        # For MVP, we'll use Etherscan's normal transaction list
        # In production, you'd want to filter more intelligently
        # This is a simplified version that gets recent blocks and filters

        # Get latest block number
        latest_block = await _get_latest_block_number()
        if not latest_block:
            activity.logger.error("Failed to get latest block number")
            return []

        # Look back ~5 minutes (approximately 25 blocks at 12 sec/block)
        start_block = latest_block - 25

        activity.logger.info(
            f"📊 Scanning blocks {start_block} to {latest_block}"
        )

        # Get recent transactions from major addresses
        # For MVP, we'll monitor known whale/exchange addresses
        transactions = await _get_recent_large_transfers(start_block, latest_block)

        activity.logger.info(f"✅ Found {len(transactions)} large transactions")
        return transactions

    except Exception as e:
        activity.logger.error(f"❌ Error fetching transactions: {e}")
        raise


async def _get_latest_block_number() -> Optional[int]:
    """Get the latest Ethereum block number"""
    try:
        async with aiohttp.ClientSession() as session:
            params = {
                "module": "proxy",
                "action": "eth_blockNumber",
                "apikey": Config.ETHERSCAN_API_KEY,
            }
            async with session.get(
                Config.ETHERSCAN_API_URL, params=params
            ) as response:
                data = await response.json()
                if data.get("result"):
                    return int(data["result"], 16)
        return None
    except Exception as e:
        print(f"Error getting latest block: {e}")
        return None


async def _get_recent_large_transfers(
    start_block: int, end_block: int
) -> List[str]:
    """
    Get recent large transfers

    Note: For MVP, this is simplified. In production, you'd want to:
    1. Monitor specific whale addresses
    2. Use websockets for real-time data
    3. Track multiple tokens (USDT, USDC, etc.)

    For now, we'll use a mock implementation that returns sample data
    """
    # TODO: Implement real Etherscan API calls
    # For MVP demo purposes, we'll return empty list
    # In a real implementation, you would:
    # 1. Query Etherscan for transactions in block range
    # 2. Filter by value > threshold
    # 3. Return list of tx hashes

    activity.logger.info(
        "⚠️  Using simplified transaction fetching (MVP mode)"
    )

    # Mock data for testing (remove in production)
    # return ["0x123abc...", "0x456def..."]

    return []


@activity.defn
async def get_transaction_details(tx_hash: str) -> Optional[Transaction]:
    """
    Get detailed information about a transaction

    Args:
        tx_hash: Transaction hash to fetch

    Returns:
        Transaction object with details
    """
    activity.logger.info(f"📝 Fetching details for {tx_hash}")

    try:
        async with aiohttp.ClientSession() as session:
            params = {
                "module": "proxy",
                "action": "eth_getTransactionByHash",
                "txhash": tx_hash,
                "apikey": Config.ETHERSCAN_API_KEY,
            }
            async with session.get(
                Config.ETHERSCAN_API_URL, params=params
            ) as response:
                data = await response.json()
                result = data.get("result")

                if not result:
                    return None

                # Get transaction receipt for more details
                receipt = await _get_transaction_receipt(tx_hash)
                if not receipt:
                    return None

                # Parse transaction data
                return Transaction(
                    tx_hash=tx_hash,
                    from_address=result.get("from", ""),
                    to_address=result.get("to", ""),
                    amount=str(int(result.get("value", "0"), 16)),
                    token="ETH",  # Simplified for MVP
                    timestamp=int(receipt.get("timestamp", 0)),
                    block_number=int(result.get("blockNumber", "0"), 16),
                )

    except Exception as e:
        activity.logger.error(f"❌ Error getting transaction details: {e}")
        raise


async def _get_transaction_receipt(tx_hash: str) -> Optional[dict]:
    """Get transaction receipt"""
    try:
        async with aiohttp.ClientSession() as session:
            params = {
                "module": "proxy",
                "action": "eth_getTransactionReceipt",
                "txhash": tx_hash,
                "apikey": Config.ETHERSCAN_API_KEY,
            }
            async with session.get(
                Config.ETHERSCAN_API_URL, params=params
            ) as response:
                data = await response.json()
                return data.get("result")
    except Exception as e:
        print(f"Error getting receipt: {e}")
        return None
