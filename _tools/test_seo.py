"""Check the published HTML without JavaScript or network access."""
import json
import re
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urldefrag, urljoin
from urllib.robotparser import RobotFileParser
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://processace.com/"
PAIRS = [("", "en/"), ("pdms/", "en/pdms/"), ("empresa/", "en/about/"),
         ("consultoria/", "en/consulting/"),
         ("consultoria/cio-fraccional/", "en/consulting/fractional-cio/"),
         ("consultoria/transformacion-de-procesos/", "en/consulting/process-transformation/"),
         ("consultoria/integracion-de-sistemas/", "en/consulting/systems-integration/"),
         ("privacidad/", "en/privacy/"), ("terminos/", "en/terms/")]


from resources import GUIDES

PAIRS.append(("recursos/", "en/resources/"))
PAIRS.extend((g["es"]["url"][1:], g["en"]["url"][1:]) for g in GUIDES)


class Page(HTMLParser):
    def __init__(self, route):
        super().__init__()
        self.tags = {}
        self.feed((ROOT / route / "index.html").read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        self.tags.setdefault(tag, []).append(dict(attrs))
        self.current = tag

    def handle_data(self, data):
        if data.strip():
            self.tags[self.current][-1]["text"] = data.strip()

    def one(self, tag, **attrs):
        item, = [d for d in self.tags[tag] if attrs.items() <= d.items()]
        return item


class Discovery(unittest.TestCase):
    def test_site(self):
        routes = {BASE + r: Page(r) for pair in PAIRS for r in pair}
        locs = ElementTree.parse(ROOT / "sitemap.xml").findall(".//{*}loc")
        self.assertCountEqual([loc.text for loc in locs], routes.keys())
        robots = RobotFileParser()
        robots.parse((ROOT / "robots.txt").read_text().splitlines())
        self.assertIn(BASE + "sitemap.xml", robots.site_maps())
        links = re.findall(r"\]\(([^)]+)\)", (ROOT / "llms.txt").read_text(encoding="utf-8"))
        self.assertTrue(routes.keys() <= set(links))
        titles, descriptions = set(), set()
        for es, en in PAIRS:
            alternates = {"es": BASE + es, "en": BASE + en, "x-default": BASE + es}
            for lang in ("es", "en"):
                url = alternates[lang]
                p = routes[url]
                for bot in ("Googlebot", "Bingbot", "OAI-SearchBot", "Claude-SearchBot", "Claude-User"):
                    self.assertTrue(robots.can_fetch(bot, url), (bot, url))
                self.assertEqual(p.one("html")["lang"], lang)
                self.assertEqual(p.one("link", rel="canonical")["href"], url)
                for code, target in alternates.items():
                    self.assertEqual(p.one("link", rel="alternate", hreflang=code)["href"], target)
                p.one("main")
                p.one("h1")
                for img in p.tags.get("img", []):
                    self.assertIn("alt", img)
                for a in p.tags["a"]:
                    href = a["href"]
                    if urljoin(url, href).startswith(BASE):
                        links.append(urljoin(url, href))
                graph = json.loads(p.one("script", type="application/ld+json")["text"])["@graph"]
                entities = {item["@type"]: item for item in graph}
                if es.startswith("recursos/"):
                    self.assertEqual(p.one("meta", property="og:url")["content"], url)
                    self.assertEqual(p.one("a", **{"class":"language"})["href"], "/" + (es if lang=="en" else en))
                    if es == "recursos/":
                        self.assertEqual(len(entities["ItemList"]["itemListElement"]), 5)
                    else:
                        self.assertEqual(entities["Article"]["headline"], p.one("h1")["text"])
                        self.assertEqual(entities["BreadcrumbList"]["itemListElement"][-1]["item"], url)
                page = entities["CollectionPage" if es == "recursos/" else "AboutPage" if es == "empresa/" else "WebPage"]
                self.assertEqual(page["url"], url)
                self.assertEqual(page["inLanguage"], lang)
                self.assertEqual(page["name"], p.one("title")["text"])
                self.assertEqual(page["description"], p.one("meta", name="description")["content"])
                titles.add(page["name"])
                descriptions.add(page["description"])
                orgs = {x["@id"]: x["legalName"] for x in graph if x["@type"] == "Organization"}
                self.assertEqual(orgs[BASE + "#organization"], "ProcessAce Solutions SpA")
                if es.startswith("consultoria/") or es == "empresa/":
                    self.assertEqual(orgs[BASE + "#consulting"], "ProcessAce Consulting SpA")
                if es.startswith("consultoria/"):
                    service = entities["Service"]
                    self.assertEqual(service["@id"], BASE + es + "#service")
                    if es != "consultoria/":
                        hub = BASE + ("consultoria/" if lang == "es" else "en/consulting/")
                        self.assertIn(url, [urljoin(hub, a["href"]) for a in routes[hub].tags["a"]])
                        self.assertEqual(service["url"], url)
                        self.assertEqual(service["name"], p.one("strong", **{"class": "name"})["text"])
                        self.assertEqual(entities["BreadcrumbList"]["itemListElement"][-1]["item"], url)
                    self.assertEqual(service["provider"]["@id"], BASE + "#consulting")
                    self.assertEqual(page["mainEntity"]["@id"], service["@id"])
                    self.assertEqual(p.one("meta", property="og:url")["content"], url)
                self.assertEqual(entities["WebSite"]["url"], BASE)
                if es in ("", "pdms/"):
                    app = entities["SoftwareApplication"]
                    self.assertEqual(app["alternateName"], "PDMS" if es else "PPI")
                    self.assertEqual(app["@id"], page["mainEntity"]["@id"])
                    self.assertEqual(app["name"], p.one("strong", **{"class": "name"})["text"])
                    self.assertEqual(p.one("meta", property="og:url")["content"], url)
        self.assertEqual(len(titles), len(routes))
        self.assertEqual(len(descriptions), len(routes))
        for link in links:
            target, fragment = urldefrag(link)
            self.assertIn(target, routes)
            if fragment:
                self.assertTrue(any(tag.get("id") == fragment for group in routes[target].tags.values()
                                    for tag in group), link)


if __name__ == "__main__":
    unittest.main()
