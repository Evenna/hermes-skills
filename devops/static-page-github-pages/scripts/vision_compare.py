"""Compare an implementation screenshot against a design mockup with the profile's vision model.

Usage:
  python3 vision_compare.py IMPL.png [MOCKUP.png|-] ["extra note, e.g. what is intentionally different"]

Reads base_url/api_key from ~/.hermes/profiles/yiwen/config.yaml (model section) and calls
/chat/completions with both images. Prints up to 8 prioritized visual bugs in Chinese.
Use system python3 (needs requests, PyYAML, Pillow). Keep max_tokens high (2000): at 700 replies get cut mid-bullet.
One screenshot per call; loop over screens yourself.
"""
import base64, io, sys, yaml, requests
from PIL import Image

c = yaml.safe_load(open('/root/.hermes/profiles/yiwen/config.yaml'))['model']
BASE, KEY, MODEL = c['base_url'].rstrip('/'), c['api_key'], c.get('default') or c.get('model') or 'claude-opus-5-5'


def enc(p):
    im = Image.open(p).convert('RGB'); im.thumbnail((1440, 1440))
    b = io.BytesIO(); im.save(b, 'JPEG', quality=85)
    return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()


impl = sys.argv[1]
mock = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] != '-' else None
note = sys.argv[3] if len(sys.argv) > 3 else ''
content = [{'type': 'text', 'text': 'IMAGE A = implementation screenshot of a web app.'},
           {'type': 'image_url', 'image_url': {'url': enc(impl)}}]
if mock:
    content += [{'type': 'text', 'text': 'IMAGE B = design mockup target.'},
                {'type': 'image_url', 'image_url': {'url': enc(mock)}}]
content.append({'type': 'text', 'text': 'List concrete visual bugs in IMAGE A' + (' and notable deviations from IMAGE B' if mock else '') +
                ': overlapping/clipped elements, empty or broken images, truncated names, unreadable text, broken layout, '
                'awkward empty areas, misalignment, decorative lines crossing text. ' + note +
                ' Max 8 terse bullets, most important first. Chinese.'})
r = requests.post(f'{BASE}/chat/completions', headers={'Authorization': f'Bearer {KEY}'},
                  json={'model': MODEL, 'max_tokens': 2000, 'messages': [{'role': 'user', 'content': content}]}, timeout=240)
t = r.json()['choices'][0]['message']['content']
print(t if isinstance(t, str) else ''.join(x.get('text', '') for x in t))
