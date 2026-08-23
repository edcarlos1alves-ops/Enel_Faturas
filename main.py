from src.drive_uploader import upload_pdf
from src.emailer import send_invoices_email
from src.enel_scraper import fetch_new_invoices
from src.manifest import load_manifest, mark_processed, save_manifest


def main() -> None:
    manifest = load_manifest()
    already_downloaded = set(manifest.keys())

    new_invoices = fetch_new_invoices(already_downloaded)
    if not new_invoices:
        print("Nenhuma fatura nova encontrada.")
        return

    pdf_paths = []
    for invoice, pdf_path in new_invoices:
        drive_file_id = upload_pdf(pdf_path)
        mark_processed(manifest, invoice.key, pdf_path.name, drive_file_id)
        pdf_paths.append(pdf_path)
        print(f"Baixada e enviada ao Drive: {pdf_path.name}")

    send_invoices_email(pdf_paths)
    save_manifest(manifest)
    print(f"{len(pdf_paths)} fatura(s) nova(s) processada(s) e enviada(s) por e-mail.")


if __name__ == "__main__":
    main()
