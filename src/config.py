import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

ROOT_DIR = Path(__file__).resolve().parent.parent
DOWNLOADS_DIR = ROOT_DIR / "downloads"
STATE_DIR = ROOT_DIR / "state"
MANIFEST_PATH = ROOT_DIR / "manifest.json"
STORAGE_STATE_PATH = STATE_DIR / "storage_state.json"
GOOGLE_CREDENTIALS_PATH = ROOT_DIR / "credentials.json"
GOOGLE_TOKEN_PATH = ROOT_DIR / "token.json"

ENEL_LOGIN = os.environ["ENEL_LOGIN"]
ENEL_PASSWORD = os.environ["ENEL_PASSWORD"]
ENEL_LOGIN_URL = os.environ.get("ENEL_LOGIN_URL", "https://site.enel.com.br/login")

DRIVE_FOLDER_NAME = os.environ.get("DRIVE_FOLDER_NAME", "Faturas Enel")
EMAIL_TO = os.environ.get("EMAIL_TO", "edcarlos1alves@gmail.com")
HEADLESS = os.environ.get("HEADLESS", "false").strip().lower() == "true"

DOWNLOADS_DIR.mkdir(exist_ok=True)
STATE_DIR.mkdir(exist_ok=True)
