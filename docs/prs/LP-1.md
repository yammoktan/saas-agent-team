# LP-1: Crewline marketing landing page

Spec: `docs/specs/landing-page.md`. ADRs: 0001 to 0004.

## What changed
- `site/index.html`: static page with header, hero, How it works, Meet the agents, Guardrails, FAQ, Early access, footer. No JS, no forms, no external requests.
- `site/styles.css`: system font stack, ADR 0004 palette, responsive layout (320px to wide desktop), visible `:focus-visible` outline, ADR 0003 scroll/reduced-motion rules.
- `tests/test_landing_page.py`: stdlib `unittest` checks, one `test_acNN_*` per automated AC (AC1-11, 13, 15, 16, 22) plus a few CSS contract checks.
- Design notes: "How it works" is an HTML/CSS pipeline. It is a vertical numbered timeline on mobile and 7 columns on wide screens. The two human gates have a double accent border, a filled number and a text label "Human gate", so they do not rely on colour alone. Agents are a card grid.
- Additions beyond the ADR DOM contract (nothing in the contract is changed): a "Skip to main content" link, `id="main"` on `<main>`, a meta description, a short eyebrow line in the hero and short intro lines under section headings.

## How to run locally
    python3 -m http.server 8000 --directory site
    # open http://localhost:8000

## How to test
    python3 -m unittest discover -s tests -v

Result on this branch: 46 tests, all pass.

## Manual checks for QA (record in `docs/reviews/LP-1.md`)
AC12, AC14, AC17, AC18, AC19, AC20, AC21, AC23. Not yet checked in a browser by the engineer; please look closely at the pipeline layout at 320px, 375px, about 990px (breakpoint at 62rem) and 1280px.

## For the human
- Hero headline, subheadline and the eyebrow line are drafts. Please approve the wording.
- The early-access destination is still `#early-access`; "Contact details coming soon." is shown (ADR 0001). To change it, edit `data-early-access-url` and each `data-early-access` href, then update the AC11 test.

## Round 2 changes (review fixes)
- Desktop pipeline: the "Human gate" label is now in normal flow below the step number, so it no longer overlaps the circle.
- Hero content now uses the same container left edge as the header and sections.
- FAQ list gets the same spacing under its heading as other sections; removed the redundant `.section-intro + .pipeline` selector.
- Early access intro now reads just "Early access is opening soon."
- Mobile timeline: no gap after gate step 5 and the gate circle lines up with the connector line. Merged duplicated CSS rules.
- Agents grid: 4 + 3 layout at wide widths, 2 columns with a full-width last card on tablets, single column on mobile.
- `test_reduced_motion_block` now checks each rule sits in the right media block and that `section[id]` has `scroll-margin-top: 1rem`.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
