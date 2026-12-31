"""Check the share metadata delivered without running JavaScript."""
from html.parser import HTMLParser
from pathlib import Path
from struct import unpack
from unittest import TestCase, main

ROOT = Path(__file__).resolve().parents[1]


class Metadata(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.tags = {}
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        if tag != "meta":
            return
        attrs = dict(attrs)
        key = attrs.get("property") or attrs.get("name", "")
        if key.startswith(("og:", "twitter:")):
            if key in self.tags:
                raise ValueError(f"Duplicate metadata: {key}")
            self.tags[key] = attrs["content"]


class SocialCards(TestCase):
    def test_pages(self):
        specialties = {
            "consultoria/cio-fraccional": "fractional-cio",
            "consultoria/transformacion-de-procesos": "process-transformation",
            "consultoria/integracion-de-sistemas": "systems-integration",
        }
        specialties.update({"en/consulting/" + slug: slug for slug in specialties.values()})
        for route in ("", "es", "ppi", "pdms", "en", "en/ppi", "en/pdms",
                      "consultoria", "en/consulting", *specialties):
            with self.subTest(route=route):
                product = "pdms" if route.endswith("pdms") else "ppi"
                if route in ("consultoria", "en/consulting"):
                    product = "consulting"
                product = specialties.get(route, product)
                lang = "en" if route.startswith("en") else "es"
                tags = Metadata(ROOT / route / "index.html").tags
                path = f"assets/social/{product}-{lang}-v1.png"
                self.assertEqual(tags["og:image"], "https://processace.com/" + path)
                self.assertEqual(tags["og:locale"], {"es": "es_CL", "en": "en_US"}[lang])
                self.assertEqual(tags["twitter:card"], "summary_large_image")
                for field in ("title", "description", "image", "image:alt"):
                    self.assertTrue(tags["og:" + field])
                    self.assertEqual(tags["og:" + field], tags["twitter:" + field])
                if route in specialties:
                    self.assertIn("ProcessAce Consulting", tags["og:image:alt"])
                    self.assertEqual(tags["og:url"], "https://processace.com/" + route + "/")
                else:
                    self.assertIn(product.upper(), tags["og:title"].upper())
                data = (ROOT / path).read_bytes()
                self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n")
                size = unpack(">II", data[16:24])
                self.assertEqual(size, (1200, 630))
                self.assertEqual(size, tuple(int(tags["og:image:" + k]) for k in ("width", "height")))

    def test_legacy_image(self):
        self.assertEqual((ROOT / "assets/og-image.png").read_bytes(),
                         (ROOT / "assets/social/ppi-es-v1.png").read_bytes())


if __name__ == "__main__":
    main()
