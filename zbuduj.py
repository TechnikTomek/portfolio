#!/usr/bin/env python3
"""Buduje stronę z ~/portfolio.html: duże obrazki z base64 trafiają do img/*.webp (wymaga cwebp)."""
import base64, hashlib, os, re, subprocess, sys, tempfile
src = os.path.expanduser(sys.argv[1] if len(sys.argv) > 1 else '~/portfolio.html')
here = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(here, 'img'), exist_ok=True)
s = open(src, encoding='utf-8').read()
used = set()
def out(m):
    raw = base64.b64decode(m.group(2))
    if len(raw) < 6000:
        return m.group(0)
    name = 'img/' + hashlib.sha1(raw).hexdigest()[:10] + '.webp'
    used.add(name)
    dst = os.path.join(here, name)
    if not os.path.exists(dst):
        with tempfile.NamedTemporaryFile(suffix='.' + m.group(1)) as t:
            t.write(raw); t.flush()
            subprocess.run(['cwebp', '-quiet', '-q', '80', t.name, '-o', dst], check=True)
    return name
s = re.sub(r'data:image/(jpeg|png);base64,([A-Za-z0-9+/=]+)', out, s)
for f in os.listdir(os.path.join(here, 'img')):
    if 'img/' + f not in used:
        os.remove(os.path.join(here, 'img', f))
open(os.path.join(here, 'index.html'), 'w', encoding='utf-8').write(s)
print(f'index.html: {len(s.encode()) // 1024} KB, obrazków: {len(used)}')
