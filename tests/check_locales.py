"""Verificación rápida de las páginas traducidas generadas."""
import io
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANGS = ('es', 'en', 'fr', 'pt')
URLS = {'es': '', 'en': 'en/', 'fr': 'fr/', 'pt': 'pt/'}
SPANISH_MARKERS = ('Comprimir imágenes', 'Preguntas frecuentes', 'Sin subidas', 'Arrastra las imágenes')

ok = True
for code in LANGS:
    path = os.path.join(ROOT, URLS[code], 'index.html')
    with io.open(path, encoding='utf-8') as fh:
        html = fh.read()

    lang = re.search(r'<html lang="(\w+)"', html).group(1)
    canonical = re.search(r'rel="canonical" href="([^"]+)"', html).group(1)
    hreflangs = re.findall(r'rel="alternate" hreflang="([^"]+)"', html)
    start = html.index('application/ld+json')
    data = json.loads(html[html.index('{', start):html.index('</script>', start)])
    types = [item['@type'] for item in data['@graph']]
    prefix = '' if code == 'es' else '../'
    assets = ('href="' + prefix + 'styles.css"' in html and
              'src="' + prefix + 'zip.js"' in html and
              'src="' + prefix + 'app.js"' in html)
    leftover = [m for m in SPANISH_MARKERS if m in html] if code != 'es' else []

    checks = {
        'lang': lang == code,
        'canonical': canonical.endswith('/' + URLS[code]),
        'hreflang': set(hreflangs) == {'es', 'en', 'fr', 'pt', 'x-default'},
        'jsonld': types == ['SoftwareApplication', 'FAQPage', 'HowTo'],
        'assets': assets,
        'no_spanish': not leftover,
    }
    ok = ok and all(checks.values())
    print(code, checks)
    if leftover:
        print('  restos de español:', leftover)

with io.open(os.path.join(ROOT, 'app.js'), encoding='utf-8') as fh:
    app = fh.read()
print('app.js I18N:', {code: (code + ': {') in app for code in LANGS})
print('RESULTADO:', 'OK' if ok else 'FALLO')
