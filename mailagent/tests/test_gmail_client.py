from main import gmail_client
from tools import list_emails


async def test_gmail_client():
    result = await gmail_client()
    assert result is not None

    labels = result.users().labels().list(userId="me").execute()
    labels = labels.get("labels", [])
    assert len(labels) > 0


async def test_list_emails():
    await gmail_client()
    await list_emails()
