"""Conservative, human-approved financial data correction proposals."""
from decimal import Decimal, InvalidOperation

AMOUNT_COLUMNS = {"amount", "invoice_amount", "payment_amount", "total", "value", "сумма", "сумма платежа", "сумма счета"}

def build_correction_proposals(rows, language="ru"):
    proposals = []
    reasons = {
        "trim_whitespace": {
            "ru": "Удалить пробелы в начале и конце значения.",
            "en": "Remove leading and trailing whitespace.",
            "az": "Dəyərin əvvəlindəki və sonundakı boşluqları silin."
        },
        "normalize_amount_format": {
            "ru": "Нормализовать формат числа без изменения математического значения.",
            "en": "Normalize number formatting without changing its mathematical value.",
            "az": "Riyazi qiyməti dəyişmədən rəqəm formatını normallaşdırın."
        }
    }
    for row_number, row in enumerate(rows, start=1):
        for column, value in row.items():
            if not isinstance(value, str) or not value.strip():
                continue
            trimmed = value.strip()
            if trimmed != value:
                proposals.append({"id": f"trim-{row_number}-{column}", "row": row_number,
                    "column": str(column), "old_value": value, "new_value": trimmed,
                    "kind": "trim_whitespace", "reason": reasons["trim_whitespace"].get(language, reasons["trim_whitespace"]["ru"])})
            if str(column).strip().lower() in AMOUNT_COLUMNS:
                candidate = trimmed.replace(" ", "")
                if "," in candidate and "." not in candidate:
                    candidate = candidate.replace(",", ".")
                try:
                    number = Decimal(candidate)
                    normalized = format(number, "f")
                    if number.is_finite() and normalized != value:
                        proposals.append({"id": f"amount-{row_number}-{column}", "row": row_number,
                            "column": str(column), "old_value": value, "new_value": normalized,
                            "kind": "normalize_amount_format", "reason": reasons["normalize_amount_format"].get(language, reasons["normalize_amount_format"]["ru"])})
                except (InvalidOperation, ValueError):
                    pass
    # A row/column can have both whitespace and numeric-format proposals; keep only the
    # final normalized value to avoid conflicting selections.
    by_cell = {}
    for item in proposals:
        by_cell[(item["row"], item["column"])] = item
    return list(by_cell.values())
