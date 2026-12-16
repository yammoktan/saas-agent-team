# Reviews: LP-1 landing page

Branch: `feat/LP-1-landing-page` · Tests: `python3 -m unittest discover -s tests -v` → 46 passed

## Summary
| Check | Round 1 | Round 2 |
|---|---|---|
| Code review | CHANGES REQUESTED (1 Blocker, 3 Should fix) | **APPROVE** |
| QA | **PASS** (automated ACs); manual ACs pending browser | **PASS** (manual ACs checked in browser) |
| Security | **CLEAR** (2 Low) | n/a (no new surface) |

## Code review
### Round 1: CHANGES REQUESTED
- **Blocker:** at ≥62rem the step-number circle covered the "Human gate" label (breaks AC5/AC18). Confirmed in browser at 1280px.
- **Should fix:** no spacing between FAQ heading and list; "Use the link below to request a place." promised an action that does not exist; `CLAUDE.md` said "vanilla JS" (contradicts ADR 0001) and the PR description had a stale note.
- **Nits:** mobile timeline gap after gate step, duplicate CSS rules, reduced-motion test too loose, heading/AC7 test tightness.
- Orchestrator browser findings added to the round: hero indented ~128px relative to other sections; Platform card alone on the last agents row.

### Round 2: APPROVE
All round-1 items fixed (commits `9da27a2`, `21f21d3`, `a90a294`, `6970eec`, `f5a830f`). No regressions.
Two test-quality "Should fix" items were fixed by the orchestrator: the heading-skip guard test now exercises the real helper used by AC2, and the site-files test ignores dotfiles such as `.DS_Store`. Remaining nits (test naming, a substring class check, 4+3 grid assumes exactly 7 agent cards, ~12px mobile gap above the gate circle) are left as is.

## QA
Automated ACs 1–11, 13, 15, 16, 22: **PASS** (one `test_acNN_*` each, plus QA edge-case tests: unique ids, anchors resolve, no placeholder/external links, no invented numbers or claims, heading structure, no zoom lock).

Manual ACs, checked by the orchestrator in a browser (served locally on 127.0.0.1):
| AC | Result | How |
|---|---|---|
| AC12 early-access CTA reaches the section | PASS | Clicked hero CTA, section top lands at 16px |
| AC14 no external requests | PASS | Only request: same-origin `styles.css` |
| AC17 "See how it works" scrolls to section | PASS | Anchor + `scroll-margin-top` |
| AC18 responsive, no overlap | PASS | 375, 640, 992, 1280px: no horizontal scroll, no overlap (gate label wraps to two lines at 992px, readable) |
| AC19 keyboard / focus | PASS | Skip link is first focusable; visible 3px focus outline |
| AC20 contrast | PASS | Smallest text: white on #1D4ED8 at 13px bold ≈ 6.7:1 |
| AC21 reduced motion | PASS (CSS) | Reduce block disables smooth scroll, transitions, animations; asserted by test |
| AC23 200% zoom | PASS | 640px-wide viewport equivalent: no horizontal scroll |

**Verdict: PASS**

## Security
**CLEAR.** No secrets, no external resources, no scripts, forms or user input, only same-page links, no personal data.
- Low: no security headers (CSP etc.). Set them at the host when deploying: `default-src 'none'; style-src 'self'; img-src data:; frame-ancestors 'none'; base-uri 'none'; form-action 'none'`.
- Low: `.DS_Store` files exist locally; `.gitignore` excludes them and none are tracked.

## For the human at the merge gate
- Approve the draft hero headline, subheadline and eyebrow copy.
- `CLAUDE.md` was edited on this branch (product section filled in, stack line corrected).
- Early-access destination is still a placeholder (`#early-access`, "Contact details coming soon.").
