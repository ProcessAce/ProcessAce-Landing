"""Verify guide navigation and layout with Playwright on a loopback server."""
import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread

from playwright.sync_api import expect, sync_playwright
from resources import GUIDES, HUB, ROOT

handler = partial(SimpleHTTPRequestHandler, directory=str(ROOT))
with ThreadingHTTPServer(('127.0.0.1', 0), handler) as server, sync_playwright() as pw:
    origin = f'http://127.0.0.1:{server.server_port}'
    Thread(target=server.serve_forever, daemon=True).start()
    browser = pw.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH'))
    page = browser.new_page()
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    for width in (320, 390, 768, 921, 1100, 1250, 1440):
        page.set_viewport_size({'width': width, 'height': 900})
        for lang, hub in HUB.items():
            paths = [hub]+[g[lang]['url'] for g in GUIDES]
            for index, path in enumerate(paths):
                page.goto(origin + path)
                page.evaluate('document.fonts.ready')
                if page.locator('[data-choice="no"]').is_visible():
                    page.locator('[data-choice="no"]').click()
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), (width, path)
                if path == hub:
                    cards = page.locator('.card:visible')
                    assert cards.count() == 5
                    page.locator('.chips button').nth(2).click()
                    assert cards.count() == 1
                    page.fill('input[type=search]', 'BPMN')
                    assert cards.count() == 0
                    page.locator('.chips button').first.click()
                    assert cards.count() == 1
                    page.fill('input[type=search]', 'gestion' if lang == 'es' else 'DOCUMENT MANAGEMENT')
                    assert cards.count() == 1
                else:
                    assert page.locator('.related .card').count() == 2
                    # Pricing styles must not convert numbered steps into flex rows.
                    for item in page.locator('article li').all():
                        expect(item).to_have_css('display', 'list-item')
                    other = 'en' if lang == 'es' else 'es'
                    target = origin + GUIDES[index - 1][other]['url'] + '#sec1'
                    page.locator('.reading aside a').first.click()
                    # hashchange updates the language link asynchronously.
                    link = page.locator('.language')
                    expect(link).to_have_attribute('href', target)
                    if width in (390, 1440):
                        link.click()
                        expect(page).to_have_url(target)
                        expect(page.locator('#sec1')).to_be_in_viewport()
            print(width, lang, 'OK', flush=True)
    server.shutdown()
    assert not errors, errors
    browser.close()
