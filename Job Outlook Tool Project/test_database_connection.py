import hashlib
from pathlib import Path
import shutil
import tempfile
import unittest

from app import app
from db import DB_PATH
from import_data import load_csv
from queries import get_outlook


class DatabaseConnectionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / 'database.sqlite'
        shutil.copy2(DB_PATH, self.path)
        self.previous_path = app.config['DATABASE_PATH']
        self.addCleanup(app.config.update, DATABASE_PATH=self.previous_path)
        app.config.update(TESTING=True, DATABASE_PATH=self.path)
        self.client = app.test_client()

    def test_committed_starter_database_opens_without_modification(self):
        before = hashlib.sha256(self.path.read_bytes()).digest()
        rows = get_outlook(path=self.path)
        self.assertEqual(len(rows), 2)
        self.assertIsNone(rows[0]['base_year'])
        self.assertIsNone(rows[0]['wage_year'])
        page = self.client.get('/')
        self.assertEqual(page.status_code, 200)
        self.assertIn(b'$105,920', page.data)
        self.assertIn(b'$114,090', page.data)
        self.assertIn(b'do not include projection or wage dates', page.data)
        self.assertEqual(hashlib.sha256(self.path.read_bytes()).digest(), before)

    def test_state_and_search_filters(self):
        for state, included, excluded in [('IN', b'$105,920', b'$114,090'),
                                           ('OH', b'$114,090', b'$105,920')]:
            page = self.client.get('/', query_string={'state': state, 'q': 'Software'})
            self.assertEqual(page.status_code, 200)
            self.assertIn(included, page.data)
            self.assertNotIn(excluded, page.data)
        self.assertIn(b'No matching records', self.client.get('/?q=Unknown').data)
        self.assertEqual(self.client.get('/?state=CA').status_code, 400)

    def test_literal_search_and_selected_occupation(self):
        self.assertEqual(get_outlook(title="'; DROP TABLE occupations;--", path=self.path), [])
        page = self.client.get('/', query_string={'state': 'OH', 'jobs': 'Software Developers'})
        self.assertEqual(page.status_code, 200)
        self.assertIn(b'value="Software Developers" selected', page.data)

    def test_current_schema_still_works(self):
        current = Path(self.temp.name) / 'current.sqlite'
        load_csv(path=current)
        rows = get_outlook(path=current)
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]['base_year'], 2024)
        app.config['DATABASE_PATH'] = current
        self.assertEqual(self.client.get('/').status_code, 200)


if __name__ == '__main__':
    unittest.main()
