import asyncio
from collections.abc import Sequence

import aiofiles
import turboenv
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import Resource, build

from utils import BASE_DIR

SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]

ENV = turboenv.TurboEnv()

ENV.load_envs(".env")

ENV.conditional("BASE_URL").depends_on([])

SCOPES: Sequence[str] = ["https://www.googleapis.com/auth/gmail.readonly"]

SERVICE_ACCOUNT_FILE = "credentials.json"

USER_EMAIL = "pendenquejohn@gmail.com"

JSON_CREDENTIALS = BASE_DIR / "credentials.json"

TOKEN_FILE = BASE_DIR / "oauthtoken.json"


async def gmail_client() -> Resource:
    creds: Credentials | None = None

    # Load existing user tokens if available
    if TOKEN_FILE.exists():
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
        ENV(GOOGLE_APPLICATION_CREDENTIALS=str(TOKEN_FILE))
        
    try:
        # If there are no valid credentials, trigger the browser login flow
        if creds is None or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(
                    JSON_CREDENTIALS, SCOPES
                )
                creds = flow.run_local_server(port=0)

            user_answer = input("Save credentials? (y/n): ")
            if user_answer.lower() == "y":
                # Save the credentials for future automated runs
                async with aiofiles.open(TOKEN_FILE, "w") as token:
                    await token.write(creds.to_json())
    except ValueError:
        print("Invalid credentials")

    return build("gmail", "v1", credentials=creds)


if __name__ == "__main__":
    asyncio.run(gmail_client())
