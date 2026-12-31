from datetime import date
from app.financial_auditor import audit_financial_data


def test_duplicate_invoice_and_negative_amount_are_flagged():
    rows = [
        {"invoice_number": "INV-1", "amount": "100", "status": "open"},
        {"invoice_number": "INV-1", "amount": "-25", "status": "open"},
    ]
    result = audit_financial_data(rows, "en")
    assert result["status"] == "success"
    assert result["total_rows"] == 2
    assert result["severity_counts"]["critical"] == 2
    assert {item["rule"] for item in result["findings"]} >= {"duplicate_invoice", "negative"}


def test_overdue_not_flagged_when_paid():
    rows = [{"amount": "12.50", "due_date": "2020-01-01", "status": "paid"}]
    result = audit_financial_data(rows, "ru", today=date(2026, 1, 1))
    assert all(item["rule"] != "overdue" for item in result["findings"])


def test_overdue_flagged_for_open_item_and_localized():
    rows = [{"amount": "12.50", "due_date": "2020-01-01", "status": "open"}]
    result = audit_financial_data(rows, "az", today=date(2026, 1, 1))
    overdue = next(item for item in result["findings"] if item["rule"] == "overdue")
    assert overdue["title"] == "Mümkün gecikmiş debitor/kreditor borcu"
    assert overdue["rows"] == [1]


def test_empty_rows_returns_localized_error():
    assert audit_financial_data([], "en")["status"] == "error"
