from pydantic import BaseModel, Field
from typing import Optional
import uuid

class BankingChatRequest(BaseModel):
    session_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    message: str = Field(min_length=1, max_length=1000)
    mfa_code: Optional[str] = None      # OTP if MFA step
    user_id: Optional[str] = None

class BankingChatResponse(BaseModel):
    session_id: str
    response: str
    intent: Optional[str] = None
    risk_level: Optional[str] = None    # LOW, MEDIUM, HIGH
    fraud_score: Optional[float] = None
    confidence: Optional[float] = None
    escalated: bool = False
    mfa_required: bool = False
    mfa_verified: Optional[bool] = None
    blocked: bool = False