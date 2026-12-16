# ADR 0003: Smooth scrolling with CSS only, respecting reduced motion

- **Status:** Accepted
- **Date:** 2026-12-17

## Context
"See how it works" must scroll to `#how-it-works` (AC17), work without JavaScript (ADR 0001: no JS), and be instant with no animations when the OS "reduce motion" setting is on (AC21).

## Options considered
1. **CSS `scroll-behavior: smooth` gated by `prefers-reduced-motion: no-preference`**: native, no JS, anchors work even if CSS fails to load. Users who ask for reduced motion (or browsers that don't report the preference) get instant jumps.
2. **JS `scrollIntoView({behavior: "smooth"})`**: more control. Cons: needs JS, must re-implement the motion check, and breaks the no-JS rule.
3. **No smooth scrolling**: simplest and fully acceptable. Cons: slightly less polished on desktop.

## Decision
Option 1. Exact CSS in `site/styles.css`:

```css
@media (prefers-reduced-motion: no-preference) {
  html { scroll-behavior: smooth; }
}

@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation: none !important;
    transition: none !important;
    scroll-behavior: auto !important;
  }
}

section[id] { scroll-margin-top: 1rem; }
```

- In-page links are plain `<a href="#id">`; the browser handles the jump.
- The header is **not** sticky (keeps 200% zoom usable, AC23, and avoids covering anchored headings, AC17). If a sticky header is ever added, raise `scroll-margin-top` to its height.
- Any hover/focus transitions must be short (150ms or less) and are disabled by the reduce block above. No other animations on the page.

## Consequences
- No JS, no dependency; behaviour degrades to an instant jump everywhere it is not supported.
- AC17 and AC21 remain manual browser checks (ADR 0002).
