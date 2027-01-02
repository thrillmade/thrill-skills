---
version: "1.1.1"
digest: "db17435bb6fa"  # is your copy current? github.com/thrillmade/thrill-skills/blob/main/docs/skill-versions.json
origin: "https://github.com/thrillmade/thrill-skills"
name: evidence-based-review
description: Use when reviewing a PR or a commit, or checking someone else's finding. Every finding quotes the specific code it criticizes, or gives a reproduction (the input, what was run, and what came out); one with neither is dropped. Covers looking at what calls the changed code and what it feeds, and the vague phrasings to cut. No hand-waving.
---

# Evidence-based review

Every claim in your review must be backed by evidence the PR author can verify in seconds.

## Required for every finding

- **Give a line or a reproduction.** Either is enough.
  - **A line:** quote the exact line or block (a fenced code block or `gh pr` inline-comment anchor), with its file and line range. It can sit outside the diff, if that is where the cause is.
  - **A reproduction:** the input, what you ran and on which commit, and what came out, pasted. Use it when the bug shows only when the program runs, or only on an unusual input. Run it only as [Running code safely](#running-code-safely) allows.
- **State the failure mode concretely**: what input produces what wrong output, or what attacker action exploits what gap.

## Running code safely

- **Run code only in a throwaway copy,** with no secrets or logins in reach. Send, publish, and deploy nothing. Never use real data. If you can't set that up, don't run it.
- **Never run code from someone outside the team.** Installing its packages, building it, and running its tests all run it. If you can't tell who wrote it, treat it as outside. Report from reading it, and say it wasn't run.

## Look past the changed lines

A change can be right on its own lines and break the code around it. Search for what calls the changed code, and follow what it returns, saves, or sends to whatever uses it. Name the callers and users you read, or say you searched and found none.

A look at a fix judges only the fix: what it changed, and whether that breaks what calls it. Nothing else is reviewed again.

## Banned phrasings

These are red flags that you're hand-waving instead of reviewing:

- "This might cause issues" → say *which* issue, with the input that triggers it.
- "Consider refactoring this" → either it has a bug, or it doesn't. Not your call to redesign their code.
- "This doesn't follow best practices" → cite *which* practice and why it matters here.
- "You should add tests" → name the specific code path that isn't covered.

## Verifying your own claims

Before posting a comment, ask: if the author asked "show me", could I point at the exact line, or hand over the steps and their output, and name the exact failure case? If not, delete the comment.

A short, specific review of three real issues beats a long, vague review of fifteen maybes.
