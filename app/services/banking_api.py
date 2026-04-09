import random
from datetime import datetime, timedelta

class BankingAPIClient:
    """Mock banking API. Replace with real Finacle/T24 API in production."""

    def __init__(self, mock: bool = True):
        self.mock = mock

    async def get_account_summary(self, account_last4: str) -> dict:
        if self.mock:
            return {
                "account_last4": account_last4,
                "account_type": "Savings Account",
                "status": "Active",
                "balance": f"Rs. {random.randint(5000, 250000):,}",
                "available_balance": f"Rs. {random.randint(4000, 200000):,}",
                "branch": "Koramangala, Bangalore",
                "ifsc": "HDFC0XXXXX"
            }

    async def get_mini_statement(self, account_last4: str) -> dict:
        txns = []
        for i in range(5):
            date = (datetime.now() - timedelta(days=i*2)).strftime("%d %b %Y")
            txns.append({
                "date": date,
                "description": random.choice([
                    "UPI/SWIGGY/Food", "ATM WDL", "NEFT CR/SALARY",
                    "POS/AMAZON", "EMI HDFC LOAN"
                ]),
                "type": random.choice(["Debit", "Credit"]),
                "amount": f"Rs. {random.randint(100, 15000):,}",
                "ref": f"TXN{random.randint(100000, 999999)}"
            })
        return {"account_last4": account_last4, "transactions": txns}

    async def get_card_status(self, card_last4: str) -> dict:
        return {
            "card_last4": card_last4,
            "card_type": "Visa Debit Card",
            "status": "Active",
            "daily_limit": "Rs. 50,000",
            "online_limit": "Rs. 25,000",
            "atm_limit": "Rs. 25,000"
        }

    async def block_card(self, card_last4: str, reason: str) -> dict:
        ref = f"BLOCK{random.randint(100000, 999999)}"
        return {
            "success": True,
            "card_last4": card_last4,
            "status": "Blocked",
            "reference": ref,
            "message": f"Card ending {card_last4} blocked successfully.",
            "next_step": "To get a replacement card, visit your nearest branch with ID proof."
        }

    async def raise_dispute(self, txn_ref: str, amount: str, reason: str) -> dict:
        case_ref = f"DSP{random.randint(100000, 999999)}"
        return {
            "success": True,
            "dispute_reference": case_ref,
            "status": "Under Review",
            "amount": amount,
            "resolution_timeline": "7-10 business days",
            "message": f"Dispute {case_ref} raised. Our fraud team will review within 4 hours."
        }

from config.settings import settings
banking_api = BankingAPIClient(mock=settings.app_env == "development")