from collections.abc import Sequence

import aiofiles
import turboenv
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from mailagent.utils import BASE_DIR

ENV = turboenv.TurboEnv()

ENV.load_envs(".env")

ENV.conditional("BASE_URL").depends_on([])

SCOPES: Sequence[str] = ["https://www.googleapis.com/auth/gmail.readonly"]


async def get_gmail_client():
    creds = None
    token_json_file = BASE_DIR / "token.json"

    if token_json_file.exists():
        creds = Credentials.from_authorized_user_file(token_json_file, SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                BASE_DIR / "credentials.json", SCOPES
            )
            creds = flow.run_local_server(port=0)

        async with aiofiles.open(token_json_file, "w") as token:
            await token.write(creds.to_json())

    try:
        # Call the Gmail API
        service = build("gmail", "v1", credentials=creds)
        results = service.users().labels().list(userId="me").execute()
        labels = results.get("labels", [])

        if not labels:
            print("No labels found.")
            return
        print("Labels:")
        for label in labels:
            print(label["name"])

    except HttpError as error:
        print(f"An error occurred: {error}")


if __name__ == "__main__":
    pass
