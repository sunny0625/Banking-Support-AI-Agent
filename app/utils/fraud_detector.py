from dataclasses import dataclass

@dataclass
class FraudScore:
    score: float          # 0.0 to 1.0
    risk_level: str       # LOW, MEDIUM, HIGH, CRITICAL
    flags: list[str]      # which signals triggered
    block: bool           # should we block this entirely?

class FraudDetector:
    # High-risk: block immediately
    CRITICAL_SIGNALS = [
        "share your otp", "send me your otp", "give me your pin",
        "remote access", "anydesk", "teamviewer", "screen share",
        "lottery", "won a prize", "RBI calling", "police case",
        "arrest warrant", "pay to unfreeze", "bitcoin transfer"
    ]
    # High risk: require human review
    HIGH_SIGNALS = [
        "urgent transfer", "immediately transfer", "transfer right now",
        "foreign account", "unknown transaction", "card cloned",
        "account hacked", "someone withdrew"
    ]
    # Medium risk: extra verification
    MEDIUM_SIGNALS = [
        "large transfer", "international wire", "crypto",
        "gift card", "unusual activity", "suspicious"
    ]

    def score(self, query: str) -> FraudScore:
        q = query.lower()
        flags = []
        total = 0.0

        for sig in self.CRITICAL_SIGNALS:
            if sig in q:
                flags.append(f"CRITICAL: '{sig}'")
                total += 0.9

        for sig in self.HIGH_SIGNALS:
            if sig in q:
                flags.append(f"HIGH: '{sig}'")
                total += 0.4

        for sig in self.MEDIUM_SIGNALS:
            if sig in q:
                flags.append(f"MEDIUM: '{sig}'")
                total += 0.2

        score = min(total, 1.0)

        if score >= 0.85:
            level, block = "CRITICAL", True
        elif score >= 0.5:
            level, block = "HIGH", False
        elif score >= 0.25:
            level, block = "MEDIUM", False
        else:
            level, block = "LOW", False

        return FraudScore(score=round(score, 2),
                         risk_level=level, flags=flags, block=block)

fraud_detector = FraudDetector()