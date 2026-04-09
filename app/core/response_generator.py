from openai import AsyncOpenAI
from config.settings import settings

client = AsyncOpenAI(api_key=settings.openai_api_key)

BANKING_SYSTEM_PROMPT = """You are a professional banking customer support agent.

STRICT RULES — never break these:
1. NEVER invent account balances, transaction amounts, or dates
2. NEVER give investment or financial advice
3. NEVER ask the customer to share OTP, PIN, or full card number
4. ALWAYS refer to account numbers by last 4 digits only
5. If you do not know the answer, say you will connect to a specialist
6. Keep responses concise — 2-4 sentences maximum
7. Always end with a clear next action for the customer

You are speaking to a verified bank customer. Be professional and empathetic."""

async def generate_faq_response(
    masked_query: str,
    chunks: list[dict],
    history: list[dict]
) -> tuple[str, float]:
    """Generate response from FAQ context. Returns (response, confidence)."""
    if not chunks or chunks[0]["score"] < 0.65:
        return (
            "I don't have specific information about that in our knowledge base. "
            "Let me connect you with a banking specialist who can assist you directly.",
            0.3
        )

    context = "\n\n".join(f"[Info {i+1}]: {c['text']}"
                          for i, c in enumerate(chunks))
    confidence = chunks[0]["score"]

    messages = [
        {"role": "system", "content": BANKING_SYSTEM_PROMPT},
        *history[-4:],  # last 2 turns for context
        {
            "role": "user",
            "content": f"Customer FAQ query: {masked_query}\n\nRelevant information:\n{context}"
        }
    ]

    resp = await client.chat.completions.create(
        model="gpt-4o",
        messages=messages,
        temperature=0.2,    # low temp = more factual, less creative
        max_tokens=300
    )
    return resp.choices[0].message.content, confidence

async def generate_account_response(
    intent: str,
    account_data: dict,
    masked_query: str
) -> str:
    """Generate response for account/transaction queries with real data."""
    prompt = (
        f"Customer query: {masked_query}"
        f"Retrieved account data: {account_data}"
        f"Intent: {intent}"
        f"Generate a clear, professional response using this data."
    )
    messages = [
        {"role": "system", "content": BANKING_SYSTEM_PROMPT},
        {"role": "user", "content": prompt}
    ]
    resp = await client.chat.completions.create(
        model="gpt-4o", messages=messages, temperature=0.1, max_tokens=250
    )
    return resp.choices[0].message.content