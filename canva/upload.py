"""POST a local file's raw bytes to a Canva single-use upload URL (from the create-upload-url tool).
Usage: python canva/upload.py <file> <upload_url>     -> prints status + response JSON, appends to canva/upload_log.jsonl
"""
import json, sys, time, requests
from pathlib import Path

f, url = sys.argv[1], sys.argv[2]
r = requests.post(url, data=Path(f).read_bytes(), headers={'Content-Type': 'application/octet-stream'}, timeout=600)
print(r.status_code); print(r.text[:3000])
with open(Path(__file__).parent / 'upload_log.jsonl', 'a', encoding='utf-8') as log:
    log.write(json.dumps({'t': time.strftime('%Y-%m-%d %H:%M:%S'), 'file': f, 'bytes': Path(f).stat().st_size,
                          'status': r.status_code, 'response': r.text[:3000]}) + '\n')
