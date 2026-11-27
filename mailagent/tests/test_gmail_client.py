from main import get_gmail_client


async def test_gmail_client():
    await get_gmail_client()
