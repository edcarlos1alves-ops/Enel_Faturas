import base64
from email.mime.application import MIMEApplication
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path

from googleapiclient.discovery import build

from src.config import EMAIL_TO
from src.google_auth import get_credentials


def send_invoices_email(pdf_paths: list[Path]) -> None:
    creds = get_credentials()
    service = build("gmail", "v1", credentials=creds)

    message = MIMEMultipart()
    message["to"] = EMAIL_TO
    message["subject"] = f"Faturas Enel novas ({len(pdf_paths)})"
    body = "Faturas baixadas nesta execucao:\n\n" + "\n".join(
        p.name for p in pdf_paths
    )
    message.attach(MIMEText(body))

    for pdf_path in pdf_paths:
        part = MIMEApplication(pdf_path.read_bytes(), _subtype="pdf")
        part.add_header("Content-Disposition", "attachment", filename=pdf_path.name)
        message.attach(part)

    raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
    service.users().messages().send(userId="me", body={"raw": raw}).execute()
