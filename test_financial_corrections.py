from app.financial_corrections import build_correction_proposals


def test_proposes_whitespace_trim_without_changing_source():
    rows = [{"invoice_number": " INV-1 ", "amount": "100"}]
    proposals = build_correction_proposals(rows, "ru")
    assert any(x["column"] == "invoice_number" and x["new_value"] == "INV-1" for x in proposals)
    assert rows[0]["invoice_number"] == " INV-1 "


def test_proposes_numeric_format_normalization_only_when_value_is_equivalent():
    rows = [{"amount": " 12,50 "}]
    proposals = build_correction_proposals(rows, "en")
    amount = next(x for x in proposals if x["column"] == "amount")
    assert amount["new_value"] == "12.50"
    assert rows[0]["amount"] == " 12,50 "


def test_does_not_guess_financial_business_corrections():
    rows = [{"amount": "-250", "invoice_number": "INV-1"}]
    proposals = build_correction_proposals(rows, "az")
    assert proposals == []
