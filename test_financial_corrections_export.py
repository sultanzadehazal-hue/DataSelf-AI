from io import BytesIO

from fastapi.testclient import TestClient
from openpyxl import load_workbook

import app.main as main


def test_approved_corrections_download_as_xlsx_and_keep_columns(monkeypatch):
    audit_result = {
        "source_rows": [
            {
                "invoice_number": " INV-2009 ",
                "amount": " 950.00 ",
                "due_date": "2027-01-04T00:00:00",
                "status": "OPEN",
            }
        ],
        "correction_proposals": [
            {
                "id": "trim-1-invoice_number",
                "row": 1,
                "column": "invoice_number",
                "old_value": " INV-2009 ",
                "new_value": "INV-2009",
            },
            {
                "id": "amount-1-amount",
                "row": 1,
                "column": "amount",
                "old_value": " 950.00 ",
                "new_value": "950.00",
            },
        ],
    }
    monkeypatch.setattr(
        main,
        "get_financial_audit",
        lambda audit_id: {"id": audit_id, "result": audit_result},
    )

    with TestClient(main.app) as client:
        response = client.post(
            "/api/financial-audit/approve-corrections",
            json={
                "audit_id": 123,
                "proposal_ids": ["trim-1-invoice_number", "amount-1-amount"],
            },
        )

    assert response.status_code == 200
    assert "spreadsheetml.sheet" in response.headers["content-type"]
    assert response.headers["x-approved-corrections"] == "2"
    assert response.headers["content-disposition"].endswith('.xlsx"')

    workbook = load_workbook(BytesIO(response.content), data_only=True)
    sheet = workbook["Corrected_Data"]
    assert [cell.value for cell in sheet[1]] == [
        "invoice_number", "amount", "due_date", "status"
    ]
    assert sheet[2][0].value == "INV-2009"
    assert float(sheet[2][1].value) == 950.0
    assert sheet[2][2].value.isoformat() == "2027-01-04T00:00:00"
    assert sheet[2][3].value == "OPEN"
