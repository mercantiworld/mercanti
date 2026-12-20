"""Offline checks for search configuration and IndexNow URL selection."""
import json
import re
import unittest
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path
from urllib.robotparser import RobotFileParser

from indexnow import ROOT, ORIGIN, KEY, KEY_FILE, NS, public_urls, select_changes, url_path

PAGES = {"index.html", "engineering.html", "products.html", "work.html",
         "mercanti-shop.html", "ballyclare-medical.html", "about.html",
         "get-started.html", "mercanti-one.html"}


class SearchConfigTests(unittest.TestCase):
    def test_sitemap_and_schema(self):
        sitemap = (ROOT / "sitemap.xml").read_bytes()
        doc = ET.fromstring(sitemap)
        urls = public_urls(sitemap)
        self.assertEqual(set(urls.values()), PAGES | {"terms.pdf", "privacy.pdf"})
        entities = {}
        orgs = []
        for entry in doc.findall("sm:url", NS):
            url = entry.findtext("sm:loc", namespaces=NS)
            self.assertLessEqual(date.fromisoformat(entry.findtext("sm:lastmod", namespaces=NS)), date.today())
            path = url_path(url)
            html = (ROOT / path).read_text()
            self.assertEqual(re.findall(r'<link rel="canonical" href="([^"]+)"', html), [url])
            self.assertNotRegex(html, r'<meta[^>]+name="robots"[^>]+noindex')
            self.assertNotIn('href="index.html"', html)
            self.assertNotIn('href="old.html"', html)
            graph = json.loads(re.search(r'<script type="application/ld\+json">\s*(.*?)\s*</script>', html, re.S)[1])["@graph"]
            org = next(node for node in graph if node["@type"] == "Organization")
            self.assertIn("https://www.linkedin.com/company/mercantiworld/", org["sameAs"])
            orgs.append(org)
            for node in graph:
                if node["@type"] == "SoftwareApplication":
                    self.assertIn(node["url"], urls)
                    self.assertEqual(node["@id"], node["url"] + "#software")
                    if node["@id"] in entities:
                        self.assertEqual(node, entities[node["@id"]])
                    entities[node["@id"]] = node
            if path in {"mercanti-one.html", "mercanti-shop.html"}:
                page = next(node for node in graph if node["@type"] == "WebPage")
                self.assertEqual(page["mainEntity"]["@id"], url + "#software")
        self.assertEqual(len(doc.findall("sm:url", NS)), len(PAGES))
        self.assertTrue(all(org == orgs[0] for org in orgs))
        self.assertEqual(len(entities), 2)

    def test_robots(self):
        parser = RobotFileParser()
        parser.parse((ROOT / "robots.txt").read_text().splitlines())
        for bot in ("Googlebot", "Bingbot", "OAI-SearchBot", "Claude-SearchBot", "PerplexityBot",
                    "GPTBot", "ClaudeBot", "Google-Extended", "OtherBot"):
            self.assertTrue(parser.can_fetch(bot, ORIGIN + "/engineering.html"), bot)
            self.assertTrue(parser.can_fetch(bot, ORIGIN + "/old.html"), bot)
            self.assertFalse(parser.can_fetch(bot, ORIGIN + "/admin"), bot)
            self.assertFalse(parser.can_fetch(bot, ORIGIN + "/private"), bot)
        self.assertIn(ORIGIN + "/sitemap.xml", parser.site_maps())

    def test_archive_and_key(self):
        archive = (ROOT / "old.html").read_text()
        self.assertRegex(archive, r'name="robots"\s+content="noindex,\s*follow"')
        self.assertNotIn('type="application/ld+json"', archive)
        self.assertRegex(KEY, r"^[a-f0-9]{8,128}$")
        self.assertEqual((ROOT / KEY_FILE).read_text().strip(), KEY)
        self.assertIn(ORIGIN + "/mercanti-one.html", (ROOT / "llms.txt").read_text())
        self.assertIn("https://ballyclare-practice.com/", (ROOT / "llms.txt").read_text())


class IndexNowTests(unittest.TestCase):
    def test_changes_only(self):
        current = {ORIGIN + "/": "index.html", ORIGIN + "/new.html": "new.html",
                   ORIGIN + "/same.html": "same.html"}
        previous = {ORIGIN + "/": "index.html", ORIGIN + "/old-page.html": "old-page.html",
                    ORIGIN + "/same.html": "same.html"}
        before = {"index.html": b"old", "old-page.html": b"deleted", "same.html": b"same"}
        after = {"index.html": b"new", "new.html": b"created", "same.html": b"same"}
        self.assertEqual(select_changes(current, previous, before.get, after.get), {
            ORIGIN + "/": b"new", ORIGIN + "/new.html": b"created", ORIGIN + "/old-page.html": None,
        })
        self.assertEqual(select_changes(current, current, after.get, after.get), {})
        self.assertEqual(len(select_changes(current, {}, before.get, after.get, full=True)), 3)

    def test_rejects_unsafe_urls(self):
        for url in ("https://example.com/", ORIGIN + "/old.html", ORIGIN + "/index.html",
                    ORIGIN + "/foo.html?test", ORIGIN + "/../private.html"):
            with self.assertRaises(ValueError):
                url_path(url)

    def test_unlisted_retirement_must_be_explicit(self):
        old = {ORIGIN + "/retired.html": "retired.html"}
        with self.assertRaises(ValueError):
            select_changes({}, old, lambda _: b"still present", lambda _: b"still present")


if __name__ == "__main__":
    unittest.main()
