# LP-2: Host the landing page on GitHub Pages

## What
- `.github/workflows/pages.yml`: tests on PR and push to `main`; deploy of `site/` only on `main` or manual dispatch (needs tests, `github-pages` environment, minimal permissions, concurrency group).
- ADR 0005 and deploy plan `docs/deploys/2026-12-17-github-pages-plan.md`.
- One line added to `CLAUDE.md`. No changes to `site/`.

## Notes for the human
- Pages cannot set headers, so the CSP/frame-ancestors recommendation from the LP-1 security review is not applied; a meta CSP is a follow-up (ADR 0005).
- Repo must be public and Pages source set to "GitHub Actions" before the first deploy.
- Workflow has not run yet; first real run happens after merge.

## Test
`python3 -m unittest discover -s tests -v`
