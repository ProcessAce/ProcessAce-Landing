"""Render bilingual resources from trusted editorial HTML and the shared About layout."""
import argparse
import json
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = 'https://processace.com'
HUB = {'es': '/recursos/', 'en': '/en/resources/'}
IMAGES = ['ppi', 'pdms', 'fractional-cio', 'process-transformation', 'systems-integration']
GUIDES = [json.loads(p.read_text(encoding='utf8')) for p in sorted((ROOT / '_tools/guides').glob('*.json'))]


def card(i, lang, heading):
    d = GUIDES[i][lang]
    label = 'Leer guía' if lang == 'es' else 'Read guide'
    return f"""<a class="card" data-topic="{i}" href="{d['url']}">
<svg viewBox="0 0 360 108" aria-hidden="true"><g stroke="currentColor" fill="none" stroke-width="2.7" stroke-linejoin="round" stroke-linecap="round">{GUIDES[i]['icon']}</g></svg>
<div><small>{d['tag']}</small><{heading}>{d['title']}</{heading}><p>{d['desc']}</p></div>
<div class="end">{label} ↗ <span>{d['minutes']} min</span></div></a>"""


def catalog(en, lang, label):
    title = ('Guides for <span>technology and operations</span> decisions' if en else
             'Guías para tomar decisiones de <span>tecnología y operaciones</span>')
    intro = ('Trace a purchase, compare documents or evaluate an investment. Each guide includes an example to try with your team.' if en else
             'Sigue una compra, compara documentos o evalúa una inversión. Cada guía incluye un ejemplo que puedes probar con tu equipo.')
    search = 'Search guides' if en else 'Buscar en las guías'
    topics = (['All', 'PPI', 'PDMS', 'Fractional CIO', 'Processes', 'Integrations'] if en else
              ['Todos', 'PPI', 'PDMS', 'CIO fraccional', 'Procesos', 'Integraciones'])
    buttons = ''.join(f'<button type="button" data-topic="{i-1 if i else ""}" aria-pressed="{str(i==0).lower()}">{t}</button>'
                      for i, t in enumerate(topics))
    cards = '\n'.join(card(i, lang, 'h2') for i in range(len(GUIDES)))
    return f"""<section class="intro"><small>ProcessAce / {label}</small><h1>{title}</h1>
<div class="guide-search"><p>{intro}</p><input hidden type="search" aria-label="{search}" placeholder="{search}…"></div></section>
<div class="catalog"><div hidden class="chips">{buttons}</div><div class="count" role="status"></div>
<div class="cards">{cards}</div></div>"""


def reading(d, lang, label, publisher):
    en = lang == 'en'
    body = '\n'.join(d['html'])
    toc = ''.join(f'<a href="#{key}">{title}</a>' for key, title in re.findall(r'<h2 id="(.*?)">(.*?)</h2>', body))
    related = '\n'.join(card(j, lang, 'h3') for j in d['rel'])
    contents = 'In this guide' if en else 'En esta guía'
    return f"""<section class="intro"><a class="back" href="{HUB[lang]}">← {label}</a>
<small>{d['tag']} · {d['minutes']} min</small><h1>{d['title']}</h1><p>{publisher}</p></section>
<div class="reading"><article>{body}
<a class="cta" href="{d['href'].removeprefix(BASE)}">{d['cta']} ↗</a></article>
<aside><div><small>{contents}</small><nav aria-label="{contents}">{toc}</nav></div></aside></div>
<section class="related"><h2>{'Keep reading' if en else 'Sigue leyendo'}</h2><div class="cards">{related}</div></section>"""


def render(lang, index):
    en = lang == 'en'
    other = 'es' if en else 'en'
    label = 'Resources' if en else 'Recursos'
    about = {'es': '/empresa/', 'en': '/en/about/'}
    layout = (ROOT / about[lang][1:] / 'index.html').read_text(encoding='utf8')
    entities = json.loads(layout.split('application/ld+json">')[1].split('</script>')[0])['@graph']
    graph = [e for e in entities if e['@type'] in ('Organization', 'WebSite')]
    header = layout.split('<body>')[1].split('<main')[0]
    footer = layout.split('</main>')[1]
    article = index is not None
    paths = {k: GUIDES[index][k]['url'] if article else HUB[k] for k in HUB}
    header = header.replace(f'class="language" href="{about[other]}"', f'class="language" href="{paths[other]}"')
    header = header.replace(f'href="{HUB[lang]}"', f'href="{HUB[lang]}" aria-current="{"location" if article else "page"}"')
    url = BASE + paths[lang]
    image = IMAGES[index] if article else 'consulting'
    img = f'{BASE}/assets/social/{image}-{lang}-v1.png'
    if article:
        d = GUIDES[index][lang]
        title, desc = d['seo'], d['desc']
        org = BASE + ('/#organization' if index < 2 else '/#consulting')
        publisher = next(e['legalName'] for e in graph if e['@id'] == org)
        content = reading(d, lang, label, publisher)
        main = {'@type': 'Article', 'headline': d['title'], 'articleSection': d['tag'],
                'description': desc, 'image': img, 'inLanguage': lang, 'url': url,
                'publisher': {'@id': org}, 'mainEntityOfPage': {'@id': url + '#page'}}
        graph.append({'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': label, 'item': BASE + HUB[lang]},
            {'@type': 'ListItem', 'position': 2, 'name': d['title'], 'item': url}]})
    else:
        title = ('Process, document and technology resources · ProcessAce' if en else
                 'Recursos de procesos, documentos y tecnología · ProcessAce')
        desc = ('Explore practical ProcessAce guides on process mapping, shipment checks, IT investment, automation and systems integration.' if en else
                'Explora guías de ProcessAce con ejemplos de documentación de procesos, validación de embarques, inversión en TI, automatización e integración de sistemas.')
        content = catalog(en, lang, label)
        main = {'@type': 'ItemList', 'itemListElement': [
            {'@type': 'ListItem', 'position': j+1, 'name': g[lang]['title'], 'url': BASE + g[lang]['url']}
            for j, g in enumerate(GUIDES)]}
    main['@id'] = url + '#main'
    graph.extend([main, {'@type': 'WebPage' if article else 'CollectionPage', '@id': url + '#page',
                         'name': title, 'description': desc, 'url': url, 'inLanguage': lang,
                         'isPartOf': {'@id': BASE + '/#website'}, 'mainEntity': {'@id': main['@id']}}])
    schema = json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False, indent=2)
    title, desc = escape(title), escape(desc)
    script = '' if article else '<script defer src="/scripts/resources.js"></script>'
    html = f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="es" href="{BASE}{paths['es']}">
<link rel="alternate" hreflang="en" href="{BASE}{paths['en']}">
<link rel="alternate" hreflang="x-default" href="{BASE}{paths['es']}">
<meta property="og:type" content="{'article' if article else 'website'}">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{img}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{img}">
<link rel="icon" href="/assets/favicon.ico">
<link rel="stylesheet" href="/styles/styles.css">
<link rel="stylesheet" href="/styles/resources.css">
<script defer src="/scripts/site.js"></script>
{script}
<script type="application/ld+json">{schema}</script>
</head>
<body>{header}<main id="contenido" class="library">
{content}
</main>{footer}"""
    return paths[lang], title, html


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    check = parser.parse_args().check
    for lang in HUB:
        for index in [None, *range(len(GUIDES))]:
            path, title, html = render(lang, index)
            target = ROOT / path[1:] / 'index.html'
            if check:
                if target.read_text(encoding='utf8') != html:
                    raise SystemExit(f'Out of date: {path}')
            else:
                target.parent.mkdir(exist_ok=True, parents=True)
                target.write_text(html, encoding='utf8')
