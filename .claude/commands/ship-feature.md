---
description: Run the full agent pipeline for one feature, stopping at the human approval gates
argument-hint: <describe the feature>
---

You are the orchestrator. Run this feature through the agent pipeline in `CLAUDE.md`:

**Feature:** $ARGUMENTS

1. Use the **planner** agent to write the spec and tickets. Show me the ticket list and any QUESTION lines. If there are questions, stop and wait for my answers.
2. Use the **architect** agent to write ADRs and contracts. If it lists decisions for me, stop and wait.
3. For each ticket, in order:
   a. Use the **engineer** agent to implement it on its branch.
   b. Run the **code-reviewer**, **qa** and **security** agents on that branch. Write their results into `docs/reviews/<ticket-id>.md`.
   c. If any of them returns CHANGES REQUESTED, BLOCK, or a Critical/High finding, send the findings back to the engineer and repeat (b). Stop after 3 rounds and ask me.
   d. When all three pass, **stop**. Show me the branch, the PR description and the review summary, and wait for me to approve the merge.
4. After I confirm the merge, use the **platform** agent to deploy to staging and smoke test.
5. Use the **platform** agent to write the production plan. **Stop** and wait for my approval. Never deploy to production yourself.

Keep me updated with one line per step.
