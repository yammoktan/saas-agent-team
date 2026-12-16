# LP-1: Crewline marketing landing page

- **Spec:** `docs/specs/landing-page.md`
- **Branch:** `feat/LP-1-landing-page`
- **Size:** about half a day (one small static page plus checks)
- **Dependencies:** none on other tickets. Needs the architect's ADR(s) answering the technical questions in the spec (where the early-access destination lives, how HTML checks are written, scrolling approach) before engineering starts.
- **Deployable on its own:** yes. It is the only ticket for this feature.

## Goal
Ship a single static, accessible, responsive landing page for Crewline that explains what it does (the agent pipeline, the agents, the guardrails, honest FAQ) and points visitors to request early access, with no backend, no data collection and no external requests.

## Scope
Build all sections listed under "Page content" in the spec, in order: header, hero, How it works, Meet the agents, Guardrails, FAQ, Early access, footer.

- The "Request early access" destination is defined in one place and set to `#early-access` until the human answers the QUESTION in the spec.
- No pricing, testimonials, customer logos, usage numbers or legal links.
- Hero and footer wording are drafts for the human to approve at PR review (see QUESTION lines in the spec). Do not invent facts.

## Acceptance criteria covered
All of them: AC1 to AC23 in `docs/specs/landing-page.md`.

- Automated checks (must be in the test suite and pass): AC1, AC2, AC3, AC4, AC5, AC6, AC7, AC8, AC9, AC10, AC11, AC13, AC15, AC16, AC22.
- Manual browser checks (QA records results in `docs/reviews/LP-1.md`): AC12, AC14, AC17, AC18, AC19, AC20, AC21, AC23.

## Files likely touched
Paths follow the layout in `CLAUDE.md`; the architect's ADR is final on details.

- `site/index.html` (new): page markup and content.
- `site/styles.css` (new): layout, responsive rules, focus styles, reduced-motion rules.
- `site/` small script or config file (new, only if the ADR puts the early-access destination there).
- `site/favicon.*` (new, only if the ADR asks for a local favicon).
- `tests/test_landing_page.py` (new): automated checks listed above.
- PR description: list of manual checks for QA and the open QUESTION lines for the human.

## Out of scope
Everything under "Out of scope / Later" in the spec.

## Technical notes (architect)
ADRs: `docs/adr/0001` to `0004`. ADR 0001's DOM contract is binding because the tests rely on it.

- **Files:** only `site/index.html`, `site/styles.css` and `tests/test_landing_page.py`. No JS, no `main.js`, no favicon file, no `<style>` blocks or `style=""` attributes, no dependencies, no build step (ADR 0001).
- **Early access (ADR 0001):** `<html lang="en" data-early-access-url="#early-access">`. The hero and the `#early-access` section each have `<a data-early-access href="#early-access">Request early access</a>`. The section says early access is opening soon and shows `<p>Contact details coming soon.</p>`, not a "Get in touch" link. The header nav "Early access" link is plain navigation without `data-early-access`.
- **Section ids:** `top` (on `header`), `hero`, `how-it-works`, `agents`, `guardrails`, `faq`, `early-access`. Steps 5 and 7 use `<span class="gate-label">Human gate</span>`. FAQ items are `<div class="faq-item"><h3>…</h3><p>…</p></div>`.
- **Headings:** `h1` only in the hero, one `h2` per section, `h3` only for agent names and FAQ questions. The wordmark is a link, not a heading.
- **Copy:** fifth guardrail says "prices", not "pricing" (AC15). Footer text is exactly `Crewline (working name) · Built with an AI agent team and human review.` plus `<a href="#top">Back to top</a>`. Hero headline and subheadline are drafts for the human to approve at PR review.
- **Tests (ADR 0002):** one `test_acNN_*` method per automated AC, using the assertions table in ADR 0002. Run with `python3 -m unittest discover -s tests -v`.
- **CSS (ADR 0003, 0004):** use the exact reduced-motion block, non-sticky header, `scroll-margin-top: 1rem`, system font stack, palette hex values, `:focus-visible` outline and the inline SVG favicon `<link>` exactly as written in ADR 0004.
- **PR description:** list the manual ACs (AC12, AC14, AC17-AC21, AC23) for QA and note that the hero copy needs the human's approval.
