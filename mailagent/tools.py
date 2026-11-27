import base64
import mimetypes
from collections.abc import Sequence
from email.message import EmailMessage

import aiofiles
import google.auth
import pydantic
from googleapiclient.discovery import Resource, build
from googleapiclient.errors import HttpError

from models import Email
from typings import TypeTools


class Label(pydantic.BaseModel):
    id: str = pydantic.Field(...)
    name: str = pydantic.Field(...)
    messageListVisibility: str = pydantic.Field(...)
    labelListVisibility: str = pydantic.Field(...)
    type: str = pydantic.Field(...)
    color: dict = pydantic.Field(default_factory=dict)


async def get_labels(client: Resource):
    labels = client.users().labels().list(userId="me").execute()
    labels = labels.get("labels", [])
    return [Label(**l) for l in labels]


async def _create_attachement(mime_message: EmailMessage, file_name: str):
    """Create an attachment for the email message"""
    type_subtype, _ = mimetypes.guess_type(file_name)
    maintype, subtype = type_subtype.split("/")

    async with aiofiles.open(file_name, "rb") as fp:
        attachment_data = await fp.read()

    mime_message.add_attachment(attachment_data, maintype, subtype)


async def create_email(
    subject: str,
    content: str,
    send_to: str,
    sender: str,
    draft: bool = True,
    attachment: str | None = None,
):
    """Create and insert a draft email.
    Print the returned draft's message and id.
    Returns: Draft object, including draft id and message meta data.
    """
    creds, _ = google.auth.default()

    try:
        # create gmail api client
        service: Resource = build("gmail", "v1", credentials=creds)

        message = EmailMessage()

        message.set_content(content)

        message["To"] = send_to
        message["From"] = sender
        message["Subject"] = subject

        # encoded message
        if attachment:
            await _create_attachement(message, attachment)

        encoded_message = base64.urlsafe_b64encode(message.as_bytes()).decode()

        create_message = {"message": {"raw": encoded_message}}
        # pylint: disable=E1101

        if draft:
            return (
                service.users()
                .drafts()
                .create(userId="me", body=create_message)
                .execute()
            )
        else:
            return (
                service.users()
                .messages()
                .send(userId="me", body=create_message)
                .execute()
            )

    # print(f"Draft id: {draft['id']}\nDraft message: {draft['message']}")
    except HttpError as error:
        print(f"An error occurred: {error}")


async def list_emails(service: Resource) -> Sequence[Email]:
    # creds, _ = google.auth.default()

    try:
        # service: Resource = build("gmail", "v1", credentials=creds)
        results = (
            service.users().messages().list(userId="me", labelIds=["INBOX"]).execute()
        )

        messages: list[dict[str, str]] = results.get("messages", [])

        if not messages:
            return

        email_messages: list[Email] = []

        for message in messages:
            msg = (
                service.users().messages().get(userId="me", id=message["id"]).execute()
            )
            email_messages.append(Email(**msg))
        return email_messages
    except HttpError as e:
        print(f"An error occurred: {e}")


TOOLS: Sequence[TypeTools] = [{"name": "create_draft", "func": create_email}]
