def should_escalate(confidence: float, attempt: int, fraud_flag: bool) -> bool:
    """
    Decide whether to escalate to human agent.
    """

    # If fraud suspicion → escalate
    if fraud_flag:
        return True

    # If confidence is low
    if confidence < 0.6:
        return True

    # Too many attempts
    if attempt >= 3:
        return True

    return False