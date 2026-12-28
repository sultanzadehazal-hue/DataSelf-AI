import unittest

from app.erp_business_rules import (
    find_duplicate_invoices,
    find_invoice_amount_mismatches,
)


class ERPBusinessRulesTests(unittest.TestCase):
    def test_exact_duplicate_invoice(self):
        rows = [
            {"supplier_id": 101, "invoice_number": "INV-001", "amount": 250},
            {"supplier_id": "101", "invoice_number": " INV-001 ", "amount": "250.00"},
        ]
        self.assertEqual(len(find_duplicate_invoices(rows)), 1)

    def test_same_invoice_different_amount(self):
        rows = [
            {"supplier_id": 101, "invoice_number": "INV-001", "amount": 250},
            {"supplier_id": 101, "invoice_number": "INV-001", "amount": 300},
        ]
        self.assertEqual(len(find_invoice_amount_mismatches(rows)), 1)

    def test_different_suppliers_are_not_duplicates(self):
        rows = [
            {"supplier_id": 101, "invoice_number": "INV-001", "amount": 250},
            {"supplier_id": 202, "invoice_number": "INV-001", "amount": 250},
        ]
        self.assertEqual(find_duplicate_invoices(rows), [])
        self.assertEqual(find_invoice_amount_mismatches(rows), [])

    def test_incomplete_rows_are_skipped(self):
        rows = [{"supplier_id": 101, "invoice_number": "INV-001"}]
        self.assertEqual(find_duplicate_invoices(rows), [])
        self.assertEqual(find_invoice_amount_mismatches(rows), [])


if __name__ == "__main__":
    unittest.main()
