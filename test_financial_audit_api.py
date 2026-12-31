from datetime import datetime
from io import BytesIO

from fastapi.testclient import TestClient
from openpyxl import Workbook

from app.main import app


def test_financial_audit_xlsx_with_excel_dates_is_json_serializable():
    workbook = Workbook()
    sheet = workbook.active
    sheet.append(["invoice_number", "amount", "due_date", "status"])
    sheet.append(["INV-1", 125.50, datetime(2025, 1, 15), "open"])
    sheet.append(["INV-1", -25, datetime(2025, 1, 16), "open"])
    content = BytesIO()
    workbook.save(content)
    content.seek(0)

    with TestClient(app) as client:
        response = client.post(
            "/api/financial-audit/file",
            files={"file": ("audit.xlsx", content, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")},
            data={"language": "en"},
        )

    assert response.status_code == 200
    result = response.json()
    assert result["status"] == "success"
    assert result["total_rows"] == 2
    assert result["audit_id"] > 0
    assert result["source_rows"][0]["due_date"].startswith("2025-01-15")
