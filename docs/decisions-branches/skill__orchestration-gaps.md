← back to [docs/timeline.md](../timeline.md)

## 2026-12-25 21:42 - The orchestration skills say how to cut a job, what runs side by side, and what a group of agents costs, and a review finding can rest on a reproduction

**Reasoning:** The skills told an orchestrator to start several builders only for separate pieces, but not how to find the pieces or price the group. The review rule dropped real bugs that no changed line shows.

**Alternatives considered:** A new skill for sizing work: every part has a home already, so orchestrating-agent-delegation takes it, A new skill for auditing a codebase: its 7 areas and the list of known issues fit in orchestrating-elite-agent-qa, Panels that vote on each finding, and an agent that resets its own tree: both contradict standing rules

**Implications:**
- evidence-based-review owns the rule on evidence, and the reviewer role repeats it in short
- A tool that installs evidence-based-review from a pinned commit keeps the old rule until its pin moves

---

## 2026-12-25 21:52 - A review runs code only in a safe copy, and pieces built at the same time each get a worktree

**Reasoning:** Letting a finding rest on a reproduction means reviewers run code, which can reach logins or live services. Two pieces on their own branches can't share a checkout, because a checkout has 1 branch.

**Alternatives considered:** Run outside code in a sandbox: nothing here proves a sandbox holds, so it is read and not run, An unpacked archive for the copy: it has no history, so many checks fail there for the wrong reason

**Implications:**
- A look at a fix judges only the fix and what calls it
- critical-issues-only and token-frugal-tooling accept a reproduction too

---

