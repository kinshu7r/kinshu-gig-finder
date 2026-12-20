"""Offline CLI tests. Every test uses a fresh temporary database."""
import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parent / 'kinshu-gig-finder/scripts/tracker.py'
URL = 'https://example.org/editor?id=73'


class TrackerTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)

    def cli(self, *args, error=False):
        p = subprocess.run([sys.executable, str(SCRIPT), *args], cwd=self.folder,
                           capture_output=True, text=True, encoding='utf-8')
        if error:
            self.assertNotEqual(p.returncode, 0)
            return p.stderr
        self.assertEqual(p.returncode, 0, p.stderr)
        return json.loads(p.stdout)

    def add(self, source=URL, draft='Sample pitch'):
        return self.cli('add', source, 'Studio', 'Editor', 'form', URL, '--draft', draft)

    def test_tracking_links(self):
        self.add()
        self.add(URL + '&utm_campaign=demo&fbclid=abc#top', '')
        rows = self.cli('list')
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['draft'], 'Sample pitch')

    def test_distinct_ids(self):
        self.add()
        self.assertNotEqual(self.add(URL + '4')['id'], 1)

    def test_invalid_sources(self):
        for url in ['file:///test', 'https://user@example.org', 'no-host']:
            self.cli('add', url, 'Studio', 'Editor', 'unknown', error=True)
        self.assertEqual(self.cli('list'), [])

    def test_missing_channel(self):
        self.cli('add', URL, 'Studio', 'Editor', 'unknown')
        self.cli('reserve', '1', error=True)

    def test_blank_pitch(self):
        self.add(draft='  ')
        self.cli('reserve', '1', error=True)

    def test_double_reservation(self):
        self.add()
        self.assertEqual(self.cli('reserve', '1')['status'], 'needs_check')
        self.cli('reserve', '1', error=True)

    def test_require_evidence(self):
        self.add()
        self.cli('resolve', '1', 'sent', 'skip', error=True)
        self.cli('reserve', '1')
        self.cli('resolve', '1', 'sent', ' ', error=True)

    def test_recover_blocked(self):
        self.add()
        self.cli('reserve', '1')
        self.cli('resolve', '1', 'blocked', 'Offline')
        self.cli('reserve', '1', error=True)
        self.assertEqual(self.cli('resolve', '1', 'draft', 'Verified no send')['status'], 'draft')

    def test_sent_record_preserved(self):
        self.add()
        self.cli('reserve', '1')
        self.cli('resolve', '1', 'sent', 'Simulated receipt')
        self.assertEqual(self.add(draft='Changed')['draft'], 'Sample pitch')
        self.cli('reserve', '1', error=True)

    def test_export(self):
        self.add(draft=' =1+1')
        self.assertEqual(self.cli('export', 'out.csv')['rows'], 1)
        self.cli('export', 'out.csv', error=True)
        with (self.folder / 'out.csv').open(encoding='utf-8', newline='') as f:
            self.assertEqual(next(csv.DictReader(f))['draft'], "' =1+1")


if __name__ == '__main__':
    unittest.main()
