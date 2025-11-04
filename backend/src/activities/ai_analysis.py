"""
AI analysis activities for Whale Pulse
"""
from temporalio import activity
from openai import AsyncOpenAI
import json
from ..database.models import EnrichedTransaction, AIAnalysis
from ..utils.config import Config


@activity.defn
async def analyze_with_ai(enriched_tx: EnrichedTransaction) -> AIAnalysis:
    """
    Use GPT-4 to classify and analyze transaction

    Args:
        enriched_tx: Transaction with labels and context

    Returns:
        AIAnalysis with classification and trading signal
    """
    activity.logger.info(
        f"🤖 Analyzing transaction {enriched_tx.tx_hash[:10]}... with AI"
    )

    try:
        client = AsyncOpenAI(api_key=Config.OPENAI_API_KEY)

        # Build the prompt
        prompt = _build_analysis_prompt(enriched_tx)

        # Call OpenAI API
        response = await client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
            temperature=0.3,  # Lower temperature for more consistent results
        )

        # Parse response
        result = json.loads(response.choices[0].message.content)

        analysis = AIAnalysis(
            classification=result.get("classification", "UNKNOWN"),
            confidence=result.get("confidence", "low"),
            summary=result.get("summary", "Unable to analyze transaction"),
            trading_signal=result.get("trading_signal", "NEUTRAL"),
            signal_confidence=result.get("signal_confidence", "low"),
        )

        activity.logger.info(
            f"✅ Analysis complete: {analysis.trading_signal} ({analysis.classification})"
        )

        return analysis

    except Exception as e:
        activity.logger.error(f"❌ Error analyzing with AI: {e}")
        # Return a default analysis on error
        return AIAnalysis(
            classification="UNKNOWN",
            confidence="low",
            summary=f"Error analyzing transaction: {str(e)[:100]}",
            trading_signal="NEUTRAL",
            signal_confidence="low",
        )


def _build_analysis_prompt(tx: EnrichedTransaction) -> str:
    """
    Build the analysis prompt for GPT-4

    Args:
        tx: Enriched transaction

    Returns:
        Prompt string
    """
    # Format timestamp
    from datetime import datetime

    timestamp_str = datetime.fromtimestamp(tx.timestamp).strftime(
        "%Y-%m-%d %H:%M:%S UTC"
    )

    prompt = f"""You are a crypto market analyst. Analyze this Ethereum transaction:

FROM: {tx.from_label or 'Unknown Wallet'} ({tx.from_address})
TO: {tx.to_label or 'Unknown Wallet'} ({tx.to_address})
AMOUNT: ${tx.usd_value:,.2f} {tx.token}
TIME: {timestamp_str}

TASK 1 - Classify this transaction into ONE of these categories:
1. EXCHANGE_WITHDRAWAL - Funds moving FROM an exchange TO a private wallet (typically accumulation)
2. EXCHANGE_DEPOSIT - Funds moving FROM a private wallet TO an exchange (typically selling pressure)
3. DEFI_INTERACTION - Interacting with DeFi protocols (Uniswap, Aave, etc.)
4. WHALE_TRANSFER - Large transfer between non-exchange wallets
5. UNKNOWN - Cannot determine the type

TASK 2 - Generate a 2-sentence summary:
- Sentence 1: What happened (the facts)
- Sentence 2: Trading implication (what it might mean for price action)

TASK 3 - Generate a trading signal:
- BULLISH: Indicates accumulation or positive sentiment (e.g., withdrawal from exchange, whale buying)
- BEARISH: Indicates distribution or selling pressure (e.g., deposit to exchange, whale selling)
- NEUTRAL: No clear trading signal (e.g., DeFi interaction, wallet reshuffling)

TASK 4 - Assign confidence levels (low/medium/high) based on:
- Label clarity (known exchange vs unknown wallet)
- Transaction size relative to market cap
- Pattern consistency

Important guidelines:
- Be concise and factual
- Avoid hype or speculation
- Focus on actionable insights
- Consider that not all large transactions are tradeable signals

Return your analysis as JSON in this exact format:
{{
  "classification": "EXCHANGE_WITHDRAWAL|EXCHANGE_DEPOSIT|DEFI_INTERACTION|WHALE_TRANSFER|UNKNOWN",
  "confidence": "low|medium|high",
  "summary": "Two sentence summary here.",
  "trading_signal": "BULLISH|BEARISH|NEUTRAL",
  "signal_confidence": "low|medium|high"
}}"""

    return prompt
