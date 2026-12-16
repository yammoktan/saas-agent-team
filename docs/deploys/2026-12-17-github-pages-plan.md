# Deploy plan: landing page on GitHub Pages (LP-2)

## What happens on merge
1. Merge of `feat/LP-2-github-pages` into `main` triggers `.github/workflows/pages.yml`.
2. `test` job runs `python3 -m unittest discover -s tests -v` (Python 3.12).
3. `deploy` job uploads only `site/` and publishes it via `actions/deploy-pages` to the `github-pages` environment.

Prerequisites (done by the orchestrator/human, not this PR): repo is public; Settings > Pages > Source = "GitHub Actions".

## URL
https://yammoktan.github.io/saas-agent-team/

## Smoke test
1. `curl -sI https://yammoktan.github.io/saas-agent-team/` returns 200.
2. `curl -sI https://yammoktan.github.io/saas-agent-team/styles.css` returns 200.
3. The page `<title>` matches `site/index.html`.
4. No external requests: browser network tab shows only the page, `styles.css` and the favicon (data URI), all from the same origin.
5. Page is styled and anchor links scroll correctly.

## Rollback
- Revert the merge commit on `main` through a PR (re-triggers the workflow and redeploys the previous content), or
- Disable Pages: Settings > Pages > unpublish, which takes the site offline immediately.

## Notes
This is a public static site; there are no migrations, secrets or production database changes. Response headers cannot be set (ADR 0005).
