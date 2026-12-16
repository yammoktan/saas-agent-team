# Project rules (read by every agent)

## The product
<!-- Fill these in before the first run. Agents will ask if they are blank. -->
- **Name:** Crewline (working name, placeholder chosen for the demo; check trademark before launch)
- **Hosting:** GitHub Pages via .github/workflows/pages.yml (ADR 0005).
- **What it does:** A team of AI agents that takes a feature idea from spec to staging (plan, architecture, code, code review, QA, security review, deploy), with a human approving before every merge and every production release.
- **Who it is for:** Small SaaS teams and solo founders who want to ship faster without giving up review and control.
- **Stack:** Marketing site: static HTML + CSS in `site/` (no JavaScript, per ADR 0001), no build step, no dependencies. Tests: Python 3 standard library (`unittest`) in `tests/`.
- **How to run locally:** `python3 -m http.server 8000 --directory site` then open http://localhost:8000
- **How to run tests:** `python3 -m unittest discover -s tests -v`
- **Pricing, customers, legal text:** none decided yet. Do not invent them.

## How work flows
Work moves through these agents in order. Each hands off through files, not chat.

| Step | Agent | Reads | Writes |
|------|-------|-------|--------|
| 1 | `planner` | idea from the human | `docs/specs/<feature>.md`, tickets in `docs/tickets/` |
| 2 | `architect` | spec | `docs/adr/NNNN-<decision>.md`, API/data contracts |
| 3 | `engineer` | ticket + ADRs | code + tests on branch `feat/<ticket-id>`, PR description |
| 4 | `code-reviewer`, `qa`, `security` | the branch diff | review notes in `docs/reviews/<ticket-id>.md` |
| 5 | **Human** | PR + reviews | approves merge |
| 6 | `platform` | merged main | staging deploy + smoke test report |
| 7 | **Human** | staging report | approves production |

The main Claude session is the **orchestrator**: it calls the right agent for each step, checks that each step's output exists before moving on, and stops at the two human gates.

## Hard rules for all agents
- Never commit to `main` directly. Work on a branch.
- Never deploy to production, run production database migrations, change billing/payments, or touch secrets. Prepare the change and stop for the human.
- Never read or print `.env` files or credentials. Use `.env.example` for variable names.
- Never weaken or delete a failing test to make it pass. Fix the code or report the problem.
- Never invent product facts (pricing, customers, legal text). Write `QUESTION:` in the output instead.
- Keep changes small: one ticket = one branch = one PR.
- If a step's input is missing or unclear, stop and say what is missing.

## Conventions
- Specs: `docs/specs/_template.md`
- Decisions: `docs/adr/_template.md`
- Commit messages: `<type>(<scope>): <summary>` e.g. `feat(auth): add email sign-up`
