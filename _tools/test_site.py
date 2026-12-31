"""Run with Python Playwright. No real form submissions."""
import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
handler = partial(SimpleHTTPRequestHandler, directory=str(root))
calls = []


def intercept(route):
    if route.request.url.startswith(origin + "/"):
        return route.continue_()
    if route.request.url != "https://api.web3forms.com/submit":
        return route.abort()
    calls.append(route.request.post_data_buffer.decode())
    route.fulfill(json={"success": len(calls) % 2 == 0},
                  headers={"Access-Control-Allow-Origin": "*"})


def check_page(page, path):
    page.goto(origin + path)
    page.wait_for_load_state("networkidle")
    pdms = path.endswith("/pdms/")
    english = path.startswith("/en/")
    if path == "/es/":
        assert page.url == origin + "/"
    canonical = "https://processace.com" + ("/en" if english else "") + ("/pdms/" if pdms else "/")
    assert page.locator('link[rel=canonical]').get_attribute("href") == canonical
    assert page.evaluate("Array.from(document.links).every(a => !a.hash || a.pathname !== location.pathname || document.querySelector(a.hash))")
    assert page.locator("#faq summary").count() == 5
    page.locator("#faq summary").first.click()
    assert page.locator("#faq details[open] p").is_visible()
    for width in [1440, 1024, 921, 850, 768, 390, 320]:
        page.set_viewport_size({"width": width, "height": 860})
        page.evaluate("document.fonts.ready")
        assert page.locator("header").bounding_box()["height"] < 110, (path, width)
        assert page.locator(".toggle").is_visible() == (width <= 920)
        assert page.evaluate("document.documentElement.scrollWidth") <= width, (path, width)
    page.click(".toggle")
    page.click('#menu a[href="#planes"]')
    for link in page.locator("[data-interest]").all():
        link.click()
        assert page.input_value("select") == link.get_attribute("data-interest")
    check_form(page, english, "PDMS" if pdms else "PPI")
    print(path, "OK")


def check_form(page, english, product):
    consulting = product == "Consulting"
    company = "ProcessAce Consulting SpA" if consulting else "ProcessAce Solutions SpA"
    consent = (f"I authorize {company} to process my data to respond to this request, "
               "as described in the privacy policy." if english else
               f"Autorizo a {company} a tratar mis datos para responder a esta solicitud, "
               "según la política de privacidad.")
    assert page.locator(".consent").inner_text().strip() == consent
    assert page.locator(".consent a").get_attribute("href") == (
        "/en/privacy/" if english else "/privacidad/")
    assert "web3forms" not in page.locator("form").inner_text().lower()
    assert page.input_value("[name=access_key]") == shared_key
    assert page.input_value("[name=producto]") == product
    assert product in page.input_value("[name=subject]")
    expected = company if consulting else page.input_value("select")
    before = len(calls)
    page.click("form button")
    assert page.evaluate('!document.querySelector("form").checkValidity()')
    for key, value in [("name", "Example"), ("email", "test@example.com"),
                       ("empresa", "Example"), ("message", "Test")]:
        page.fill(f'[name="{key}"]', value)
    page.click("form button")
    assert page.locator("[name=consentimiento]").evaluate("e => e.validity.valueMissing")
    assert len(calls) == before
    page.check("[name=consentimiento]")
    for word in (["We couldn’t", "Thank you"] if english else ["No pudimos", "Gracias"]):
        page.click("form button")
        page.get_by_text(word, exact=False).wait_for(timeout=3000)
        assert expected in calls[-1]
        assert ("Contact v1.1 EN" if english else "Contacto v1.1") in calls[-1]
        assert company in calls[-1] and product in calls[-1]
        if len(calls) == before + 1:
            assert page.input_value("textarea") == "Test"
    assert len(calls) == before + 2
    assert not page.is_checked("[name=consentimiento]")
    assert page.input_value("textarea") == ""


def check_preferences(page):
    page.goto(origin + "/")
    banner = page.locator(".cookies")
    banner.wait_for()
    assert not page.context.cookies()
    assert page.locator("header .logo").evaluate("a => getComputedStyle(a).fontWeight") == "500"
    for link in ["header .logo", "header nav a:first-child", ".callout", "footer .logo"]:
        a = page.locator(link).first
        a.hover()
        assert a.evaluate("a => getComputedStyle(a).textDecorationLine") == "none"
    page.click('[data-choice="no"]')
    assert not page.context.cookies()
    page.goto(origin + "/pdms/")
    assert banner.is_hidden()
    page.click("footer .preferences")
    page.click('[data-choice="yes"]')
    cookie, = page.context.cookies()
    assert (cookie["name"], cookie["value"], cookie["path"]) == ("pa_cookie_v1", "yes", "/")
    assert cookie["sameSite"] == "Lax"
    page.reload()
    assert banner.is_hidden()
    page.click('footer a[href="/privacidad/"]')
    assert banner.is_hidden()
    page.click("main .preferences")
    page.click('[data-choice="no"]')
    assert not page.context.cookies()
    page.reload()
    assert banner.is_hidden()
    for slug in ["privacidad", "terminos"]:
        page.click(f'footer a[href="/{slug}/"]')
        assert page.url == origin + "/" + slug + "/"
        if slug == "privacidad":
            assert page.locator("#cookies").count() == 1
        assert "© 2026 ProcessAce Solutions" in page.locator(".fine").inner_text()
        page.click("footer .preferences")
        for width in [1440, 1024, 768, 390, 320]:
            page.set_viewport_size({"width": width, "height": 820})
            assert page.evaluate("document.documentElement.scrollWidth") <= width
            assert banner.evaluate("e => e.scrollWidth <= e.clientWidth")
        page.click('[data-choice="no"]')
    print("Preferences and legal pages OK")


def check_consulting(page):
    for path in ["/consultoria/", "/en/consulting/"]:
        page.goto(origin + path)
        assert page.locator("#casos article").count() == 6
        assert page.locator("#delta").inner_text() == "75 h"
        page.locator("#ratio").press("End")
        assert page.locator("#delta").inner_text() == "0 h"
        page.locator("#ratio").press("Home")
        page.locator("#volume").press("End")
        assert page.locator("#delta").inner_text() == "250 h"
        assert page.locator("#after").inner_text() == "250 h"
        check_form(page, path.startswith("/en/"), "Consulting")
        print(path, "OK")
        page.click('.guide a[href="#cio"]')
        page.click("header .language")
        assert page.url.endswith("/#cio")


SPECIALTIES = [
    ("/consultoria/cio-fraccional/", "/en/consulting/fractional-cio/"),
    ("/consultoria/transformacion-de-procesos/", "/en/consulting/process-transformation/"),
    ("/consultoria/integracion-de-sistemas/", "/en/consulting/systems-integration/"),
]


def check_specialties(page):
    for pair in SPECIALTIES:
        for path in pair:
            page.goto(origin + path)
            english = path.startswith("/en/")
            assert page.locator(".switch a[aria-current]").get_attribute("href") == path
            assert page.locator("#faq details").count() == 3
            service = page.locator("strong.name").inner_text()
            assert page.input_value("[name=servicio]") == service
            assert page.input_value("[name=subject]").endswith(service + (" (EN)" if english else " (ES)"))
            if "transform" in path:
                assert page.inner_text("#delta") == "30 h"
                page.press("#s1", "Home")
                assert page.input_value("#s2") == "0"
                assert page.inner_text("#delta") == "0 h"
                page.press("#s1", "End")
                assert page.inner_text("#delta") == "200 h"
                page.press("#s2", "End")
                assert page.inner_text("#delta") == "0 h"
            else:
                assert page.locator(".options button").count() == 3
                for i, button in enumerate(page.locator(".options button").all()):
                    button.click()
                    assert button.get_attribute("aria-pressed") == "true"
                    assert page.locator(".scene:visible").count() == 1
                    assert page.locator(".scene").nth(i).is_visible()
            page.click(".actions .btn")
            check_form(page, english, "Consulting")
            assert service in calls[-1]
            page.click("header .language")
            assert page.url == origin + pair[0 if english else 1] + "#contacto"
            print(path, "OK")


def check_languages(page):
    pairs = [("/", "/en/"), ("/ppi/", "/en/ppi/"), ("/pdms/", "/en/pdms/"),
             ("/empresa/", "/en/about/"), ("/consultoria/", "/en/consulting/"),
             ("/privacidad/", "/en/privacy/"), ("/terminos/", "/en/terms/")]
    for es, en in pairs + SPECIALTIES:
        page.goto(origin + es)
        for lang, target in [("en", en), ("es", es)]:
            page.click("header .language")
            assert page.url == origin + target
            assert page.locator("html").get_attribute("lang") == lang
            assert page.locator(".cookies").is_hidden()
            for width in [1440, 1181, 1101, 1024, 921, 768, 421, 390, 320]:
                page.set_viewport_size({"width": width, "height": 820})
                page.evaluate("document.fonts.ready")
                assert page.evaluate("document.documentElement.scrollWidth") <= width, (target, width)
                assert page.locator("header").bounding_box()["height"] < 110, (target, width)
            if lang == "en":
                assert page.evaluate("""[...document.links].every(a =>
                    a.origin !== location.origin || a.matches('.language') ||
                    a.pathname.startsWith('/en/'))""")
    page.goto(origin + "/en/privacy/#cookies")
    page.click("header .language")
    assert page.url == origin + "/privacidad/#cookies"
    page.goto(origin + "/en/")
    page.click("footer .preferences")
    page.get_by_role("button", name="Accept", exact=True).click()
    page.goto(origin + "/")
    assert page.locator(".cookies").is_hidden()
    page.goto(origin + "/en/pdms/")
    page.click("footer .preferences")
    page.get_by_role("button", name="Reject", exact=True).click()
    assert not page.context.cookies()
    print("Language switch, responsive navigation and shared preferences OK")


with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server, sync_playwright() as pw:
    origin = f"http://127.0.0.1:{server.server_port}"
    Thread(target=server.serve_forever, daemon=True).start()
    browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"), args=["--disable-gpu"])
    page = browser.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.route("**/*", intercept)
    check_preferences(page)
    check_languages(page)
    shared_key = page.input_value("[name=access_key]")
    assert shared_key
    check_consulting(page)
    check_specialties(page)
    for path in ["/", "/ppi/", "/pdms/", "/es/", "/en/", "/en/ppi/", "/en/pdms/"]:
        check_page(page, path)
    assert not errors, errors
    assert len(calls) == 30
    browser.close()
    server.shutdown()
