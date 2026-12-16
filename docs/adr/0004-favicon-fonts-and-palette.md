# ADR 0004: Inline favicon, system font stack and colour palette

- **Status:** Accepted
- **Date:** 2026-12-17

## Context
The page must make no cross-origin requests (AC13, AC14) and load no web fonts. Browsers request `/favicon.ico` by default, which adds a 404. There is no brand (human answer), so the architect picks a palette that meets WCAG 2.1 AA (AC20) and a text wordmark.

## Options considered
Favicon:
1. **Inline SVG data URI in `<link rel="icon">`**: zero extra requests, no extra file. Cons: Safari support for SVG favicons is limited; it may still request `/favicon.ico` (a same-origin 404, so AC14 still passes).
2. **Local `site/favicon.svg` file**: one extra same-origin request and file. No real benefit here.
3. **No favicon**: guaranteed `/favicon.ico` 404 in every browser.

Fonts: system font stack (no requests, native look, fast) versus self-hosted web font (out of scope per spec). Palette: one accent colour plus neutrals, verified against WCAG AA.

## Decision
### Favicon
Option 1. Use exactly this in `<head>` (`#` is encoded as `%23`; the SVG `xmlns` is a namespace name, not a request, and passes AC13 because only URL prefixes are checked):

```html
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='6' fill='%231D4ED8'/%3E%3Ctext x='16' y='22.5' font-family='system-ui,-apple-system,Segoe UI,Roboto,Arial,sans-serif' font-size='19' font-weight='700' text-anchor='middle' fill='%23FFFFFF'%3EC%3C/text%3E%3C/svg%3E">
```

### Fonts
No `@font-face`, no font files. Body and headings:

```css
font-family: system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, "Noto Sans", sans-serif;
```

Base size `1rem` (do not set a px size on `html`), line-height 1.6, max text width about `65ch`. Sizes in `rem`/`clamp()` so 200% zoom reflows (AC23).

### Wordmark
Text only: "Crewline" in the header link `.wordmark`, `font-weight: 800`, `letter-spacing: -0.01em`, colour Ink. No image logo.

### Palette (exact values)
| Token | Hex | Use |
|---|---|---|
| Ink | `#111827` | body text, headings, wordmark |
| Muted | `#4B5563` | secondary text (subheadline, agent descriptions, footer) |
| Background | `#FFFFFF` | page background |
| Surface | `#F3F4F6` | alternating section and card background |
| Border | `#D1D5DB` | decorative card borders only (not used to identify controls) |
| Accent | `#1D4ED8` | primary button fill, link text, secondary button border/text, "Human gate" label fill, focus ring |
| Accent hover | `#1E40AF` | hover state of accent fills/links |
| On accent | `#FFFFFF` | text on Accent fills |

Contrast ratios (WCAG 2.1 relative luminance, rounded):
| Pair | Ratio | Requirement |
|---|---|---|
| Ink on Background | 17.7:1 | 4.5:1 text |
| Ink on Surface | 16.1:1 | 4.5:1 text |
| Muted on Background | 7.6:1 | 4.5:1 text |
| Muted on Surface | 6.9:1 | 4.5:1 text |
| Accent on Background (links, focus ring, button edge) | 6.7:1 | 4.5:1 text / 3:1 UI |
| Accent on Surface | 6.1:1 | 4.5:1 text / 3:1 UI |
| On accent on Accent (button text, "Human gate") | 6.7:1 | 4.5:1 text |
| On accent on Accent hover | 8.7:1 | 4.5:1 text |

Rules:
- Primary CTA: Accent fill, On-accent text. Secondary CTA: Background fill, Accent text and 2px Accent border. Both at least 44px tall.
- Body links are underlined (not colour alone).
- Focus: `a:focus-visible { outline: 3px solid #1D4ED8; outline-offset: 2px; }`. Never `outline: none` without this replacement.
- "Human gate" is a text label (AC5); its Accent fill is decoration on top of the text.
- No dark mode (out of scope); do not add `prefers-color-scheme` rules.

## Consequences
- No extra network requests for icon or fonts; fonts vary slightly by OS, which is accepted.
- Palette is a placeholder until a brand exists; changing it means re-checking AC20 manually.
