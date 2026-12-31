import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from app import db
from app.main import app


class APITests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / 'dataself_test.db'
        self.db_patch = patch.object(db, 'DB_PATH', self.db_path)
        self.db_patch.start()
        self.client_context = TestClient(app)
        self.client = self.client_context.__enter__()

    def tearDown(self):
        self.client_context.__exit__(None, None, None)
        self.db_patch.stop()
        self.temp_dir.cleanup()

    def test_status_and_home(self):
        self.assertEqual(self.client.get('/').status_code, 200)
        status = self.client.get('/api/status')
        self.assertEqual(status.status_code, 200)
        self.assertEqual(status.json()['version'], '1.3.3')

    def test_upload_and_history_include_analysis(self):
        csv = (
            b'supplier_id,invoice_number,amount\n'
            b'1,INV-1,100\n'
            b'1,INV-1,100\n'
        )
        response = self.client.post(
            '/api/diagnostics/file',
            files={'file': ('invoices.csv', csv, 'text/csv')},
            data={'language': 'ru'},
        )
        self.assertEqual(response.status_code, 200, response.text)
        payload = response.json()
        self.assertEqual(payload['file_name'], 'invoices.csv')

        detail = self.client.get(
            f"/api/diagnostics/history/{payload['diagnostic_id']}"
        )
        self.assertEqual(detail.status_code, 200)
        self.assertEqual(detail.json()['analysis']['total_rows'], 2)
        self.assertTrue(detail.json()['data'])

    def test_chat_demo_mode(self):
        response = self.client.post(
            '/api/chat',
            json={'message': 'Hello', 'language': 'en', 'chat_id': 'default'},
        )
        self.assertEqual(response.status_code, 200, response.text)
        self.assertIn('local mode', response.json()['reply'].lower())

    def test_chat_ignores_stale_optional_diagnostic_id(self):
        response = self.client.post(
            '/api/chat',
            json={
                'message': 'What is the P2P cycle?',
                'language': 'en',
                'chat_id': 'default',
                'diagnostic_id': 999999,
            },
        )
        self.assertEqual(response.status_code, 200, response.text)
        self.assertIn('Procure-to-Pay', response.json()['reply'])

    def test_chat_lifecycle_and_default_chat_protection(self):
        created = self.client.post('/api/chats', json={'title': 'ERP review'})
        self.assertEqual(created.status_code, 200, created.text)
        chat_id = created.json()['chat_id']

        listed = self.client.get('/api/chats').json()['chats']
        self.assertTrue(any(item['id'] == chat_id for item in listed))

        renamed = self.client.patch(
            f'/api/chats/{chat_id}', json={'title': 'Invoice audit'}
        )
        self.assertEqual(renamed.status_code, 200, renamed.text)
        self.assertEqual(renamed.json()['title'], 'Invoice audit')

        deleted = self.client.delete(f'/api/chats/{chat_id}')
        self.assertEqual(deleted.status_code, 200, deleted.text)
        self.assertEqual(self.client.delete('/api/chats/default').status_code, 400)

    def test_memory_edit_search_and_delete(self):
        from app.memory import save_memory

        save_memory('important', 'DataSelf project milestone')
        found = self.client.get(
            '/api/memories/search', params={'keyword': 'milestone'}
        )
        self.assertEqual(found.status_code, 200)
        memory_id = found.json()['memories'][0]['id']

        updated = self.client.put(
            f'/api/memories/{memory_id}',
            params={'content': 'DataSelf v1.0 completed'},
        )
        self.assertEqual(updated.status_code, 200, updated.text)
        self.assertIn(
            'completed',
            self.client.get('/api/memories').text
        )

        deleted = self.client.delete(f'/api/memories/{memory_id}')
        self.assertEqual(deleted.status_code, 200, deleted.text)
        self.assertEqual(
            self.client.delete('/api/memories/99999').status_code, 404
        )

    def test_oracle_error_lookup_supports_all_languages(self):
        for language, expected in (
            ('ru', 'значение'),
            ('en', 'number'),
            ('az', 'ədədi'),
        ):
            response = self.client.get(
                '/api/diagnostics/oracle/ORA-01722',
                params={'language': language},
            )
            self.assertEqual(response.status_code, 200, response.text)
            self.assertIn(expected.lower(), response.text.lower())

    def test_upload_rejects_unsupported_and_empty_files(self):
        unsupported = self.client.post(
            '/api/diagnostics/file',
            files={'file': ('notes.txt', b'hello', 'text/plain')},
            data={'language': 'en'},
        )
        self.assertEqual(unsupported.status_code, 400)

        empty = self.client.post(
            '/api/diagnostics/file',
            files={'file': ('empty.csv', b'', 'text/csv')},
            data={'language': 'en'},
        )
        self.assertEqual(empty.status_code, 400)

    def test_upload_rejects_files_over_size_limit(self):
        oversized = b'a' * (20 * 1024 * 1024 + 1)
        response = self.client.post(
            '/api/diagnostics/file',
            files={'file': ('large.csv', oversized, 'text/csv')},
            data={'language': 'en'},
        )
        self.assertEqual(response.status_code, 413)

    def test_diagnostic_messages_and_history_follow_selected_language(self):
        csv = (
            b'supplier_id,invoice_number,amount\n'
            b'1,INV-1,100\n'
            b'1,INV-1,100\n'
            b'2,INV-2,\n'
        )
        cases = {
            'ru': 'Обнаружено повторяющихся строк',
            'en': 'Duplicate rows detected',
            'az': 'Təkrarlanan sətirlərin sayı',
        }
        diagnostic_ids = {}
        for language, expected in cases.items():
            response = self.client.post(
                '/api/diagnostics/file',
                files={'file': ('localized.csv', csv, 'text/csv')},
                data={'language': language},
            )
            self.assertEqual(response.status_code, 200, response.text)
            payload = response.json()
            messages = ' '.join(item['message'] for item in payload['diagnostics'])
            self.assertIn(expected, messages)
            diagnostic_ids[language] = payload['diagnostic_id']

        # A saved record must be reopened with a newly generated explanation
        # in the currently selected language, not its original upload language.
        opened = self.client.get(
            f"/api/diagnostics/history/{diagnostic_ids['az']}?language=en"
        )
        self.assertEqual(opened.status_code, 200, opened.text)
        self.assertEqual(opened.json()['language'], 'en')
        self.assertIn('local mode', opened.json()['ai_analysis'].lower())


if __name__ == '__main__':
    unittest.main()
