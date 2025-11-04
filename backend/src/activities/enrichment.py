"""
Transaction enrichment activities for Whale Pulse
"""
from temporalio import activity
import aiohttp
from typing import Optional
from ..database.models import Transaction, EnrichedTransaction, WalletLabel
from ..database.operations import Database
from ..utils.config import Config


# Known exchange addresses (simplified list for MVP)
KNOWN_ADDRESSES = {
    "0x28c6c06298d514db089934071355e5743bf21d60": {
        "label": "Binance Hot Wallet",
        "type": "exchange",
    },
    "0x21a31ee1afc51d94c2efccaa2092ad1028285549": {
        "label": "Binance Cold Wallet",
        "type": "exchange",
    },
    "0xdfd5293d8e347dfe59e90efd55b2956a1343963d": {
        "label": "Binance Wallet",
        "type": "exchange",
    },
    "0x3f5ce5fbfe3e9af3971dd833d26ba9b5c936f0be": {
        "label": "Binance",
        "type": "exchange",
    },
    "0xd551234ae421e3bcba99a0da6d736074f22192ff": {
        "label": "Binance",
        "type": "exchange",
    },
    "0x564286362092d8e7936f0549571a803b203aaced": {
        "label": "Binance",
        "type": "exchange",
    },
    "0x0681d8db095565fe8a346fa0277bffde9c0edbbf": {
        "label": "Binance",
        "type": "exchange",
    },
    "0xfe9e8709d3215310075d67e3ed32a380ccf451c8": {
        "label": "Binance",
        "type": "exchange",
    },
    "0x4e9ce36e442e55ecd9025b9a6e0d88485d628a67": {
        "label": "Binance",
        "type": "exchange",
    },
    # Coinbase
    "0x71660c4005ba85c37ccec55d0c4493e66fe775d3": {
        "label": "Coinbase",
        "type": "exchange",
    },
    "0x503828976d22510aad0201ac7ec88293211d23da": {
        "label": "Coinbase",
        "type": "exchange",
    },
    "0xddfabcdc4d8ffc6d5beaf154f18b778f892a0740": {
        "label": "Coinbase",
        "type": "exchange",
    },
    "0x3cd751e6b0078be393132286c442345e5dc49699": {
        "label": "Coinbase",
        "type": "exchange",
    },
    "0xb5d85cbf7cb3ee0d56b3bb207d5fc4b82f43f511": {
        "label": "Coinbase",
        "type": "exchange",
    },
    "0xeb2629a2734e272bcc07bda959863f316f4bd4cf": {
        "label": "Coinbase",
        "type": "exchange",
    },
    # Kraken
    "0x2910543af39aba0cd09dbb2d50200b3e800a63d2": {
        "label": "Kraken",
        "type": "exchange",
    },
    "0x0a869d79a7052c7f1b55a8ebabbea3420f0d1e13": {
        "label": "Kraken",
        "type": "exchange",
    },
    "0xe853c56864a2ebe4576a807d26fdc4a0ada51919": {
        "label": "Kraken",
        "type": "exchange",
    },
    "0x267be1c1d684f78cb4f6a176c4911b741e4ffdc0": {
        "label": "Kraken",
        "type": "exchange",
    },
}


@activity.defn
async def enrich_transaction(transaction: Transaction) -> EnrichedTransaction:
    """
    Enrich transaction with labels and USD value

    Args:
        transaction: Raw transaction data

    Returns:
        EnrichedTransaction with labels and USD value
    """
    activity.logger.info(f"🔍 Enriching transaction {transaction.tx_hash[:10]}...")

    try:
        # Get database instance
        db = Database(Config.DATABASE_PATH)

        # Get address labels
        from_label = await _get_address_label(
            transaction.from_address.lower(), db
        )
        to_label = await _get_address_label(transaction.to_address.lower(), db)

        # Calculate USD value
        usd_value = await _calculate_usd_value(
            transaction.amount, transaction.token, transaction.timestamp
        )

        activity.logger.info(
            f"💰 {from_label or 'Unknown'} → {to_label or 'Unknown'}: ${usd_value:,.2f}"
        )

        return EnrichedTransaction(
            tx_hash=transaction.tx_hash,
            from_address=transaction.from_address,
            from_label=from_label,
            to_address=transaction.to_address,
            to_label=to_label,
            amount=transaction.amount,
            token=transaction.token,
            usd_value=usd_value,
            timestamp=transaction.timestamp,
            block_number=transaction.block_number,
        )

    except Exception as e:
        activity.logger.error(f"❌ Error enriching transaction: {e}")
        raise


async def _get_address_label(address: str, db: Database) -> Optional[str]:
    """
    Get label for an address

    Args:
        address: Ethereum address
        db: Database instance

    Returns:
        Label string or None
    """
    # Check cache first
    cached = await db.get_wallet_label(address)
    if cached:
        return cached.label

    # Check known addresses
    if address in KNOWN_ADDRESSES:
        label_info = KNOWN_ADDRESSES[address]
        wallet_label = WalletLabel(
            address=address, label=label_info["label"], label_type=label_info["type"]
        )
        await db.cache_wallet_label(wallet_label)
        return label_info["label"]

    # Could add Etherscan API call here to get name tag
    # For MVP, we'll just return None for unknown addresses
    return None


async def _calculate_usd_value(
    amount: str, token: str, timestamp: int
) -> float:
    """
    Calculate USD value of a transaction

    Args:
        amount: Amount in wei (for ETH) or smallest unit
        token: Token symbol
        timestamp: Transaction timestamp

    Returns:
        USD value
    """
    try:
        # Convert amount from wei to ETH
        if token == "ETH":
            eth_amount = int(amount) / 1e18
        else:
            # For other tokens, would need to handle decimals differently
            eth_amount = int(amount) / 1e18

        # Get current ETH price (simplified - using current price)
        # In production, you'd want historical price at timestamp
        eth_price = await _get_eth_price()

        return eth_amount * eth_price

    except Exception as e:
        print(f"Error calculating USD value: {e}")
        return 0.0


async def _get_eth_price() -> float:
    """
    Get current ETH price in USD

    Returns:
        ETH price in USD
    """
    try:
        # Using Etherscan's price endpoint
        async with aiohttp.ClientSession() as session:
            params = {
                "module": "stats",
                "action": "ethprice",
                "apikey": Config.ETHERSCAN_API_KEY,
            }
            async with session.get(
                Config.ETHERSCAN_API_URL, params=params
            ) as response:
                data = await response.json()
                if data.get("status") == "1":
                    return float(data["result"]["ethusd"])

        # Fallback price
        return 2000.0

    except Exception as e:
        print(f"Error getting ETH price: {e}")
        # Return fallback price
        return 2000.0
