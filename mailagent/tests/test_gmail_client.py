import pydantic

from main import gmail_client
from tools import list_emails


async def test_gmail_client():
    result = await gmail_client()
    assert result is not None

    labels = result.users().labels().list(userId="me").execute()
    labels = labels.get("labels", [])
    assert len(labels) > 0


async def test_list_emails():
    resource = await gmail_client()
    emails = await list_emails(resource)

    assert emails is not None
    assert len(emails) > 0

    for email in emails:
        assert email.id is not None
        assert isinstance(email, pydantic.BaseModel)
