# SaaS agent team (Claude Code starter kit)

A team of Claude Code subagents that plan, design, build, review, test and deploy a SaaS. You approve before merges and before anything reaches production.

## What's inside
```
CLAUDE.md                     Shared rules every agent reads (fill in "The product" first)
.claude/agents/
  planner.md                  Idea -> spec + tickets
  architect.md                Data model, API contracts, ADRs
  engineer.md                 Builds one ticket per branch, with tests
  code-reviewer.md            Reviews the diff (read-only)
  qa.md                       End-to-end tests, blocks failures
  security.md                 Secrets, auth, tenant isolation (read-only)
  platform.md                 CI/CD, infra as code, staging deploys
.claude/commands/ship-feature.md   /ship-feature runs the whole pipeline
.claude/settings.json         Blocks reading .env, force-push, terraform apply
docs/specs/_template.md       Spec template
docs/adr/_template.md         Decision record template
```

## Setup
1. Install Claude Code and sign in.
2. Create a new git repo and copy everything in this folder into it (including the hidden `.claude` folder).
3. Fill in **The product** section of `CLAUDE.md` (what it does, stack, how to run and test).
4. Run `claude` in the repo and type `/agents` to check the seven agents are listed.

## Use
- Whole pipeline: `/ship-feature Users can sign up with email and see an empty dashboard`
- One agent: "Use the planner agent to spec out team invitations"

## Start small
Run your first feature with just planner, engineer and code-reviewer. Add QA, security and platform once that loop is reliable. When it's working well, you can move the same agent prompts into the Claude Agent SDK or GitHub Actions so it runs without you at a terminal. The two approval gates stay either way.
