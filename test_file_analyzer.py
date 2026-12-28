import tempfile
import unittest
from pathlib import Path

import pandas as pd

from app.file_analyzer import analyze_file


class FileAnalyzerTests(unittest.TestCase):
    def test_csv_analysis(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'invoices.csv'
            path.write_text(
                'supplier_id,invoice_number,amount\n1,INV-1,100\n1,INV-1,100\n',
                encoding='utf-8',
            )
            result = analyze_file(path, 'ru')
            self.assertEqual(result['status'], 'success')
            self.assertEqual(result['analysis']['total_rows'], 2)
            self.assertTrue(any(x['type'] == 'duplicate_invoice' for x in result['diagnostics']))

    def test_semicolon_csv_and_cyrillic(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'data.csv'
            path.write_text('поставщик;сумма\nТест;10\n', encoding='utf-8-sig')
            result = analyze_file(path, 'ru')
            self.assertEqual(result['status'], 'success')
            self.assertEqual(result['analysis']['total_columns'], 2)

    def test_xlsx_analysis(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'data.xlsx'
            pd.DataFrame([{'supplier_id': 1, 'invoice_number': 'A-1', 'amount': 10}]).to_excel(path, index=False)
            result = analyze_file(path, 'en')
            self.assertEqual(result['status'], 'success')
            self.assertEqual(result['analysis']['total_rows'], 1)

    def test_unsupported_extension(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'data.txt'
            path.write_text('hello', encoding='utf-8')
            result = analyze_file(path, 'az')
            self.assertEqual(result['status'], 'error')


if __name__ == '__main__':
    unittest.main()
