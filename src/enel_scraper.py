"""
Automacao de login e download de faturas no site.enel.com.br via Playwright.

Os seletores abaixo (SELECTORS) sao um ponto de partida e quase certamente vao
precisar de ajuste: este ambiente de desenvolvimento nao tem acesso de rede ao
site da Enel, entao o fluxo nunca foi testado contra a pagina real. Rode com
INSPECT=true (ver README) para abrir o Playwright Inspector e corrigir os
seletores olhando o DOM de verdade.
"""
import re
from dataclasses import dataclass
from pathlib import Path

from playwright.sync_api import Page, sync_playwright

from src.config import (
    DOWNLOADS_DIR,
    ENEL_LOGIN,
    ENEL_LOGIN_URL,
    ENEL_PASSWORD,
    HEADLESS,
    STORAGE_STATE_PATH,
)

SELECTORS = {
    "login_input": "input[name='login'], input[type='email']",
    "password_input": "input[name='password'], input[type='password']",
    "submit_button": "button[type='submit']",
    "invoices_link": "text=Faturas",
    "invoice_row": "[data-testid='invoice-row'], .invoice-list-item",
    "invoice_month": ".invoice-month, [data-testid='invoice-month']",
    "invoice_value": ".invoice-value, [data-testid='invoice-value']",
    "invoice_download_button": "text=Baixar PDF, text=2ª via",
}


@dataclass
class Invoice:
    key: str
    month_label: str
    value_label: str


def _month_to_iso(month_label: str) -> str:
    numeric = re.search(r"(\d{1,2})[/-](\d{4})", month_label)
    if numeric:
        month_num, year = numeric.groups()
        return f"{year}-{int(month_num):02d}"

    months = {
        "jan": "01", "fev": "02", "mar": "03", "abr": "04",
        "mai": "05", "jun": "06", "jul": "07", "ago": "08",
        "set": "09", "out": "10", "nov": "11", "dez": "12",
    }
    named = re.search(r"([a-zA-Zç]+)\D*(\d{4})", month_label)
    if named:
        month_num = months.get(named.group(1).lower()[:3])
        if month_num:
            return f"{named.group(2)}-{month_num}"

    return re.sub(r"\W+", "-", month_label.strip())


def _value_to_filename_fragment(value_label: str) -> str:
    cleaned = re.sub(r"[^\d,\.]", "", value_label)
    if "," in cleaned:
        cleaned = cleaned.replace(".", "").replace(",", ".")
    return cleaned or "0.00"


def build_filename(month_label: str, value_label: str) -> str:
    return f"Enel_{_month_to_iso(month_label)}_{_value_to_filename_fragment(value_label)}.pdf"


def login(page: Page) -> None:
    page.goto(ENEL_LOGIN_URL)
    if page.locator(SELECTORS["invoices_link"]).count() > 0:
        return  # sessao restaurada via storage_state, ja logado
    page.locator(SELECTORS["login_input"]).first.fill(ENEL_LOGIN)
    page.locator(SELECTORS["password_input"]).first.fill(ENEL_PASSWORD)
    page.locator(SELECTORS["submit_button"]).first.click()
    page.wait_for_load_state("networkidle")


def go_to_invoices(page: Page) -> None:
    page.locator(SELECTORS["invoices_link"]).first.click()
    page.wait_for_load_state("networkidle")


def list_invoices(page: Page) -> list[Invoice]:
    rows = page.locator(SELECTORS["invoice_row"])
    invoices = []
    for i in range(rows.count()):
        row = rows.nth(i)
        month_label = row.locator(SELECTORS["invoice_month"]).first.inner_text().strip()
        value_label = row.locator(SELECTORS["invoice_value"]).first.inner_text().strip()
        key = f"{_month_to_iso(month_label)}_{_value_to_filename_fragment(value_label)}"
        invoices.append(Invoice(key=key, month_label=month_label, value_label=value_label))
    return invoices


def download_invoice(page: Page, index: int, invoice: Invoice) -> Path:
    row = page.locator(SELECTORS["invoice_row"]).nth(index)
    with page.expect_download() as download_info:
        row.locator(SELECTORS["invoice_download_button"]).first.click()
    download = download_info.value
    filename = build_filename(invoice.month_label, invoice.value_label)
    dest_path = DOWNLOADS_DIR / filename
    download.save_as(dest_path)
    return dest_path


def fetch_new_invoices(already_downloaded_keys: set[str]) -> list[tuple[Invoice, Path]]:
    """Faz login, lista as faturas disponiveis e baixa apenas as que ainda nao
    estao em already_downloaded_keys. Retorna pares (Invoice, caminho do PDF)."""
    results: list[tuple[Invoice, Path]] = []
    with sync_playwright() as p:
        storage_state = str(STORAGE_STATE_PATH) if STORAGE_STATE_PATH.exists() else None
        browser = p.chromium.launch(headless=HEADLESS)
        context = browser.new_context(
            storage_state=storage_state, accept_downloads=True
        )
        page = context.new_page()
        login(page)
        go_to_invoices(page)
        invoices = list_invoices(page)
        for i, invoice in enumerate(invoices):
            if invoice.key in already_downloaded_keys:
                continue
            path = download_invoice(page, i, invoice)
            results.append((invoice, path))
        context.storage_state(path=str(STORAGE_STATE_PATH))
        browser.close()
    return results
