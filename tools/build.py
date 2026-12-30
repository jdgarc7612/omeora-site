"""Generate the GitHub Pages site. Run: python3 tools/build.py ."""
from datetime import date
from html import escape
from pathlib import Path
import json
import re
import sys

SOURCE = Path(__file__).resolve().parent.parent
SITE = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else SOURCE
BASE = 'https://omeora.com'
DATE = str(date(2026, 12, 7))
PAGES = {
    'context': ('bible-chapter-context', 'Bible Chapter Context and Audio', 'See the setting behind a Bible chapter: people, places, historical background, and disputed details. Then listen to the chapter in the Omeora reader.'),
    'words': ('hebrew-greek-word-study', 'Hebrew and Greek Bible Word Study', 'Tap a word while reading Scripture to see its Hebrew or Greek, a transliteration, and what it means in context. Try “created” in Genesis 1:1.'),
    'soap': ('soap-bible-study', 'The SOAP Bible Study Method', 'Learn the four steps of SOAP Bible study: Scripture, Observation, Application, and Prayer. Walk through a short Genesis 1:1 example with Omeora.'),
    'memory': ('bible-verse-memorization', 'Bible Verse Memorization', 'Memorize Bible verses with fill-in-the-blank practice, flashcards, and spaced review in Omeora. See how a John 3:16 practice session works.'),
    'nudges': ('nudges', 'Nudges: Follow Through on Spiritual Promptings', 'Save a prompting you felt from the Holy Spirit, set an optional reminder, and reflect on what happened. Omeora records your nudge; it doesn’t give you one.'),
    'ora': ('ask-ora', 'Ask Ora: AI Bible Study with Scripture References', 'Ask a Bible question, open the Scripture Ora cites, and read it in context. See a Genesis 1:1 example and learn what this AI study tool can and can’t do.'),
    'guided': ('guided-bible-studies', 'Guided Bible Studies for Everyday Believers', 'Start a guided Bible study with a short daily passage and reflection questions. Preview Day 1 of First Steps of Faith, a seven-day study in Omeora.'),
    'prayer': ('prayer-journal', 'Prayer Tracker and Bible Study Journal', 'Record prayer requests, return to them over time, and reflect in a separate Bible study journal. See how Prayer and Journal work in Omeora.'),
}
TITLE = 'Omeora | Bible Study App for Everyday Believers'
DESCRIPTION = 'Understand Scripture and live out what you believe. Study the Bible in context, ask questions with linked verses, follow guided studies, and save a nudge you felt.'
CONTEXT = 'https://schema.org'
GUIDE_LINKS = ''.join(f'<li><a href="/{slug}/">{escape(title)}</a></li>' for slug, title, _ in PAGES.values())
def template(name):
    return (SOURCE / 'templates' / (name + '.html')).read_text(encoding='utf-8').strip()
def output(path, text):
    file = SITE / path
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(text, encoding='utf-8')
def page(title, description, path, variant, body, markup=(), index=True, image='/og-image.png'):
    menu = template('mobile-menu')
    menu = menu.replace(f'href="{path}"', f'href="{path}" aria-current="page"')
    body = body.replace('<!-- mobile-menu -->', menu, 1)
    canonical = BASE + path
    t, d, og = escape(title), escape(description), BASE + image
    social = f'''
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Omeora">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{d}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Omeora Bible study companion">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{t}">
<meta name="twitter:description" content="{d}">
<meta name="twitter:image" content="{og}">''' if index else '<meta name="robots" content="noindex">'
    structured = '\n'.join('<script type="application/ld+json">'+json.dumps(row,ensure_ascii=False).replace('<','\\u003c')+'</script>' for row in markup)
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="strict-origin-when-cross-origin">
<title>{t}</title>
<meta name="description" content="{d}">
<meta name="theme-color" content="#151e2b">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon-48.png" sizes="48x48" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="stylesheet" href="/assets/redesign/{variant}.css?v=2">
<link rel="stylesheet" href="/assets/redesign/shared.css?v=4">
{social}
{structured}
<script defer src="/assets/site.js?v=8"></script>
</head>
<body class="{variant}-layout">
<a class="skip-link" href="#main-content">Skip to content</a>
{body}
</body>
</html>
'''
def guide_header(slug=''):
    return template('guide-header').replace(f'href="/{slug}/"',f'href="/{slug}/" aria-current="page"') if slug else template('guide-header')
web_site = {'@context': CONTEXT, '@type': 'WebSite', '@id': BASE+'/#website', 'name': 'Omeora', 'url': BASE+'/'}
home_ld = [web_site, {'@context': CONTEXT,'@type':'Organization','@id':BASE+'/#organization','name':'Omeora','url':BASE+'/','logo':BASE+'/apple-touch-icon.png'},
           {'@context': CONTEXT, '@type': 'WebApplication','name': 'Omeora','applicationCategory':'EducationalApplication','operatingSystem':'Web browser','description':DESCRIPTION,'url':BASE+'/', 'image':BASE+'/og-image.png','offers':{'@type':'Offer','price':'0','priceCurrency':'USD'}}]
output('index.html',page(TITLE, DESCRIPTION, '/', 'home', template('home'), home_ld))
for key, (slug, title, description) in PAGES.items():
    path = f'/{slug}/'
    heading = title + ' | Omeora'
    breadcrumbs = {'@context':CONTEXT,'@type':'BreadcrumbList','itemListElement':[
        {'@type':'ListItem','position':1,'name':'Omeora','item':BASE+'/'},
        {'@type':'ListItem','position':2,'name':title,'item':BASE+path}]}
    metadata = {'@context':CONTEXT,'@type':'WebPage','name':heading,'description':description,'url':BASE+path,
                'isPartOf':{'@id':BASE+'/#website'},'dateModified':DATE}
    article = template(key)
    crumb = f'<nav class="breadcrumb" aria-label="Breadcrumb"><a href="/">Omeora</a><span aria-hidden="true">/</span><span aria-current="page">{escape(title)}</span></nav>'
    article = re.sub(r'(<section class="heroDeck">\s*<div class="wrap[^"]*">\s*<div[^>]*>)',r'\1'+crumb,article,count=1)
    output(slug+'/index.html',page(heading,description,path,'guide',guide_header(slug)+
        '<main id="main-content">'+article+'</main>'+template('guide-footer'),[breadcrumbs,metadata]))
output('privacy/index.html',page('Website Privacy | Omeora','How the Omeora marketing website handles early access emails, hosting, and privacy requests.','/privacy/','guide',
    guide_header()+'<main id="main-content" class="wrap reference legal">'+template('privacy')+'</main>'+template('guide-footer')))
output('delete-account/index.html',page('Delete Your Account | Omeora','How to delete your Omeora account and data, including how to request deletion without signing in.','/delete-account/','guide',
    guide_header()+'<main id="main-content" class="wrap reference legal">'+template('delete-account')+'</main>'+template('guide-footer')))
output('404.html',page('Page Not Found | Omeora','This address does not point to an Omeora page.','/404.html','guide',
    guide_header()+f'<main id="main-content" class="wrap reference legal"><h1>Page not found</h1><p><a href="/">Go to the homepage</a> or <a href="https://app.omeora.com/">open the app</a>.</p><ul>{GUIDE_LINKS}</ul></main>'+template('guide-footer'),index=False))
paths = ['/', *(f'/{slug}/' for slug,_,_ in PAGES.values()), '/privacy/', '/delete-account/']
output('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+
       ''.join(f'  <url><loc>{BASE}{p}</loc><lastmod>{DATE}</lastmod></url>\n' for p in paths)+'</urlset>\n')
output('llms.txt','# Omeora\n\n> A web Bible study app for everyday believers. Understand Scripture and live out what you believe.\n\n## Feature guides\n\n'+
       ''.join(f'- [{title}]({BASE}/{slug}/): {description}\n' for slug,title,description in PAGES.values())+'\n## Other links\n\n- [Homepage]('+BASE+'/)\n- [Website privacy]('+BASE+'/privacy/)\n- [App privacy](https://app.omeora.com/privacy)\n- [Delete account]('+BASE+'/delete-account/)\n')
print(f'Built {len(paths)} indexable pages and a custom 404.')
