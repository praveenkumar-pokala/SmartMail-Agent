from __future__ import print_function
import base64
import os.path
from email.message import EmailMessage
from typing import List, Dict

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# Scope allows reading and sending email, and basic label operations.
SCOPES = ["https://www.googleapis.com/auth/gmail.modify"]

def get_gmail_service():
    """Return an authenticated Gmail service client."""
    creds = None
    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
            creds = flow.run_local_server(port=0)
        with open("token.json", "w", encoding="utf-8") as token:
            token.write(creds.to_json())

    service = build("gmail", "v1", credentials=creds)
    return service

def list_recent_emails(max_results: int = 10) -> List[Dict]:
    """Return a list of recent emails with basic metadata.

    Each item has: id, from, subject, date.
    """
    service = get_gmail_service()
    results = service.users().messages().list(
        userId="me",
        maxResults=max_results,
        labelIds=["INBOX"],
    ).execute()
    messages = results.get("messages", [])
    emails: List[Dict] = []

    for m in messages:
        msg = service.users().messages().get(
            userId="me",
            id=m["id"],
            format="metadata",
            metadataHeaders=["From", "Subject", "Date"],
        ).execute()
        headers = {h["name"]: h["value"] for h in msg.get("payload", {}).get("headers", [])}
        emails.append(
            {
                "id": m["id"],
                "from": headers.get("From"),
                "subject": headers.get("Subject"),
                "date": headers.get("Date"),
            }
        )
    return emails

def get_email_body(message_id: str) -> str:
    """Return the plain text body for a specific Gmail message id."""
    service = get_gmail_service()
    msg = service.users().messages().get(
        userId="me",
        id=message_id,
        format="full",
    ).execute()

    payload = msg.get("payload", {})
    data = None

    parts = payload.get("parts", [])
    if parts:
        for part in parts:
            if part.get("mimeType") == "text/plain":
                data = part.get("body", {}).get("data")
                if data:
                    break
    else:
        data = payload.get("body", {}).get("data")

    if not data:
        return ""

    return base64.urlsafe_b64decode(data).decode("utf-8", errors="ignore")

def send_email(to: str, subject: str, body: str):
    """Send an email using Gmail and return the new message id."""
    service = get_gmail_service()
    message = EmailMessage()
    message["To"] = to
    message["Subject"] = subject
    message.set_content(body)

    encoded_message = base64.urlsafe_b64encode(message.as_bytes()).decode()
    create_message = {"raw": encoded_message}

    result = service.users().messages().send(
        userId="me", body=create_message
    ).execute()

    return {"id": result.get("id")}
