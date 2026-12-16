# Spec: Crewline marketing landing page

## Problem
Small SaaS teams and solo founders want to ship features faster, but they do not want to hand an AI full control of their codebase, their main branch or their production environment. Right now Crewline has no public page, so a visitor cannot learn what it does, how the human stays in control, or how to ask for early access.

## Goal
A visitor lands on one simple, polished page and, within a minute, understands:
- Crewline is a team of AI agents that takes a feature from spec to staging.
- A human approves every merge and every production release (the two human gates).
- Which agents exist and what each one does.
- Which guardrails the agents never cross.
- How to ask for early access.

The page is static: no backend, no data collection, no external requests. It works on mobile and desktop and is accessible.

### Page content (approved by the human)
Sections, in this order:

1. **Header**: product name "Crewline" and in-page links to the main sections.
2. **Hero** (`h1`): headline and subheadline about shipping features with an AI agent team while humans keep approval. Primary call to action "Request early access". Secondary call to action "See how it works", which scrolls to the How it works section.
3. **How it works** (`id="how-it-works"`): the 7-step pipeline from `CLAUDE.md`, in this order:
   1. Planner writes the spec and tickets.
   2. Architect records decisions and contracts.
   3. Engineer builds one ticket on its own branch, with tests.
   4. Code reviewer, QA and security review the change.
   5. **Human approves the merge.** (human gate)
   6. Platform deploys the merged code to staging and runs smoke tests.
   7. **Human approves production.** (human gate)

   Steps 5 and 7 are visibly marked as human gates, and that marking does not rely on colour alone (for example a text label "Human gate").
4. **Meet the agents**: the 7 agents, one line each, based on the descriptions in `.claude/agents/*.md`:
   - Planner: turns a rough idea into a written spec with acceptance criteria and small tickets.
   - Architect: decides data model, API contracts and technology choices, and records them as decision records.
   - Engineer: implements one ticket at a time, with tests, on its own branch, ending with a pull request.
   - Code reviewer: reviews the diff for correctness, readability and fit with the spec. Does not change code.
   - QA: writes and runs end-to-end tests against the acceptance criteria and blocks the PR if any fail.
   - Security: read-only review for secrets, vulnerable dependencies, auth flaws and tenant isolation.
   - Platform: handles infrastructure, CI/CD and staging deploys. Prepares production changes but never applies them.
5. **Guardrails**: the agents never:
   - commit directly to main,
   - deploy to production (a human does that),
   - read or touch secrets,
   - weaken or delete a failing test to make it pass,
   - invent product facts such as pricing, customers or legal text.
6. **FAQ**: 3 to 4 honest questions and answers. Suggested set:
   - "Does Crewline deploy to production on its own?" No. It deploys to staging only; a human approves every production release.
   - "Can it merge code without me?" No. A human approves every merge.
   - "Will the agents touch my secrets or credentials?" No. Agents never read `.env` files or credentials.
   - "What happens if a test fails?" The agents fix the code or report the problem. They never weaken or delete the test.
7. **Early access** (`id="early-access"`): short invitation to request early access, with the same early-access link as the hero. It must not contain a form or anything that looks like it collects data.
8. **Footer**: product name and a short line. No legal links (none exist yet).

### Early-access link
- The early-access destination is defined in exactly one place in the codebase, and every "Request early access" link uses it.
- Until the real destination is known, it points to the in-page `#early-access` section.
- No form, no input fields, no fake "Thanks, you're on the list" message.

## Acceptance criteria
Test type is given in brackets: **[auto]** = automated HTML check (can run without a browser), **[manual]** = manual browser check.

### Structure and content
- AC1 [auto]: Given the page HTML, when it is parsed, then it has exactly one `h1`, a `header`, a `main` and a `footer` element, the `html` element has a `lang` attribute, the page has a non-empty `<title>` containing "Crewline", and a `meta name="viewport"` tag.
- AC2 [auto]: Given the page HTML, when headings are listed in order, then no heading level is skipped (for example no `h2` followed directly by an `h4`).
- AC3 [auto]: Given the page HTML, when it is parsed, then the hero contains a link with visible text "Request early access" and a link with visible text "See how it works" whose `href` is `#how-it-works`.
- AC4 [auto]: Given the page HTML, when it is parsed, then an element with `id="how-it-works"` exists and contains an ordered list of exactly 7 steps naming, in order: planner, architect, engineer, review (code reviewer, QA, security), human approves merge, platform deploys to staging, human approves production.
- AC5 [auto]: Given the How it works list, when steps 5 and 7 are inspected, then each carries a visible text label identifying it as a human gate (not colour only), and no other step carries that label.
- AC6 [auto]: Given the page HTML, when the Meet the agents section is parsed, then it names all 7 agents (Planner, Architect, Engineer, Code reviewer, QA, Security, Platform), each with a one-line description.
- AC7 [auto]: Given the page HTML, when the Guardrails section is parsed, then it states all five rules: never commits to main, never deploys to production, never touches secrets, never weakens or deletes tests, never invents product facts.
- AC8 [auto]: Given the page HTML, when the FAQ section is parsed, then it contains between 3 and 4 question/answer pairs, and one of them states that Crewline does not deploy to production on its own.
- AC9 [auto]: Given the page HTML, when it is parsed, then an element with `id="early-access"` exists, and a `footer` exists after it.

### Early access (no fake data collection)
- AC10 [auto]: Given the page HTML, when it is parsed, then it contains no `form`, `input`, `textarea` or `select` elements.
- AC11 [auto]: Given the codebase, when every "Request early access" link is inspected, then all of them point to the same destination, and that destination is defined in exactly one place (location decided by the architect). While the real destination is unanswered, that value is `#early-access`.
- AC12 [manual]: Given a desktop browser, when the visitor clicks "Request early access" in the hero, then the browser goes to the configured destination (currently the Early access section).

### No external requests, no invented facts
- AC13 [auto]: Given the site files, when every `src`, `href` (on `link`, `script`, `img`, `source`, `iframe`), CSS `url(...)` and `@import` is inspected, then none points to another origin (no `http://`, `https://` or `//` URLs), and there are no `@font-face` rules loading remote fonts.
- AC14 [manual]: Given the page open in a browser with dev tools Network tab and cache disabled, when the page is reloaded, then every request goes to the same origin as the page.
- AC15 [auto]: Given the page HTML, when its text is searched, then it contains no price or currency amounts (for example `$`, `€`, `£`, "per month", "/mo", "pricing"), no "testimonial" section, and no links to terms, privacy or other legal pages.

### Navigation and links
- AC16 [auto]: Given the page HTML, when every in-page link (`href="#..."`) is checked, then a matching element `id` exists on the page.
- AC17 [manual]: Given a desktop browser, when the visitor clicks "See how it works", then the page scrolls to the How it works section and its heading is visible.

### Responsive
- AC18 [manual]: Given a browser at 375 px wide (mobile) and at 1280 px wide (desktop), when the visitor scrolls the full page, then there is no horizontal scrolling, no overlapping or cut-off text, and both calls to action are visible in the hero without zooming.

### Accessibility
- AC19 [manual]: Given a keyboard-only user, when they press Tab from the top of the page, then every link receives focus in a logical order with a clearly visible focus indicator, and Enter activates the focused link.
- AC20 [manual]: Given the page, when text and button colours are checked with a contrast checker, then normal text meets at least 4.5:1 and large text and UI components meet at least 3:1 against their background (WCAG 2.1 AA).
- AC21 [manual]: Given the operating system setting "reduce motion" is on, when the visitor uses "See how it works" or scrolls, then scrolling is instant and no animations or transitions play.
- AC22 [auto]: Given the page HTML, when every `img` is inspected, then each has an `alt` attribute (empty for decorative images), and every link has non-empty accessible text.
- AC23 [manual]: Given the browser zoom at 200%, when the visitor reads the page, then all content is still readable and usable without horizontal scrolling at desktop width.

## Out of scope / Later
- Pricing section. ANSWERED: none on this page.
- Testimonials, customer logos, usage numbers. ANSWERED: none on this page.
- Legal pages (terms, privacy policy, cookie notice) and footer links to them. ANSWERED: none on this page.
- A real early-access sign-up form or backend that stores data (needs privacy text first).
- Analytics or trackers (needs a privacy decision first).
- Custom web fonts, illustrations, product screenshots or demo video.
- Dark mode toggle, multiple languages, blog, docs pages.
- Custom domain, SEO and social share images (Open Graph).

## Open questions
- ANSWERED (human): Pricing, customers/quotes and legal text: none on this page; they stay out of scope (see the three QUESTIONs under "Out of scope / Later", all answered this way).
- ANSWERED (human): Real early-access destination is undecided; links keep pointing to `#early-access`. The Early access section says early access is opening soon. Instead of a "Get in touch" link that would point at itself, it shows the note "Contact details coming soon." until the real destination is known (ADR 0001).
- ANSWERED (human): "Crewline" is a working name; keep it.
- ANSWERED (human): The engineer drafts the headline and subheadline; the human approves the wording at PR review.
- ANSWERED (human): Footer has no copyright or legal entity line. Text: "Crewline (working name) · Built with an AI agent team and human review." plus a "Back to top" link.
- ANSWERED (human): No brand; the architect picks the palette and text wordmark (ADR 0004).
- ANSWERED (ADR 0001): The early-access value lives once, as `data-early-access-url` on `<html>`. Each early-access link repeats it literally in its `href` so it works without JS, and a test enforces that they match.
- ANSWERED (ADR 0002): The checks use Python 3 stdlib (`unittest` + `html.parser`) in `tests/test_landing_page.py`, run with `python3 -m unittest discover -s tests -v`.
- ANSWERED (ADR 0003): Smooth scrolling uses CSS `scroll-behavior: smooth` inside `@media (prefers-reduced-motion: no-preference)`, with no JS.
- ANSWERED (ADR 0004): The favicon is an inline SVG data URI. The page uses a system font stack and the exact palette in ADR 0004.
- Note: AC15 forbids the word "pricing", so the fifth guardrail reads "invent product facts such as prices, customers or legal text".
