from decimal import Decimal, InvalidOperation


MESSAGES = {
    "ru": {
        "duplicate": "Обнаружен точный дубликат счета",
        "mismatch": "Одинаковый номер счета имеет разные суммы",
    },
    "en": {
        "duplicate": "An exact duplicate invoice was detected",
        "mismatch": "The same invoice number has different amounts",
    },
    "az": {
        "duplicate": "Fakturanın dəqiq təkrarı aşkar edildi",
        "mismatch": "Eyni faktura nömrəsi üçün fərqli məbləğlər aşkar edildi",
    },
}


def get_messages(language="ru"):
    return MESSAGES.get(language, MESSAGES["ru"])


def _clean_identifier(value):
    if value is None:
        return None
    value = str(value).strip()
    return value or None


def _clean_amount(value):
    if value is None or str(value).strip() == "":
        return None
    try:
        return Decimal(str(value).strip()).normalize()
    except (InvalidOperation, ValueError):
        return str(value).strip()


def _invoice_values(row):
    supplier_id = _clean_identifier(row.get("supplier_id"))
    invoice_number = _clean_identifier(row.get("invoice_number"))
    amount = _clean_amount(row.get("amount"))
    return supplier_id, invoice_number, amount


def find_duplicate_invoices(rows, language="ru"):
    seen_invoices = set()
    duplicates = []
    messages = get_messages(language)

    for row in rows:
        supplier_id, invoice_number, amount = _invoice_values(row)
        if supplier_id is None or invoice_number is None or amount is None:
            continue

        invoice_key = (supplier_id, invoice_number, amount)
        if invoice_key in seen_invoices:
            duplicates.append({
                "supplier_id": supplier_id,
                "invoice_number": invoice_number,
                "amount": row.get("amount"),
                "message": messages["duplicate"],
            })
        else:
            seen_invoices.add(invoice_key)

    return duplicates


def find_invoice_amount_mismatches(rows, language="ru"):
    seen_invoices = {}
    mismatches = []
    messages = get_messages(language)

    for row in rows:
        supplier_id, invoice_number, amount = _invoice_values(row)
        if supplier_id is None or invoice_number is None or amount is None:
            continue

        invoice_key = (supplier_id, invoice_number)
        if invoice_key in seen_invoices:
            previous_amount = seen_invoices[invoice_key]
            if previous_amount != amount:
                mismatches.append({
                    "supplier_id": supplier_id,
                    "invoice_number": invoice_number,
                    "first_amount": str(previous_amount),
                    "second_amount": row.get("amount"),
                    "message": messages["mismatch"],
                })
        else:
            seen_invoices[invoice_key] = amount

    return mismatches
