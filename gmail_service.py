
import os
import base64
from email.utils import parsedate_to_datetime

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]


def connect_gmail():
    creds = None

    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                "credentials.json", SCOPES
            )
            creds = flow.run_local_server(port=0)

        with open("token.json", "w") as token:
            token.write(creds.to_json())

    return build("gmail", "v1", credentials=creds)


import re


def extract_email_body(payload):
    """Extract readable text from a Gmail message."""

    body = ""

    if "parts" in payload:
        for part in payload["parts"]:
            body += extract_email_body(part)

    elif payload.get("body", {}).get("data"):
        data = payload["body"]["data"]
        decoded = base64.urlsafe_b64decode(data + "===")
        body = decoded.decode("utf-8", errors="replace")

        if payload.get("mimeType") == "text/html":
            body = re.sub(r"<[^>]+>", " ", body)

    return body.strip()


def fetch_emails(service, max_results=50):
    """Fetch email details from Gmail inbox."""

    response = service.users().messages().list(
        userId="me",
        maxResults=max_results,
        q="in:inbox"
    ).execute()

    messages = response.get("messages", [])
    emails = []

    for message in messages:
        details = service.users().messages().get(
            userId="me",
            id=message["id"],
            format="full"
        ).execute()

        headers = details["payload"].get("headers", [])

        email_data = {
            h["name"].lower(): h["value"]
            for h in headers
        }

        emails.append({
            "id": message["id"],
            "sender": email_data.get("from", "Unknown"),
            "subject": email_data.get("subject", "No Subject"),
            "date": email_data.get("date", ""),
            "body": extract_email_body(details["payload"])
        })

    return emails
