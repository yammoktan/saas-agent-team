# ADR 0002: Automated page checks with Python 3 standard library

- **Status:** Accepted
- **Date:** 2026-12-17

## Context
The spec marks AC1 to AC11, AC13, AC15, AC16 and AC22 as automated HTML checks that run without a browser. `CLAUDE.md` describes no existing test setup, and ADR 0001 forbids dependencies for this page.

## Options considered
1. **Python 3 stdlib (`unittest` + `html.parser`)**: preinstalled on macOS/Linux dev machines and CI images, no install step, no lockfile. Cons: `html.parser` is a tokenizer, so we write a ~40-line tree builder.
2. **Node + jsdom/cheerio + a test runner**: nicer DOM API. Cons: `package.json`, `node_modules`, new dependencies needing their own ADR.
3. **Playwright/browser tests**: could also cover manual ACs. Cons: heavy dependency and browser download for one static page. Revisit if the site grows.

## Decision
Option 1.

- File: `tests/test_landing_page.py`. Run: `python3 -m unittest discover -s tests -v` (from repo root). Python 3.9+.
- Paths resolved from the test file: `ROOT = Path(__file__).resolve().parent.parent`, `SITE = ROOT / "site"`.
- Parsing: a small `html.parser.HTMLParser` subclass builds a tree of `Node(tag, attrs: dict, children: list, parent)` with text nodes. Handles void elements (`area base br col embed hr img input link meta source track wbr`) and `handle_startendtag`. Helpers: `find_all(node, tag)`, `by_id(id)`, `text(node)` (concatenated text, whitespace collapsed, stripped).
- CSS: `site/styles.css` read as text and checked with regular expressions.
- One test method per AC, named `test_acNN_<short_name>`, so failures map straight to the spec.

### What each test asserts
| AC | Assertion |
|---|---|
| AC1 | exactly 1 `h1`; at least 1 `header`, exactly 1 `main`, at least 1 `footer`; `html` has non-empty `lang`; `title` text non-empty and contains "Crewline"; a `meta` with `name="viewport"` |
| AC2 | headings `h1`-`h6` in document order: first is `h1`; each next level is at most previous + 1 |
| AC3 | inside `#hero`: an `a` with text "Request early access", and an `a` with text "See how it works" and `href="#how-it-works"` |
| AC4 | `#how-it-works` contains exactly one `ol` with exactly 7 direct `li`; lower-cased text of each contains, in order: 1 "planner"; 2 "architect"; 3 "engineer"; 4 "code reviewer", "qa", "security"; 5 "human", "merge"; 6 "platform", "staging"; 7 "human", "production" |
| AC5 | steps 5 and 7 each contain an element with class `gate-label` whose text is "Human gate"; steps 1-4 and 6 contain neither that class nor the text "human gate" (case-insensitive) |
| AC6 | `#agents` has 7 `li`; their `h3` texts equal, in order, Planner, Architect, Engineer, Code reviewer, QA, Security, Platform; each `li` has a non-empty `p` |
| AC7 | `#guardrails` has exactly 5 `li`; the lower-cased section text contains "main", "production", "secret", "test" and "product facts" |
| AC8 | `#faq` has 3 or 4 `.faq-item`, each with a non-empty `h3` and `p`; at least one item's `h3` contains "production" and its `p` starts with "No" |
| AC9 | `#early-access` exists; a `footer` start tag appears after it in document order |
| AC10 | zero `form`, `input`, `textarea`, `select` elements |
| AC11 | `data-early-access-url` occurs exactly once across all files in `site/` (text search) and its value is `#early-access`; every `a` with `data-early-access` has `href` equal to it; every `a` with text "Request early access" has `data-early-access`; at least 2 such links |
| AC13 | every `src` attribute, and `href` on `link`/`script`/`img`/`source`/`iframe`, does not start (after strip, lower-cased) with `http://`, `https://` or `//`; in `styles.css` every `url(...)` and `@import` target passes the same check; `styles.css` contains no `@font-face`; `index.html` has no `<style>` element and no `style` attribute; no `.js` files in `site/`. `data:` URIs (the favicon, ADR 0004) pass because only the URL prefix is checked |
| AC15 | lower-cased visible text contains none of `$`, `€`, `£`, "per month", "/mo", "pricing", "testimonial"; no element `id`/`class` contains "testimonial"; no `a` whose `href` or text contains "terms", "privacy", "legal" or "cookie" |
| AC16 | for every `a` with `href` starting `#` and longer than `#`, an element with that `id` exists |
| AC22 | every `img` has an `alt` attribute (may be empty); every `a` has non-empty `text()` or non-empty `aria-label` |

"Visible text" for AC15 means text nodes outside `head`, `script` and `style`.

### Manual checks
AC12, AC14, AC17, AC18, AC19, AC20, AC21 and AC23 are checked by QA in a real browser (current Chrome and Safari or Firefox) and recorded in `docs/reviews/LP-1.md`. The automated suite does not claim to cover them.

## Consequences
- Anyone with Python 3 can run the suite; CI needs only a Python image.
- Tests check structure and copy keywords, not rendering; layout, contrast, focus and motion stay manual.
- Copy edits that drop a required keyword (e.g. "staging") fail the build, which is intended.
- Follow-up for the human: fill in `CLAUDE.md` "How to run tests" with the command above (agents do not edit `CLAUDE.md`).
