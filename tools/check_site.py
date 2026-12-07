"""Validate public routes, anchor links, assets, metadata and sitemap without dependencies."""
from collections import Counter
from html.parser import HTMLParser
import json
from pathlib import Path
from urllib.parse import urlsplit, urljoin
import xml.etree.ElementTree as ET

root = Path(__file__).resolve().parents[1]
origin = 'https://omeora.com'
routes = {}
class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.ids = Counter()
        self.h1 = self.main = 0
        self.links, self.images, self.jsonld = [], [], []
        self.canonical = self.description = self.title = self.robots = ''
        self.cur = self.script = None
        self.hidden_content = []
        self.feed(text)
    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if 'id' in d: self.ids[d['id']] += 1
        if tag in ('main', 'article', 'h1') and 'hidden' in d: self.hidden_content.append(tag)
        if tag == 'a': self.links.append(d.get('href'))
        if tag == 'main': self.main += 1
        if tag == 'h1': self.h1 += 1
        if tag == 'link':
            if d.get('rel') == 'canonical': self.canonical = d.get('href')
            elif d.get('rel') in ('stylesheet','icon','apple-touch-icon'): self.links.append(d.get('href'))
        if tag == 'meta' and d.get('name') == 'description': self.description = d.get('content')
        if tag == 'meta' and d.get('name') == 'robots': self.robots = d.get('content')
        if tag == 'img': self.images.append(d)
        if tag == 'script' and 'src' in d: self.links.append(d['src'])
        if tag == 'script' and d.get('type') == 'application/ld+json': self.script = tag
        if tag == 'title': self.cur = 'title'
    def handle_data(self, text):
        if self.cur: self.title += text
        if self.script: self.jsonld.append(json.loads(text))
    def handle_endtag(self, tag):
        if tag == 'title': self.cur = None
        if tag == 'script': self.script = None

ns = {'sm':'http://www.sitemaps.org/schemas/sitemap/0.9'}
urls = [n.text for n in ET.parse(root/'sitemap.xml').findall('.//sm:loc',ns)]
assert len(urls) == len(set(urls)) == 10
legacy = {'/', '/bible-chapter-context/', '/hebrew-greek-word-study/', '/soap-bible-study/', '/bible-verse-memorization/'}
assert legacy.issubset({urlsplit(url).path for url in urls})
assert 'Sitemap: '+origin+'/sitemap.xml' in (root/'robots.txt').read_text()
for url in urls + [origin+'/404.html']:
    parsed = urlsplit(url)
    assert parsed.scheme == 'https' and parsed.netloc == 'omeora.com'
    path = parsed.path
    data = root/(path.lstrip('/')+('index.html' if path.endswith('/') else ''))
    source = data.read_text()
    assert source.count('<details class="mobile-menu">') == 1, path
    assert '<nav class="mobile-menu-panel" aria-label="Mobile navigation">' in source, path
    assert 'New page concept' not in source and 'nudge.webp' not in source, path
    assert 'googletagmanager.com' not in source and 'google-analytics.com' not in source, path
    page = routes[path] = Page(source)
    assert not page.hidden_content, (path, page.hidden_content)
    assert page.h1 == page.main == 1 and page.ids['main-content'] == 1, path
    assert max(page.ids.values()) == 1, (path,page.ids)
    assert page.title and page.description, path
    if path != '/404.html': assert page.canonical == url and page.robots != 'noindex',path
    else: assert page.robots == 'noindex',path
assert len({page.title for page in routes.values()}) == len(routes)
assert len({page.description for page in routes.values()}) == len(routes)
assert {'join','features','ai','nudges','faq','believe'}.issubset(routes['/'].ids.keys())
for path,page in routes.items():
    for d in page.images:
        assert all(d.get(k,'') for k in ('src','width','height')) and 'alt' in d,(path,d)
        page.links.append(d['src'])
    for link in filter(None,page.links):
        if link.startswith('mailto:'): continue
        resolved = urlsplit(urljoin(origin+path, link))
        if resolved.netloc != 'omeora.com':continue
        target = resolved.path
        if target in routes:
            if resolved.fragment:assert resolved.fragment in routes[target].ids,(path,link)
        else: assert (root/target.lstrip('/')).is_file(), (path,link)
site_js = (root/'assets/site.js').read_text()
assert all(needle not in site_js for needle in ('googletagmanager', 'google-analytics', 'gtag(', 'dataLayer', 'document.cookie'))
assert not (root/'assets/redesign/nudge.webp').exists()
print('10 indexable URLs; legacy paths, anchors, schema, unique metadata, 404, internal links and image attributes passed.')
