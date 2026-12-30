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
    pdms = path == "/pdms/"
    if path == "/es/":
        assert page.url == origin + "/"
    canonical = "https://processace.com" + ("/pdms/" if pdms else "/")
    assert page.locator('link[rel=canonical]').get_attribute("href") == canonical
    assert page.evaluate("Array.from(document.links).every(a => !a.hash || document.querySelector(a.hash))")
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
    expected = page.input_value("select")
    page.click("form button")
    assert page.evaluate('!document.querySelector("form").checkValidity()')
    for key, value in [("name", "Example"), ("email", "test@example.com"),
                       ("empresa", "Example"), ("message", "Test")]:
        page.fill(f'[name="{key}"]', value)
    for word in ["No pudimos", "Gracias"]:
        page.click("form button")
        page.get_by_text(word, exact=False).wait_for(timeout=3000)
        assert expected in calls[-1]
        assert ("PDMS" if pdms else "PPI") in calls[-1]
    assert page.input_value("textarea") == ""
    print(path, "OK")


with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server, sync_playwright() as pw:
    origin = f"http://127.0.0.1:{server.server_port}"
    Thread(target=server.serve_forever, daemon=True).start()
    browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"), args=["--disable-gpu"])
    page = browser.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.route("**/*", intercept)
    for path in ["/", "/ppi/", "/pdms/", "/es/"]:
        check_page(page, path)
    assert not errors, errors
    assert len(calls) == 8
    browser.close()
    server.shutdown()
