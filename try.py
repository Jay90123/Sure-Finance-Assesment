import pdfplumber
import re
from pprint import pprint


PDF_PATH = "sample_statement.pdf"


def extract_text(pdf_path):
    text = ""
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text


def extract_card_last_4(text):
    match = re.search(r"Account\s+Number\s*:\s*\d+-\d+-(\d{4})", text)
    return match.group(1) if match else None


def extract_billing_cycle(text):
    match = re.search(
        r"Opening/Closing\s+Date\s+(\d{2}/\d{2}/\w+)\s*[–-]\s*(\d{2}/\d{2}/\w+)",
        text
    )
    if match:
        return f"{match.group(1)} - {match.group(2)}"
    return None


def extract_due_date(text):
    match = re.search(r"Payment\s+Due\s+Date\s*:\s*([\d/]+)", text)
    return match.group(1) if match else None


def extract_total_balance(text):
    match = re.search(r"New\s+Balance\s*[:$]\s*\$?([\d,]+\.\d{2})", text)
    return match.group(1) if match else None


def extract_transaction_info(text):
    transactions = {}

    patterns = {
        "Purchases": r"Purchases\s*\$([\d,]+\.\d{2})",
        "Payments/Credits": r"Payment,\s*Credits\s*-\$([\d,]+\.\d{2})",
        "Interest Charged": r"Interest\s+Charged\s*\$([\d,]+\.\d{2})"
    }

    for key, pattern in patterns.items():
        match = re.search(pattern, text)
        if match:
            transactions[key] = match.group(1)

    return transactions


def extract_card_variant(text):
    # Card variant is NOT present in this sample PDF
    # Real statements may include: Gold / Platinum / Rewards / etc.
    return "Not Available"


def parse_statement(pdf_path):
    text = extract_text(pdf_path)

    data = {
        "card_variant": extract_card_variant(text),
        "card_last_4_digits": extract_card_last_4(text),
        "billing_cycle": extract_billing_cycle(text),
        "payment_due_date": extract_due_date(text),
        "total_balance": extract_total_balance(text),
        "transaction_info": extract_transaction_info(text)
    }

    return data


if __name__ == "__main__":
    result = parse_statement(PDF_PATH)

    print("\n--- Extracted Statement Data ---\n")
    pprint(result)
