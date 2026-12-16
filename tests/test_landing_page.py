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



def heading_skip(levels):
    """Return the first (prev, next) pair where a heading level is skipped, else None."""
    for prev, nxt in zip(levels, levels[1:]):
        if nxt > prev + 1:
            return (prev, nxt)
    return None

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
        self.assertIsNone(heading_skip(levels), f"heading level skipped: {heading_skip(levels)}")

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
        no_pref = re.search(
            r"@media \(prefers-reduced-motion: no-preference\)\s*\{(.*?)\n\}", CSS, re.S)
        self.assertIsNotNone(no_pref)
        self.assertRegex(no_pref.group(1), r"scroll-behavior:\s*smooth")
        reduce_ = re.search(
            r"@media \(prefers-reduced-motion: reduce\)\s*\{(.*?)\n\}", CSS, re.S)
        self.assertIsNotNone(reduce_)
        self.assertIn("animation: none !important", reduce_.group(1))
        self.assertIn("transition: none !important", reduce_.group(1))
        self.assertIn("scroll-behavior: auto !important", reduce_.group(1))
        self.assertRegex(CSS, r"section\[id\]\s*\{[^}]*scroll-margin-top:\s*1rem")

    def test_focus_style_and_no_dark_mode(self):
        self.assertIn("a:focus-visible { outline: 3px solid #1D4ED8; outline-offset: 2px; }", CSS)
        self.assertNotIn("prefers-color-scheme", CSS)
        self.assertNotRegex(CSS, r"outline:\s*none")

    def test_skip_link_target_exists(self):
        skips = find_class(DOC, "skip-link")
        self.assertEqual(len(skips), 1)
        target = skips[0].attrs["href"][1:]
        self.assertEqual([m.attrs.get("id") for m in find_all(DOC, "main")], [target])


class EdgeCaseTests(unittest.TestCase):
    """Extra QA checks beyond the ADR 0002 table (LP-1)."""

    def test_ids_unique(self):
        ids = [n.attrs["id"] for n in walk(DOC) if n.tag and "id" in n.attrs]
        dupes = {i for i in ids if ids.count(i) > 1}
        self.assertEqual(dupes, set())
        for i in ids:
            self.assertTrue(i.strip() and " " not in i, repr(i))

    def test_required_section_ids_in_order(self):
        order = ["top", "hero", "how-it-works", "agents", "guardrails", "faq", "early-access"]
        nodes = [by_id(i) for i in order]
        for i, n in zip(order, nodes):
            self.assertIsNotNone(n, i)
        self.assertEqual([n.order for n in nodes], sorted(n.order for n in nodes))
        self.assertEqual(nodes[0].tag, "header")

    def test_nav_links_cover_main_sections(self):
        navs = find_all(DOC, "nav")
        self.assertEqual(len(navs), 1)
        self.assertTrue(navs[0].attrs.get("aria-label"))
        hrefs = {a.attrs.get("href") for a in find_all(navs[0], "a")}
        for h in ("#how-it-works", "#agents", "#guardrails", "#faq", "#early-access"):
            self.assertIn(h, hrefs)
        for a in find_all(navs[0], "a"):
            self.assertNotIn("data-early-access", a.attrs)

    def test_no_empty_or_placeholder_hrefs(self):
        for a in find_all(DOC, "a"):
            href = a.attrs.get("href", "").strip()
            self.assertNotIn(href, ("", "#", "javascript:void(0)"), a.attrs)
            self.assertFalse(href.lower().startswith("javascript:"), href)
            self.assertFalse(is_external(href), href)
            self.assertFalse(href.lower().startswith(("mailto:", "tel:")), href)

    def test_headings_structure(self):
        self.assertEqual(find_all(by_id("hero"), "h1") and len(find_all(DOC, "h1")), 1)
        self.assertEqual(len(find_all(by_id("hero"), "h1")), 1)
        for sid in ("how-it-works", "agents", "guardrails", "faq", "early-access"):
            self.assertEqual(len(find_all(by_id(sid), "h2")), 1, sid)
        self.assertEqual(len(find_all(DOC, "h2")), 5)
        for h in find_all(DOC, "h3"):
            self.assertTrue(under_id(h, "agents") or under_id(h, "faq"))
        for h in [n for n in walk(DOC) if n.tag in ("h4", "h5", "h6")]:
            self.fail("unexpected " + h.tag)
        for h in [n for n in walk(DOC) if n.tag and re.fullmatch(r"h[1-6]", n.tag)]:
            self.assertTrue(text(h), "empty heading " + h.tag)
            self.assertFalse(under(h, "header") or under(h, "footer"))

    def test_heading_check_would_detect_skip(self):
        # Guards the AC2 logic itself against being a no-op.
        self.assertEqual(heading_skip([1, 2, 4]), (2, 4))
        self.assertIsNone(heading_skip([1, 2, 3, 2, 3]))

    def test_accessible_names_for_media(self):
        self.assertEqual(find_all(DOC, "img"), [])
        for svg in find_all(DOC, "svg"):
            ok = svg.attrs.get("aria-hidden") == "true" or svg.attrs.get("aria-label") \
                or find_all(svg, "title")
            self.assertTrue(ok, "svg without accessible name or aria-hidden")
        for tag in ("button", "iframe", "video", "audio", "canvas", "object", "embed"):
            self.assertEqual(find_all(DOC, tag), [], tag)
        for n in walk(DOC):
            if n.tag and n.attrs.get("role") == "img":
                self.assertTrue(n.attrs.get("aria-label") or n.attrs.get("aria-labelledby"))

    def test_nav_and_landmarks_labelled_and_wordmark_not_heading(self):
        wm = find_class(DOC, "wordmark")
        self.assertEqual(len(wm), 1)
        self.assertEqual(wm[0].tag, "a")
        self.assertEqual(wm[0].attrs.get("href"), "#top")
        self.assertEqual(text(wm[0]), "Crewline")

    def test_skip_link_is_first_focusable(self):
        first = next(n for n in walk(DOC) if n.tag == "a")
        self.assertIn("skip-link", first.classes)
        self.assertEqual(first.attrs.get("href"), "#main")
        self.assertEqual(by_id("main").tag, "main")

    def test_early_access_section_contents(self):
        ea = by_id("early-access")
        t = text(ea)
        self.assertIn("Contact details coming soon.", t)
        self.assertIn("opening soon", t.lower())
        self.assertNotIn("get in touch", text(DOC).lower())
        self.assertNotIn("thanks", text(DOC).lower())
        self.assertNotIn("you're on the list", text(DOC).lower())
        self.assertEqual(len([a for a in find_all(ea, "a") if "data-early-access" in a.attrs]), 1)
        self.assertEqual(len([a for a in find_all(by_id("hero"), "a")
                              if "data-early-access" in a.attrs]), 1)
        self.assertIsNone(re.search(r"\bonsubmit|\bonclick|contenteditable", RAW, re.I))

    def test_footer_text_exact(self):
        footers = find_all(DOC, "footer")
        self.assertEqual(len(footers), 1)
        ps = find_all(footers[0], "p")
        self.assertEqual(text(ps[0]),
                         "Crewline (working name) \u00b7 Built with an AI agent team and human review.")
        links = find_all(footers[0], "a")
        self.assertEqual([(text(a), a.attrs.get("href")) for a in links], [("Back to top", "#top")])
        self.assertFalse(under(footers[0], "main"))

    def test_guardrail_wording(self):
        t = text(by_id("guardrails")).lower()
        self.assertIn("prices", t)
        self.assertNotIn("pricing", t)
        lis = [text(li).lower() for li in find_all(by_id("guardrails"), "li")]
        for kw in ("main", "production", "secret", "delete", "product facts"):
            self.assertTrue(any(kw in x for x in lis), kw)
        for x in lis:
            self.assertTrue(x.startswith("never"), x)

    def test_faq_all_answers_start_with_expected_polarity(self):
        items = find_class(by_id("faq"), "faq-item")
        qa = {text(find_all(i, "h3")[0]): text(find_all(i, "p")[0]) for i in items}
        merge = [a for q, a in qa.items() if "merge" in q.lower()]
        secrets = [a for q, a in qa.items() if "secret" in q.lower()]
        self.assertTrue(merge and merge[0].startswith("No"))
        self.assertTrue(secrets and secrets[0].startswith("No"))
        prod = [a for q, a in qa.items() if "production" in q.lower()]
        self.assertIn("staging", prod[0].lower())

    def test_pipeline_step_order_by_position(self):
        lis = direct(find_all(by_id("how-it-works"), "ol")[0], "li")
        keys = ["planner", "architect", "engineer", "code reviewer", "human", "platform", "human"]
        for li, k in zip(lis, keys):
            self.assertTrue(text(li).lower().startswith(k) or
                            text(li).lower().startswith("human gate " + k), text(li))
        self.assertEqual(len([n for n in walk(DOC) if n.tag == "ol"]), 1)

    def test_hero_has_both_ctas_and_only_those(self):
        links = find_all(by_id("hero"), "a")
        self.assertEqual(sorted(text(a) for a in links),
                         ["Request early access", "See how it works"])

    def test_page_text_has_no_numbers_claims(self):
        vis = text(find_all(DOC, "body")[0])
        self.assertIsNone(re.search(r"\d+\s*%", vis))
        self.assertIsNone(re.search(r"\b\d[\d,]*\+?\s*(customers|users|teams|companies)", vis, re.I))
        for w in ("trusted by", "customers love", "free trial", "sign up", "subscribe", "newsletter"):
            self.assertNotIn(w, vis.lower())

    def test_html_well_formed_basics(self):
        self.assertTrue(RAW.lstrip().lower().startswith("<!doctype html>"))
        self.assertTrue(any(m.attrs.get("charset", "").lower() == "utf-8"
                            for m in find_all(DOC, "meta")))
        for tag in ("section", "div", "ul", "ol", "li", "main", "header", "footer", "nav"):
            self.assertEqual(len(re.findall(r"<%s[\s>]" % tag, RAW)),
                             len(re.findall(r"</%s>" % tag, RAW)), tag)
        self.assertEqual(len(find_all(DOC, "body")), 1)
        self.assertEqual(len(find_all(DOC, "head")), 1)
        self.assertEqual([s.attrs.get("href") for s in find_all(DOC, "link")
                          if s.attrs.get("rel") == "stylesheet"], ["styles.css"])
        self.assertTrue((SITE / "styles.css").is_file())

    def test_only_expected_site_files(self):
        files = sorted(p.name for p in SITE.rglob("*")
                       if p.is_file() and not p.name.startswith("."))
        self.assertEqual(files, ["index.html", "styles.css"])

    def test_inline_svg_favicon_is_local_data_uri(self):
        icons = [l for l in find_all(DOC, "link") if "icon" in l.attrs.get("rel", "")]
        self.assertEqual(len(icons), 1)
        self.assertTrue(icons[0].attrs["href"].startswith("data:image/svg+xml"))


class CssEdgeTests(unittest.TestCase):
    def test_no_external_urls_anywhere_in_css(self):
        stripped = re.sub(r"/\*.*?\*/", "", CSS, flags=re.S)
        self.assertNotRegex(stripped, r"(?i)(https?:)?//[a-z0-9]")
        self.assertNotIn("@import", stripped)
        self.assertNotRegex(stripped, r"(?i)url\(")

    def test_braces_balanced(self):
        self.assertEqual(CSS.count("{"), CSS.count("}"))
        self.assertEqual(CSS.count("/*"), CSS.count("*/"))

    def test_html_not_sticky_and_no_fixed_header(self):
        self.assertNotRegex(CSS, r"position:\s*(sticky|fixed)")

    def test_no_horizontal_overflow_risks(self):
        self.assertNotRegex(CSS, r"overflow-x:\s*scroll")
        self.assertNotRegex(CSS, r"(?<![-\w])width:\s*\d{3,}px")
        self.assertNotRegex(CSS, r"min-width:\s*\d{3,}px")
        self.assertIn("box-sizing: border-box", CSS)

    def test_no_user_zoom_lock_and_fonts_system(self):
        self.assertNotIn("user-scalable", RAW)
        self.assertNotIn("maximum-scale", RAW)
        self.assertNotRegex(CSS, r"(?<![\w-])font-size:\s*\d+(\.\d+)?px")
        self.assertIn("system-ui", CSS)

    def test_focus_visible_not_removed_for_buttons(self):
        self.assertNotRegex(CSS, r":focus\s*\{[^}]*outline:\s*(none|0)")
        self.assertNotRegex(CSS, r"outline:\s*0")

    def test_reduced_motion_covers_transition_in_use(self):
        # Any transition or animation must be neutralised under reduce.
        reduce_block = CSS.split("@media (prefers-reduced-motion: reduce)")[1]
        self.assertIn("transition: none !important", reduce_block)
        self.assertIn("scroll-behavior: auto !important", reduce_block)
        smooth = CSS.split("@media (prefers-reduced-motion: no-preference)")[1].split("}")[0]
        self.assertIn("scroll-behavior: smooth", smooth)
        # smooth scrolling must not exist outside the no-preference block
        self.assertEqual(len(re.findall(r"scroll-behavior:\s*smooth", CSS)), 1)

    def test_scroll_margin_and_palette(self):
        self.assertRegex(CSS, r"scroll-margin-top:\s*1rem")
        for hexv in ("#111827", "#4B5563", "#FFFFFF", "#F3F4F6", "#D1D5DB", "#1D4ED8", "#1E40AF"):
            self.assertIn(hexv, CSS)

    def test_every_class_in_html_is_styled_or_hook(self):
        used = {c for n in walk(DOC) if n.tag for c in n.classes}
        hooks = {"container", "cta-section"}  # unstyled hooks (cta-section is unused in CSS; harmless)
        for c in used - hooks:
            self.assertIn("." + c, CSS, f"class {c} has no CSS rule")


def under_id(node, i):
    n = node.parent
    while n is not None:
        if n.attrs.get("id") == i:
            return True
        n = n.parent
    return False


if __name__ == "__main__":
    unittest.main()
