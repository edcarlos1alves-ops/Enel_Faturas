import json

from src.config import MANIFEST_PATH


def load_manifest() -> dict:
    if not MANIFEST_PATH.exists():
        return {}
    return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))


def save_manifest(manifest: dict) -> None:
    MANIFEST_PATH.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def mark_processed(manifest: dict, invoice_key: str, filename: str, drive_file_id: str) -> None:
    manifest[invoice_key] = {"filename": filename, "drive_file_id": drive_file_id}
