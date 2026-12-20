"""Exercise the real tracker locally with fictional records. No network calls."""
from pathlib import Path
import subprocess
import sys
import json
import tempfile

tracker = Path(__file__).resolve().parent / 'kinshu-gig-finder/scripts/tracker.py'
url = 'https://example.org/jobs/42'


def run(folder, *args):
    p = subprocess.run([sys.executable, str(tracker), *args], check=True,
                       cwd=folder, text=True, capture_output=True)
    return json.loads(p.stdout)


with tempfile.TemporaryDirectory() as folder:
    for source in [url, url + '?utm_source=repost']:
        row = run(folder, 'add', source, 'Palm Studio', 'Video editor',
                  'form', url, '--draft', 'Here is my property reel sample.')
        print(source, '-> lead', row['id'])
    print('Unique leads:', len(run(folder, 'list')))
    print('Reserve:', run(folder, 'reserve', '1')['status'])
    print('No submission:', run(folder, 'resolve', '1', 'blocked', 'Offline demo')['status'])
    print('CSV rows:', run(folder, 'export', 'demo.csv')['rows'])
