
from .erp_business_rules import (
    find_duplicate_invoices,
    find_invoice_amount_mismatches
)


MESSAGES = {
    "ru": {
        "missing": "В колонке {column} обнаружены пропуски",
        "duplicates": "Обнаружено повторяющихся строк: {count}",
        "negative": "Обнаружено отрицательное значение {value} в колонке {column}",
        "zero": "Обнаружена нулевая сумма в колонке {column}"
    },
    "en": {
        "missing": "Missing values detected in column {column}",
        "duplicates": "Duplicate rows detected: {count}",
        "negative": "Negative value {value} detected in column {column}",
        "zero": "Zero amount detected in column {column}"
    },
    "az": {
        "missing": "{column} sütununda boş dəyərlər aşkar edildi",
        "duplicates": "Təkrarlanan sətirlərin sayı: {count}",
        "negative": "{column} sütununda mənfi {value} dəyəri aşkar edildi",
        "zero": "{column} sütununda sıfır məbləğ aşkar edildi"
    }
}


def generate_diagnostics(analysis, rows=None, language="ru"):
    issues = []

    messages = MESSAGES.get(language, MESSAGES["ru"])

    # 1. Проверка пропущенных значений
    empty_values = analysis.get("empty_values", {})

    for column, count in empty_values.items():
        if count > 0:
            severity = "critical" if count >= 5 else "warning"

            issues.append({
                "type": "missing_values",
                "column": column,
                "count": count,
                "severity": severity,
                "message": messages["missing"].format(
                    column=column
                )
            })

    # 2. Проверка повторяющихся строк
    duplicate_count = analysis.get("duplicate_rows", 0)

    if duplicate_count > 0:
        issues.append({
            "type": "duplicate_rows",
            "count": duplicate_count,
            "severity": "warning",
            "message": messages["duplicates"].format(
                count=duplicate_count
            )
        })

    # 3. Проверка отрицательных значений
    negative_values = analysis.get("negative_values", {})

    for column, problems in negative_values.items():
        for problem in problems:
            issues.append({
                "type": "negative_value",
                "column": column,
                "row": problem["row"],
                "value": problem["value"],
                "severity": "warning",
                "message": messages["negative"].format(
                    value=problem["value"],
                    column=column
                )
            })

    # 4. Проверка нулевых сумм
    zero_values = analysis.get("zero_values", {})

    for column, problems in zero_values.items():
        for problem in problems:
            issues.append({
                "type": "zero_value",
                "column": column,
                "row": problem["row"],
                "value": problem["value"],
                "severity": "warning",
                "message": messages["zero"].format(
                    column=column
                )
            })

    # 5. Проверка точных дубликатов счетов
    if rows is not None:
        invoice_duplicates = find_duplicate_invoices(
            rows,
            language=language
        )

        for duplicate in invoice_duplicates:
            issues.append({
                "type": "duplicate_invoice",
                "supplier_id": duplicate["supplier_id"],
                "invoice_number": duplicate["invoice_number"],
                "amount": duplicate["amount"],
                "severity": "critical",
                "message": duplicate["message"]
            })

        # 6. Проверка разных сумм одного счета
        amount_mismatches = find_invoice_amount_mismatches(
            rows,
            language=language
        )

        for mismatch in amount_mismatches:
            issues.append({
                "type": "invoice_amount_mismatch",
                "supplier_id": mismatch["supplier_id"],
                "invoice_number": mismatch["invoice_number"],
                "first_amount": mismatch["first_amount"],
                "second_amount": mismatch["second_amount"],
                "severity": "warning",
                "message": mismatch["message"]
            })

    return issues
