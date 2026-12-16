# ADR 0001: Static site in `site/` with a single early-access destination value

- **Status:** Accepted
- **Date:** 2026-12-17

## Context
LP-1 is one marketing page with no backend, no data collection and no external requests (spec `docs/specs/landing-page.md`). `CLAUDE.md` has no stack filled in yet. The spec requires the "Request early access" destination to be defined in exactly one place (AC11), currently `#early-access`, and every link must work with JavaScript disabled.

## Options considered
1. **Plain static files, no build step, no dependencies**: nothing to install or patch, opens straight from disk or any static host, trivially auditable for external requests. Cons: no templating, so a value used by several links cannot be injected at build time.
2. **Static site generator or framework (Next.js, Astro, Eleventy)**: templating solves the single-value problem cleanly. Cons: new toolchain, `node_modules`, build step and supply-chain surface for one page. Would need its own dependency ADR. Rejected as too heavy for the scope.
3. **Single value in JS (`main.js` rewrites `href`s at load)**: one true source. Cons: links break or show a different value with JS disabled; the no-JS fallback `href` becomes a second, silently drifting copy. Rejected.
4. **Single value as an attribute on `<html>`, mirrored in each link's `href`, mirror enforced by a test**: works with no JS, one canonical declaration, and the test fails if any link drifts. Cons: changing the destination means editing the attribute plus each link (2 to 3 places in one file), but the test makes a missed one impossible to merge.

## Decision
Option 1 for the site, option 4 for the early-access value. No JavaScript at all in LP-1 (no `main.js`).

### File layout
```
site/index.html    all markup and copy
site/styles.css    all styles (no <style> blocks, no style="" attributes)
tests/test_landing_page.py   see ADR 0002
```
No other files in `site/`. Relative URLs only (`href="styles.css"`), so the page works from `file://` and from any static host.

### Early-access contract
- Canonical value: `<html lang="en" data-early-access-url="#early-access">`. The string `data-early-access-url` appears exactly once in `site/`.
- Every link that sends the visitor to the early-access destination carries the boolean attribute `data-early-access` and an `href` equal to the canonical value, written literally in the HTML (so it works without JS).
- Every link whose visible text is "Request early access" must carry `data-early-access`.
- Links that do this, for LP-1: the hero primary CTA, and the "Request early access" link in the `#early-access` section (the spec requires the section to repeat the hero link).
- Header navigation "Early access" link is plain navigation to the section (`href="#early-access"`, no `data-early-access`) and keeps pointing at the section even after the real destination is known.
- **"Get in touch" decision:** while the value is `#early-access`, a "Get in touch" link inside the `#early-access` section would point at itself, which is a dead link. So the section renders the plain text note `Contact details coming soon.` (a `<p>`, not a link). When the human supplies the real destination, the engineer changes the canonical value and the `data-early-access` `href`s, and replaces the note with `<a data-early-access href="...">Get in touch</a>`.
- To change the destination later: edit `data-early-access-url` and every `data-early-access` `href` in `site/index.html`; run the tests (ADR 0002 fails on any mismatch); update AC11's "currently `#early-access`" assertion in the same PR.

### DOM contract (tests in ADR 0002 rely on these)
| Element | Required markup |
|---|---|
| Header | `<header id="top">` containing the text wordmark link `<a class="wordmark" href="#top">Crewline</a>` (not a heading) and a `<nav aria-label="Main">` with links to `#how-it-works`, `#agents`, `#guardrails`, `#faq`, `#early-access` |
| Main | single `<main>` holding all sections below, in this order |
| Hero | `<section id="hero">` with the only `<h1>`, a subheadline `<p>`, the "Request early access" link (`data-early-access`) and `<a href="#how-it-works">See how it works</a>` |
| How it works | `<section id="how-it-works">` with an `<h2>` and one `<ol>` of exactly 7 `<li>`. Steps 5 and 7 contain `<span class="gate-label">Human gate</span>`; no other step contains the text "Human gate" |
| Agents | `<section id="agents">` with an `<h2>` and a `<ul>` of 7 `<li>`, each `<h3>Name</h3><p>one line</p>`. Names exactly: Planner, Architect, Engineer, Code reviewer, QA, Security, Platform |
| Guardrails | `<section id="guardrails">` with an `<h2>` and a `<ul>` of exactly 5 `<li>` |
| FAQ | `<section id="faq">` with an `<h2>` and 3 or 4 `<div class="faq-item">`, each `<h3>` question + `<p>` answer (always visible, no `<details>`) |
| Early access | `<section id="early-access">` with an `<h2>`, a sentence saying early access is opening soon, the `data-early-access` "Request early access" link, and `<p>Contact details coming soon.</p>` |
| Footer | `<footer>` after `<main>`, text exactly `Crewline (working name) · Built with an AI agent team and human review.` plus `<a href="#top">Back to top</a>` |

Heading outline: `h1` (hero) then one `h2` per section, `h3` only inside Agents and FAQ. No headings in header or footer.

Copy constraint: AC15 forbids the word "pricing" anywhere on the page, so the fifth guardrail reads "invent product facts such as prices, customers or legal text" (meaning unchanged from the spec).

## Consequences
- Zero install, zero build, zero dependencies; any static host or `file://` works.
- Changing the early-access destination touches a few lines in one file, guarded by a test. If the page grows to several files sharing values, revisit with a build-step ADR.
- Deployment target is not decided by this ADR (the platform step and human decide; any static host fits).
