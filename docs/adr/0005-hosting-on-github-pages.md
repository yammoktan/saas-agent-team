# ADR 0005: Host the landing page on GitHub Pages

- **Status:** Accepted
- **Date:** 2026-12-17

## Context
The site is static files in `site/` with no build step (ADR 0001). It needs a free, low-maintenance host with deploys from CI. The human chose GitHub Pages.

## Options considered
1. **GitHub Pages, public repo, deployed by GitHub Actions**: no extra account or secrets (uses OIDC via `id-token`), deploys only the `site/` directory. Cons: repo must be public on the free plan; no custom response headers; project URL has a `/saas-agent-team/` path prefix.
2. **Netlify**: supports a `_headers` file, previews per PR. Cons: second account and token or app install, one more vendor.
3. **Cloudflare Pages**: custom headers, fast CDN. Cons: second account and token, one more vendor.

## Decision
Option 1. Workflow: `.github/workflows/pages.yml`. Tests run on pull requests and on pushes to `main`; deploy runs only after tests pass, on `main` or manual dispatch, with minimal permissions and a concurrency group. Only `site/` is uploaded. Relative URLs (ADR 0001) keep the page working under the path prefix.

## Consequences
- The repo is public, so nothing secret may ever be committed.
- Pages cannot set response headers, so the security review's recommendation (`default-src 'none'; style-src 'self'; img-src data:; frame-ancestors 'none'; base-uri 'none'; form-action 'none'`, `docs/reviews/LP-1.md`) cannot be applied at the host.
- Follow-up (separate ticket, not in LP-2): add `<meta http-equiv="Content-Security-Policy">` to `site/index.html` to cover most of it. `frame-ancestors` is ignored in meta tags, so clickjacking protection is not available on this host. Risk is low (no forms, no auth, no data). Moving to Netlify or Cloudflare Pages would be needed if headers become a requirement.
- Rollback and smoke steps: `docs/deploys/2026-12-17-github-pages-plan.md`.
