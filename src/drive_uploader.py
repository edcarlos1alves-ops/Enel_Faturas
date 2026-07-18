from pathlib import Path

from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

from src.config import DRIVE_FOLDER_NAME
from src.google_auth import get_credentials


def _get_or_create_folder(service, name: str) -> str:
    query = (
        f"name = '{name}' and mimeType = 'application/vnd.google-apps.folder' "
        "and trashed = false"
    )
    results = service.files().list(q=query, fields="files(id, name)").execute()
    files = results.get("files", [])
    if files:
        return files[0]["id"]
    folder = service.files().create(
        body={"name": name, "mimeType": "application/vnd.google-apps.folder"},
        fields="id",
    ).execute()
    return folder["id"]


def upload_pdf(pdf_path: Path) -> str:
    creds = get_credentials()
    service = build("drive", "v3", credentials=creds)
    folder_id = _get_or_create_folder(service, DRIVE_FOLDER_NAME)
    media = MediaFileUpload(str(pdf_path), mimetype="application/pdf")
    file = service.files().create(
        body={"name": pdf_path.name, "parents": [folder_id]},
        media_body=media,
        fields="id",
    ).execute()
    return file["id"]
