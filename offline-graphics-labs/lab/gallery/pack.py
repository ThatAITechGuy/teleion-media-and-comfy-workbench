"""Embed the five original gallery renders in the standalone viewer."""
from pathlib import Path
import base64
import json

root = Path(__file__).resolve().parent
pictures = []
for number in range(5):
    frame = (root / 'frames' / f'gallery-{number}.jpg').read_bytes()
    if not frame.startswith(b'\xff\xd8') or not frame.endswith(b'\xff\xd9'):
        raise ValueError('Incomplete JPEG')
    pictures.append('data:image/jpeg;base64,' + base64.b64encode(frame).decode('ascii'))
text = (root / 'viewer.html').read_text()
assert text.count('__IMAGES__') == 1
temp = root / 'index.stage'
temp.write_text(text.replace('__IMAGES__', json.dumps(pictures, separators=(',', ':'))))
temp.replace(root / 'index.html')
print('Viewer bytes', (root / 'index.html').stat().st_size)
