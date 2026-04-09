from app.utils.pii_masker import pii_masker
from app.utils.fraud_detector import fraud_detector
from app.core.intent_classifier import classify_banking_intent, LOW_RISK, MEDIUM_RISK, HIGH_RISK
from app.core.rag_engine import retrieve_banking_context
from app.core.response_generator import generate_faq_response, generate_account_response
from app.core.escalation import should_escalate
from app.services.banking_api import banking_api
from app.services.mfa_service import mfa_service
import logging

logger = logging.getLogger(__name__)

async def handle_banking_query(
    raw_query: str,
    session_id: str,
    history: list[dict],
    mfa_input: str | None = None,   # OTP entered by customer
    attempt: int = 1
) -> dict:

    # ── STEP 1: Mask all PII before anything else ──────────────────
    masked_query = pii_masker.mask_text(raw_query)
    mobile_hint = pii_masker.extract_mobile_hint(raw_query)

    # ── STEP 2: Fraud check ─────────────────────────────────────────
    fraud = fraud_detector.score(raw_query)
    if fraud.block:
        logger.critical(f"FRAUD BLOCKED session={session_id} flags={fraud.flags}")
        return {
            "response": (
                "I'm unable to process this request. "
                "If you have concerns about your account security, "
                "please call our 24/7 fraud helpline: 1800-XXX-XXXX immediately."
            ),
            "blocked": True,
            "fraud_score": fraud.score,
            "escalate": True,
            "reason": "fraud_signal_detected"
        }

    # ── STEP 3: Classify intent with GPT-4o ────────────────────────
    intent_result = await classify_banking_intent(masked_query)
    intent = intent_result.intent
    risk = intent_result.risk_level
    entities = intent_result.entities

    # ── STEP 4: MFA step-up for HIGH risk intents ──────────────────
    if risk == "HIGH":
        # Check if MFA already verified in this session
        mfa_ok = await mfa_service.is_mfa_verified(session_id)

        if not mfa_ok and mfa_input is None:
            # First time: send OTP and ask for it
            otp_result = await mfa_service.send_otp(session_id, mobile_hint or "****")
            return {
                "response": (
                    f"For your security, I need to verify your identity before proceeding. "
                    f"{otp_result['message']} "
                    f"Please reply with your OTP to continue."
                ),
                "mfa_required": True,
                "mfa_sent": True,
                "intent": intent,
                "risk_level": risk,
                "escalate": False
            }

        if not mfa_ok and mfa_input is not None:
            # Customer provided OTP — verify it
            verify = await mfa_service.verify_otp(session_id, mfa_input)
            if not verify["verified"]:
                return {
                    "response": f"OTP verification failed. {verify['reason']}",
                    "mfa_required": True,
                    "mfa_verified": False,
                    "escalate": verify["reason"] == "Too many attempts. Session locked."
                }

    # ── STEP 5: Route based on intent ──────────────────────────────
    response, confidence = await _route_intent(
        intent, entities, masked_query, history
    )

    # ── STEP 6: Escalation check ───────────────────────────────────
    escalate = should_escalate(confidence, attempt, fraud.score > 0.3)

    return {
        "response": response,
        "intent": intent,
        "risk_level": risk,
        "fraud_score": fraud.score,
        "confidence": round(confidence, 3),
        "escalate": escalate,
        "mfa_required": False,
        "reason": "low_confidence" if escalate else None
    }

async def _route_intent(intent, entities, masked_query, history):
    """Route to the correct handler based on intent."""

    if intent in LOW_RISK:
        # FAQ retrieval path
        chunks = await retrieve_banking_context(masked_query)
        return await generate_faq_response(masked_query, chunks, history)

    elif intent == "BALANCE_INQUIRY":
        data = await banking_api.get_account_summary(
            entities.get("account_last4", "XXXX")
        )
        return await generate_account_response(intent, data, masked_query), 0.95

    elif intent == "MINI_STATEMENT":
        data = await banking_api.get_mini_statement(
            entities.get("account_last4", "XXXX")
        )
        return await generate_account_response(intent, data, masked_query), 0.95

    elif intent == "CARD_BLOCK":
        data = await banking_api.block_card(
            entities.get("card_last4", "XXXX"), "Customer request"
        )
        return await generate_account_response(intent, data, masked_query), 0.97

    elif intent == "TRANSACTION_DISPUTE":
        data = await banking_api.raise_dispute(
            entities.get("transaction_ref", "TXN-UNKNOWN"),
            entities.get("amount", "unknown amount"),
            masked_query
        )
        return await generate_account_response(intent, data, masked_query), 0.95

    else:
        # Fallback: RAG for anything else
        chunks = await retrieve_banking_context(masked_query)
        return await generate_faq_response(masked_query, chunks, history)