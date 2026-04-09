import random
import time
import redis.asyncio as aioredis
from config.settings import settings

class MFAService:
    OTP_TTL = 300        # 5 minutes
    MAX_ATTEMPTS = 3

    def __init__(self):
        self.redis = aioredis.from_url(settings.redis_url,
                                        encoding="utf-8",
                                        decode_responses=True)

    async def send_otp(self, session_id: str, mobile_hint: str) -> dict:
        """Generate and store OTP. In dev: prints to terminal."""
        otp = str(random.randint(100000, 999999))
        key = f"mfa:{session_id}:otp"

        await self.redis.setex(key, self.OTP_TTL, otp)
        await self.redis.setex(f"mfa:{session_id}:attempts", self.OTP_TTL, "0")

        if settings.app_env == "development":
            # Print OTP to terminal for testing
            print(f"\n{'='*40}")
            print(f"DEV MODE OTP for session {session_id[:8]}...")
            print(f"OTP: {otp}  (mobile ending {mobile_hint})")
            print(f"{'='*40}\n")
        else:
            # TODO: Send via Twilio/AWS SNS in production
            pass

        return {
            "otp_sent": True,
            "mobile_hint": f"***{mobile_hint}" if mobile_hint else "***",
            "expires_in": self.OTP_TTL,
            "message": f"OTP sent to mobile ending {mobile_hint}. Valid for 5 minutes."
        }

    async def verify_otp(self, session_id: str, entered_otp: str) -> dict:
        """Verify OTP. Returns success/failure with attempt count."""
        key = f"mfa:{session_id}:otp"
        att_key = f"mfa:{session_id}:attempts"

        stored_otp = await self.redis.get(key)
        attempts = int(await self.redis.get(att_key) or 0)

        if not stored_otp:
            return {"verified": False, "reason": "OTP expired. Please request a new one."}

        if attempts >= self.MAX_ATTEMPTS:
            await self.redis.delete(key)
            return {"verified": False, "reason": "Too many attempts. Session locked."}

        if entered_otp.strip() == stored_otp:
            await self.redis.delete(key)
            await self.redis.delete(att_key)
            # Mark session as MFA verified for 10 minutes
            await self.redis.setex(f"mfa:{session_id}:verified", 600, "1")
            return {"verified": True, "reason": "Identity verified successfully."}
        else:
            await self.redis.incr(att_key)
            remaining = self.MAX_ATTEMPTS - attempts - 1
            return {"verified": False,
                    "reason": f"Incorrect OTP. {remaining} attempts remaining."}

    async def is_mfa_verified(self, session_id: str) -> bool:
        """Check if session already passed MFA recently (10 min window)."""
        val = await self.redis.get(f"mfa:{session_id}:verified")
        return val == "1"

mfa_service = MFAService()