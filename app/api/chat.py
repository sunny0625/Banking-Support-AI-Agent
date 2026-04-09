from fastapi import APIRouter, HTTPException
from app.models.schemas import BankingChatRequest, BankingChatResponse
from app.core.orchestrator import handle_banking_query
from app.services.session_store import session_store
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post("/chat", response_model=BankingChatResponse)
async def banking_chat(req: BankingChatRequest):
    try:
        history = session_store.get_history(req.session_id)
        attempts = session_store.get_attempt_count(req.session_id)

        session_store.append_turn(req.session_id, "user", req.message)

        result = await handle_banking_query(
            raw_query=req.message,
            session_id=req.session_id,
            history=history,
            mfa_input=req.mfa_code,
            attempt=attempts + 1
        )

        session_store.append_turn(
            req.session_id, "assistant", result["response"]
        )

        if not result.get("escalate") and not result.get("mfa_required"):
            session_store.increment_attempts(req.session_id)

        return BankingChatResponse(
            session_id=req.session_id,
            response=result["response"],
            intent=result.get("intent"),
            risk_level=result.get("risk_level"),
            fraud_score=result.get("fraud_score"),
            confidence=result.get("confidence"),
            escalated=result.get("escalate", False),
            mfa_required=result.get("mfa_required", False),
            mfa_verified=result.get("mfa_verified"),
            blocked=result.get("blocked", False)
        )
    except Exception as e:
        import traceback; traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))