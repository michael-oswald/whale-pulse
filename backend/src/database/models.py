"""
Data models for Whale Pulse
"""
from typing import Optional
from pydantic import BaseModel
from datetime import datetime


class Transaction(BaseModel):
    """Raw transaction data from blockchain"""
    tx_hash: str
    from_address: str
    to_address: str
    amount: str
    token: str
    timestamp: int
    block_number: int


class EnrichedTransaction(BaseModel):
    """Transaction enriched with labels and USD value"""
    tx_hash: str
    from_address: str
    from_label: Optional[str] = None
    to_address: str
    to_label: Optional[str] = None
    amount: str
    token: str
    usd_value: float
    timestamp: int
    block_number: int


class AIAnalysis(BaseModel):
    """AI analysis results"""
    classification: str  # EXCHANGE_WITHDRAWAL, EXCHANGE_DEPOSIT, DEFI_INTERACTION, WHALE_TRANSFER, UNKNOWN
    confidence: str  # low, medium, high
    summary: str
    trading_signal: str  # BULLISH, BEARISH, NEUTRAL
    signal_confidence: str  # low, medium, high


class WhaleAlert(BaseModel):
    """Complete whale alert with transaction and analysis"""
    transaction: EnrichedTransaction
    analysis: AIAnalysis
    created_at: datetime


class WalletLabel(BaseModel):
    """Wallet address label"""
    address: str
    label: str
    label_type: str  # exchange, whale, defi, contract, etc.
