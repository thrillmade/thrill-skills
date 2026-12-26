# Sources: orchestrating-agent-delegation

Why [orchestrating-agent-delegation](../SKILL.md) holds what it holds: the research trail for maintainers. The skill states each rule as the catalog's own opinion; this file records where each came from. The web pages were read in December 2026.

## From practice

- The orchestrator's role, the brief, roles as files, and the checks on a "done": multi-agent work run in this studio, including the skill-unification build (PR #136).
- Cutting the job, comparing file lists, and the base commit in the brief: #169, with its field reports. A worktree cut from the wrong branch was caught by the agent's first check there. The issue also proposed that the agent rebase or reset its own tree; the skill refuses that, because the orchestrator makes the tree and a brief forbids `reset --hard`.
- The first check in a brief proves the folder, the branch, and the base commit, because the base commit alone is also in the history of other checkouts of the same repository.
- Whole-suite numbers from a shared checkout: the field report of 2026-08-13 on #169.
- Fewer agents before cheaper ones, and looking at what survived: #154, moved into #169.

## House rulings

One builder for each piece, the size of the review, one fix pass, one look at the fix, one designer for a whole surface, subagents never commit, a worktree for each piece built at the same time on its own branch, and who merges to `main`. #169 also asked for panels that vote on each finding and for searches repeated until they come back empty. Both contradict the review ruling, so the skill leaves them out.

## Published pages

- Google, [Small CLs](https://google.github.io/eng-practices/review/developer/small-cls.html), advisory: "the right size for a CL is one self-contained change"; "The CL should include related test code." Principle 3 applies the same idea to an agent's piece.
- Claude Code, [Create custom subagents](https://code.claude.com/docs/en/sub-agents.md), describes one tool's behavior: a worktree copy "branches from your default branch" by default "rather than the parent session's `HEAD`"; the model falls back to "The main conversation's model" when nothing else names one. Principles 2 and 5.
- Claude Code, [Dynamic workflows](https://code.claude.com/docs/en/workflows.md), describes one tool's behavior: "To gauge the spend before committing to a large task, run the workflow on a small slice first"; "When nothing else assigns one, the agent runs on your session's model"; "The first agent whose prompt differs from the previous run [...] runs again, and so does every agent after it, even ones that completed." The cost section and principle 2. The page names the prompt only; keeping the model and options unchanged too comes from practice.
