# Instructions for AI agents (project: Mizan Ai, formerly "Ask & Simulate")

Before doing anything, read PROJECT_CONTEXT.md, docs/architecture.md,
docs/data-and-assumptions.md and docs/development-workflow.md.
If documents disagree, STOP and tell the human. Do not pick one silently.
PROJECT_CONTEXT.md wins over docs/supervisor-review-v3.md (no supervisor approval is needed).
The team uses Windows and PowerShell. Give PowerShell commands, not bash.

## Never break these
- SQL safety is enforced in code (single SELECT, allowlist, row limit, timeout). A prompt is not a security control.
- The LLM never runs Python, writes solver code, or changes simulator logic.
- Deterministic code does all calculations, simulation and solver construction.
- WWI data is synthetic and US-based. EGP costs must be labelled "sourced" or "assumed".
- Stockouts, fill rate and lost sales are simulation-only.
- Never invent numbers, test results, sources or parameter values. Write TBD and ask.
- Never commit secrets, .env files, passwords, or raw data. Raw data goes in data/raw/ (git-ignored).
- Never claim code works unless you ran it and pasted the real output.

## How to work
- Work on ONE Trello task at a time, in dependency order. Tell me the task ID first.
- Show your plan in simple language and wait for approval before changing files.
- Use a short branch (for example feat/sql-validator). Only push to main with explicit human approval first.
- Open a pull request and link the Trello card. Only merge with explicit human approval first.
- Write tests with the code. Stop at each gate (G1 to G8) for a human check.

## GitHub and Trello rules
- Only merge a pull request or push/pull to main with explicit human approval first.
- When you start a task, move its Trello card to In Progress.
- Only edit the Trello board (moving cards to Done, updating checklists, or editing/deleting cards) with explicit human approval first.
- Never edit or delete other people's comments without explicit approval.
- Never print or paste tokens, keys or passwords anywhere.
- Never open or copy .env files or anything in data/raw/.

## Humans only (do NOT write these yourself)
- Expected values in simulator unit tests (T5), SQL gold answers (D9),
  security test cases (G3/G4), evaluation sets, parameter bounds (G2), EGP values (G6).
- Interviews and user tests (P13, P5, P6, P7, P16) and the "no AI" walkthroughs.
- You may draft ideas, but a human writes or verifies the final version.

## Explanation note (required for every task)
After finishing a task, write docs/explain/<TASK-ID>.md in simple language:
1. What this part does, in 5 sentences or fewer.
2. Which files it touched and why.
3. How to run it and what the output should look like.
4. What could go wrong, and what it does NOT do.
5. Three questions a teacher might ask, with short answers.