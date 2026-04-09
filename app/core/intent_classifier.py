import json
from openai import AsyncOpenAI
from pydantic import BaseModel
from typing import Optional
from config.settings import settings

client = AsyncOpenAI(api_key=settings.openai_api_key)

class BankingIntent(BaseModel):
    intent: str           # intent label
    risk_level: str       # LOW, MEDIUM, HIGH
    entities: dict        # extracted entities
    confidence: float     # 0.0 to 1.0
    requires_mfa: bool    # true for HIGH risk

BANKING_INTENT_PROMPT = """You are a banking intent classifier.
Analyse the customer query and respond with ONLY valid JSON.

Intents and their risk levels:
LOW risk (no verification needed):
  FAQ_QUERY          - general banking questions
  INTEREST_RATE      - ask about rates/charges
  BRANCH_INFO        - branch/ATM locations

MEDIUM risk (identity verification needed):
  BALANCE_INQUIRY    - check account balance
  MINI_STATEMENT     - recent transactions
  CHEQUE_STATUS      - cheque status check
  LOAN_INQUIRY       - loan details/EMI

HIGH risk (MFA step-up required):
  CARD_BLOCK         - block debit/credit card
  CARD_UNBLOCK       - unblock a card
  TRANSACTION_DISPUTE - dispute a transaction
  BENEFICIARY_ADD    - add new payee
  LIMIT_CHANGE       - change transaction limit
  PIN_RESET          - reset card PIN

Extract entities: account_last4, card_last4, amount, transaction_ref, mobile_last4

Example response:
{
  "intent": "CARD_BLOCK",
  "risk_level": "HIGH",
  "entities": {"card_last4": "1234"},
  "confidence": 0.95,
  "requires_mfa": true
}"""

# Intent groups for routing
LOW_RISK = {"FAQ_QUERY", "INTEREST_RATE", "BRANCH_INFO"}
MEDIUM_RISK = {"BALANCE_INQUIRY", "MINI_STATEMENT", "CHEQUE_STATUS", "LOAN_INQUIRY"}
HIGH_RISK = {"CARD_BLOCK", "CARD_UNBLOCK", "TRANSACTION_DISPUTE", "BENEFICIARY_ADD",
             "LIMIT_CHANGE", "PIN_RESET"}

async def classify_banking_intent(masked_query: str) -> BankingIntent:
    """Classify intent from PII-masked query. Never pass raw PII."""
    resp = await client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": BANKING_INTENT_PROMPT},
            {"role": "user", "content": masked_query}
        ],
        response_format={"type": "json_object"},
        temperature=0,
        max_tokens=200
    )
    data = json.loads(resp.choices[0].message.content)
    # Ensure requires_mfa is always True for HIGH risk
    data["requires_mfa"] = data.get("risk_level") == "HIGH"
    return BankingIntent(**data)