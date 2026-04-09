import asyncio
from app.core.intent_classifier import classify_banking_intent

async def test():
    query = "My card ending 4321 is lost, block it"
    result = await classify_banking_intent(query)
    print(result)

asyncio.run(test())