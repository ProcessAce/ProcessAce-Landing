"""Run with a local HTTP server on port 8000."""
import os
from playwright.sync_api import sync_playwright
from resources import GUIDES, HUB

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH'))
    page = browser.new_page()
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    for width in (320, 390, 768, 921, 1100, 1250, 1440):
        page.set_viewport_size({'width': width, 'height': 900})
        for lang, hub in HUB.items():
            paths = [hub]+[g[lang]['url'] for g in GUIDES]
            for path in paths:
                page.goto('http://localhost:8000' + path)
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
                    page.locator('.reading aside a').first.click()
                    assert page.locator('.language').get_attribute('href').endswith('#sec1')
    assert not errors, errors
    browser.close()
