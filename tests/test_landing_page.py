"""Automated checks for the Crewline landing page (LP-1, ADR 0002).

Run from the repo root:  python3 -m unittest discover -s tests -v
Uses only the Python 3 standard library.
"""
import re
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link",
        "meta", "source", "track", "wbr"}


class Node:
    def __init__(self, tag, attrs=None, parent=None):
        self.tag = tag
        self.attrs = attrs or {}
        self.children = []
        self.parent = parent
        self.order = 0  # document order of start tag

    @property
    def classes(self):
        return (self.attrs.get("class") or "").split()


class Text:
    def __init__(self, data, parent):
        self.data = data
        self.parent = parent
        self.tag = None


class TreeBuilder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("#root")
        self.cur = self.root
        self.counter = 0

    def _open(self, tag, attrs):
        node = Node(tag, {k: (v if v is not None else "") for k, v in attrs}, self.cur)
        self.counter += 1
        node.order = self.counter
        self.cur.children.append(node)
        return node

    def handle_starttag(self, tag, attrs):
        node = self._open(tag, attrs)
        if tag not in VOID:
            self.cur = node

    def handle_startendtag(self, tag, attrs):
        self._open(tag, attrs)

    def handle_endtag(self, tag):
        n = self.cur
        while n is not None and n.tag != tag:
            n = n.parent
        if n is not None and n.parent is not None:
            self.cur = n.parent

    def handle_data(self, data):
        self.cur.children.append(Text(data, self.cur))


def walk(node):
    for c in node.children:
        yield c
        if c.tag is not None:
            yield from walk(c)


def find_all(node, tag):
    return [n for n in walk(node) if n.tag == tag]


def text(node):
    parts = []

    def rec(n):
        for c in n.children:
            if c.tag is None:
                parts.append(c.data)
            else:
                rec(c)

    rec(node)
    return re.sub(r"\s+", " ", " ".join(parts)).strip()


def has_class(node, cls):
    return cls in node.classes


def find_class(node, cls):
    return [n for n in walk(node) if n.tag and has_class(n, cls)]


def under(node, tag):
    n = node.parent
    while n is not None:
        if n.tag == tag:
            return True
        n = n.parent
    return False


RAW = (SITE / "index.html").read_text(encoding="utf-8")
CSS = (SITE / "styles.css").read_text(encoding="utf-8")
_b = TreeBuilder()
_b.feed(RAW)
DOC = _b.root


def by_id(i):
    for n in walk(DOC):
        if n.tag and n.attrs.get("id") == i:
            return n
    return None


def direct(node, tag):
    return [c for c in node.children if c.tag == tag]


def is_external(url):
    u = url.strip().lower()
    return u.startswith(("http://", "https://", "//"))


class LandingPageTests(unittest.TestCase):
    def test_ac01_structure(self):
        self.assertEqual(len(find_all(DOC, "h1")), 1)
        self.assertGreaterEqual(len(find_all(DOC, "header")), 1)
        self.assertEqual(len(find_all(DOC, "main")), 1)
        self.assertGreaterEqual(len(find_all(DOC, "footer")), 1)
        html = find_all(DOC, "html")[0]
        self.assertTrue(html.attrs.get("lang", "").strip())
        titles = find_all(DOC, "title")
        self.assertEqual(len(titles), 1)
        self.assertIn("Crewline", text(titles[0]))
        self.assertTrue(any(m.attrs.get("name") == "viewport" for m in find_all(DOC, "meta")))

    def test_ac02_heading_order(self):
        hs = [n for n in walk(DOC) if n.tag and re.fullmatch(r"h[1-6]", n.tag)]
        levels = [int(h.tag[1]) for h in hs]
        self.assertEqual(levels[0], 1)
        for prev, nxt in zip(levels, levels[1:]):
            self.assertLessEqual(nxt, prev + 1, f"heading level skipped: h{prev} -> h{nxt}")

    def test_ac03_hero_ctas(self):
        links = find_all(by_id("hero"), "a")
        self.assertTrue(any(text(a) == "Request early access" for a in links))
        self.assertTrue(any(text(a) == "See how it works" and a.attrs.get("href") == "#how-it-works"
                            for a in links))

    def test_ac04_pipeline(self):
        sec = by_id("how-it-works")
        self.assertIsNotNone(sec)
        ols = find_all(sec, "ol")
        self.assertEqual(len(ols), 1)
        lis = direct(ols[0], "li")
        self.assertEqual(len(lis), 7)
        expected = [["planner"], ["architect"], ["engineer"],
                    ["code reviewer", "qa", "security"], ["human", "merge"],
                    ["platform", "staging"], ["human", "production"]]
        for i, (li, words) in enumerate(zip(lis, expected), 1):
            t = text(li).lower()
            for w in words:
                self.assertIn(w, t, f"step {i} missing {w!r}")

    def test_ac05_human_gates(self):
        lis = direct(find_all(by_id("how-it-works"), "ol")[0], "li")
        for i, li in enumerate(lis, 1):
            labels = find_class(li, "gate-label")
            if i in (5, 7):
                self.assertEqual(len(labels), 1, f"step {i}")
                self.assertEqual(text(labels[0]), "Human gate")
            else:
                self.assertEqual(labels, [], f"step {i}")
                self.assertNotIn("human gate", text(li).lower(), f"step {i}")

    def test_ac06_agents(self):
        sec = by_id("agents")
        lis = find_all(sec, "li")
        self.assertEqual(len(lis), 7)
        names = [text(find_all(li, "h3")[0]) for li in lis]
        self.assertEqual(names, ["Planner", "Architect", "Engineer", "Code reviewer",
                                 "QA", "Security", "Platform"])
        for li in lis:
            ps = find_all(li, "p")
            self.assertTrue(ps and text(ps[0]))

    def test_ac07_guardrails(self):
        sec = by_id("guardrails")
        self.assertEqual(len(find_all(sec, "li")), 5)
        t = text(sec).lower()
        for w in ("main", "production", "secret", "test", "product facts"):
            self.assertIn(w, t)

    def test_ac08_faq(self):
        items = find_class(by_id("faq"), "faq-item")
        self.assertIn(len(items), (3, 4))
        found = False
        for it in items:
            h3, p = find_all(it, "h3"), find_all(it, "p")
            self.assertTrue(h3 and text(h3[0]))
            self.assertTrue(p and text(p[0]))
            if "production" in text(h3[0]).lower() and text(p[0]).startswith("No"):
                found = True
        self.assertTrue(found)

    def test_ac09_early_access_before_footer(self):
        ea = by_id("early-access")
        self.assertIsNotNone(ea)
        footers = find_all(DOC, "footer")
        self.assertTrue(any(f.order > ea.order for f in footers))

    def test_ac10_no_form_controls(self):
        for tag in ("form", "input", "textarea", "select"):
            self.assertEqual(find_all(DOC, tag), [], tag)

    def test_ac11_single_early_access_destination(self):
        count = sum(p.read_text(encoding="utf-8").count("data-early-access-url")
                    for p in SITE.rglob("*") if p.is_file())
        self.assertEqual(count, 1)
        html = find_all(DOC, "html")[0]
        url = html.attrs.get("data-early-access-url")
        self.assertEqual(url, "#early-access")
        marked = [a for a in find_all(DOC, "a") if "data-early-access" in a.attrs]
        self.assertGreaterEqual(len(marked), 2)
        for a in marked:
            self.assertEqual(a.attrs.get("href"), url)
        for a in find_all(DOC, "a"):
            if text(a) == "Request early access":
                self.assertIn("data-early-access", a.attrs)

    def test_ac13_no_external_requests(self):
        for n in walk(DOC):
            if not n.tag:
                continue
            if "src" in n.attrs:
                self.assertFalse(is_external(n.attrs["src"]), n.attrs["src"])
            if n.tag in ("link", "script", "img", "source", "iframe") and "href" in n.attrs:
                self.assertFalse(is_external(n.attrs["href"]), n.attrs["href"])
        for m in re.finditer(r"url\(\s*['\"]?([^'\")]*)", CSS):
            self.assertFalse(is_external(m.group(1)), m.group(1))
        for m in re.finditer(r"@import\s+(?:url\(\s*)?['\"]?([^'\")\s;]*)", CSS):
            self.assertFalse(is_external(m.group(1)), m.group(1))
        self.assertNotIn("@font-face", CSS)
        self.assertEqual(find_all(DOC, "style"), [])
        self.assertEqual(find_all(DOC, "script"), [])
        for n in walk(DOC):
            if n.tag:
                self.assertNotIn("style", n.attrs, n.tag)
        self.assertEqual(list(SITE.rglob("*.js")), [])

    def test_ac15_no_invented_commercial_content(self):
        parts = []
        for n in walk(DOC):
            if n.tag is None and not under(n, "head") and not under(n, "script") \
                    and not under(n, "style"):
                parts.append(n.data)
        vis = re.sub(r"\s+", " ", " ".join(parts)).lower()
        for bad in ("$", "€", "£", "per month", "/mo", "pricing", "testimonial"):
            self.assertNotIn(bad, vis)
        for n in walk(DOC):
            if n.tag:
                self.assertNotIn("testimonial", n.attrs.get("id", "").lower())
                self.assertNotIn("testimonial", n.attrs.get("class", "").lower())
        for a in find_all(DOC, "a"):
            blob = (a.attrs.get("href", "") + " " + text(a)).lower()
            for w in ("terms", "privacy", "legal", "cookie"):
                self.assertNotIn(w, blob)

    def test_ac16_anchors_resolve(self):
        ids = {n.attrs["id"] for n in walk(DOC) if n.tag and "id" in n.attrs}
        for a in find_all(DOC, "a"):
            href = a.attrs.get("href", "")
            if href.startswith("#") and len(href) > 1:
                self.assertIn(href[1:], ids, href)

    def test_ac22_alt_and_link_text(self):
        for img in find_all(DOC, "img"):
            self.assertIn("alt", img.attrs)
        for a in find_all(DOC, "a"):
            self.assertTrue(text(a) or a.attrs.get("aria-label", "").strip(), a.attrs)


class CssContractTests(unittest.TestCase):
    """Checks for ADR 0003 and 0004 rules that are cheap to verify in text."""

    def test_reduced_motion_block(self):
        self.assertIn("@media (prefers-reduced-motion: no-preference)", CSS)
        self.assertRegex(CSS, r"scroll-behavior:\s*smooth")
        self.assertIn("@media (prefers-reduced-motion: reduce)", CSS)
        self.assertIn("animation: none !important", CSS)
        self.assertIn("transition: none !important", CSS)

    def test_focus_style_and_no_dark_mode(self):
        self.assertIn("a:focus-visible { outline: 3px solid #1D4ED8; outline-offset: 2px; }", CSS)
        self.assertNotIn("prefers-color-scheme", CSS)
        self.assertNotRegex(CSS, r"outline:\s*none")

    def test_skip_link_target_exists(self):
        skips = find_class(DOC, "skip-link")
        self.assertEqual(len(skips), 1)
        target = skips[0].attrs["href"][1:]
        self.assertEqual([m.attrs.get("id") for m in find_all(DOC, "main")], [target])


if __name__ == "__main__":
    unittest.main()
