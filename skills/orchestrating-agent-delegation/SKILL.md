---
version: "2.0.0"
digest: "ca0a3852fe07"  # is your copy current? github.com/thrillmade/thrill-skills/blob/main/docs/skill-versions.json
origin: "https://github.com/thrillmade/thrill-skills"
name: orchestrating-agent-delegation
description: |
  Use when about to dispatch a subagent (or multiple) to execute work, when writing a prompt for another agent that will do the coding, when planning parallel work across agents, when deciding how many agents review a finished piece, or when a subagent reports "done" and you're about to trust its summary instead of the diff. Names the CTO-as-orchestrator model, one builder per piece, which model to name (the role file's; with no file, haiku for exploration, sonnet for build + review + scoped fixes, opus for design agents and load-bearing architecture), the trust-but-verify discipline (verify every "done" against the diff, don't trust the agent's summary), the review rule (one refute-first reviewer that did not build it, two on risky work, one look at the fix, then stop), the design→rule→build separation that prevents agents from silently picking architecture, and the "never delegate the 'should we?' question" rule. Cite when a prompt says "decide whether to do X" (smell — the orchestrator should decide already), when a reviewer is prompted to grade rather than break the work, when a panel or a second full review is planned for one piece, when a single agent is asked to both design and build a non-trivial slice, or when a fix agent is dispatched per-finding instead of batched.
---

# Orchestrating agent delegation

The **general delegation mechanics** — briefs, model tiering, verification — for the orchestrator agent (the "CTO layer") that stays in the judgment layer while subagents execute.

## When to use

- Dispatching subagents to non-trivial work, or writing the prompt for the coding agent.
- Planning parallel work across agents.
- Deciding how a finished piece gets reviewed.

## When NOT to use

- Single-shot trivial tasks (typo fix, one-line rename) — direct action beats delegation overhead.
- When you are the executing agent, not the orchestrator — this skill is the layer above.

## Core principles

**1. The orchestrator owns synthesis; agents own execution.** The orchestrator reads the spec, decides architecture, rules on ambiguities, verifies results. Agents implement a spec it has already committed to.

**2. Name the model the role's file gives**; the model you name overrides the file. With no role file, match the tier to the task (haiku / sonnet / opus are Claude's cheap-fast, mid and frontier; map to your stack's).

| Task | Tier | Why |
|---|---|---|
| Broad code exploration | haiku | Reading is cheap; depth wasted |
| Reviewers | sonnet | Pattern recognition + tenacity, not novel reasoning |
| Build agents (implementing to spec) | sonnet | Spec removes ambiguity; execution is mechanical |
| Design agents (algorithm/seam design) | opus | Design errors are the expensive ones |
| Build agents on load-bearing architecture | opus | One wrong seam ripples through the rest of the work |
| Fix agents (applying confirmed findings) | sonnet OR opus | Sonnet for scoped fixes; opus if the fix touches algorithm |
| Docs / trivial reconciliation | haiku | Throughput matters; quality is deterministic |

**3. One agent builds each piece.** Start several builders only when the pieces are separate and each is worth a new agent reading its way in; sequence pieces that share files. Reviewers are counted separately. **A UI surface is never split across lanes, even with disjoint files: one `designer` lane on opus owns it whole, or the seams show.**

Ownership stops overwrites, not mis-measurement: any agent in a shared checkout, read-only reviewers included, sees other lanes' half-finished work, so a whole-suite green there is not evidence, a red not attributable until you check you touched the file. Targeted tests on own files may run there; **a whole-suite claim comes from a disposable worktree at the landing branch's tip with only its diff**, and every number names its tree.

**4. Assign the tree in the brief, not just the files** — an agent not told assumes the main one.

**5. Subagents never commit**, except in a throwaway copy inside the session's scratch folder. No brief or project file changes that. You commit, with an explicit pathspec.

## Prompt structure

Blocks in this order: **guard rails** first; **repo context**; **rulings** numbered and terse, with a rationale where a reader might argue; **spec** with line ranges; **sub-steps** each ending in a scoped, checkable verification, never "make it work"; **constraints** repeated; **report format** exact, because a shapeless report can't be checked.

```
You are the <role> agent for <slice>. Do NOT commit. Do NOT create .md files.
Local branch only. Touch ONLY the files named below.

REPO: <cwd> · branch <name> · HEAD <sha> · <N> tests green.
WORK IN: <main checkout | worktree path>. Other lanes there: <lane → files>; their
files and reds are not yours. Whole-suite claims: worktree at <sha>, only your diff.

NON-NEGOTIABLE RULINGS (implement, don't relitigate; escalate in your report to override):
1. <ruling + one-line rationale>

SPEC: <files/sections that are source of truth, with line ranges>.

TASK:
1. <sub-step> — verify with: <specific test filter / grep / check>

CONSTRAINTS (repeated): no commits · no test-weakening · no new .md files ·
match existing style · preserve the green count · never `git stash` / `reset --hard` /
`checkout -- .` / `restore` / `clean` (they eat other lanes' work) · never
`git add -A` · if blocked, do the independent sub-steps and report the block.

REPORT (<500 words): punch list per sub-step · final <check> output tail ·
verification evidence (numeric before/after) · contradictions found · files touched.
```

## Roles are files, not prose

A dispatch names a **role** on disk at `.claude/agents/<name>.md`, carrying its instructions, `tools`, `model` and `effort`; discovery is reading that directory. A brief says which role and what this job is, not what the role is for — framing pasted into every dispatch belongs in the role file.

**`model` and `effort` are separate knobs.** In the role's file, raise `effort` where being wrong is expensive *and hard to notice* (an audit, a safety claim); not for mechanical work. **Silent failure:** a role that omits `model` inherits the dispatching session's, with nothing to report it — pin `model` where the tier matters.

## Rules the orchestrator holds

**Trust but verify — always.** Every "done" gets an independent check: run the suite yourself, grep the output for the specific claims, spot-check a load-bearing case. Agents summarize what they intended; the diff is what happened.

**Review each finished piece once, before it lands.** Commit it on its own branch; an agent that did not build it reviews that commit. One reviewer normally. Two for money, sign-in, permissions, saved data, client files, a package release, making private material public, or a change to the checks themselves: one looks for bugs, the other only at that risk. A change to looks or spacing gets one light review.

**Refute-first reviewers** try to break it and report anything that could break, with file and line and how sure they are; no style. An empty report is allowed. Open the file before you believe a finding.

**Design agent → orchestrator rules → build agent.** Never design + build in one agent (UI surfaces are the exception, above): the design agent flags decisions, the orchestrator rules, the build agent implements what was ruled.

**Budget context, not just time.** When an agent stalls, verify its partial work and dispatch a tighter continuation.

**One fix agent for the batch, one look, then stop.** Pick the fix shape for each finding yourself, then hand ONE brief covering everything. A reviewer looks once at only what the fix changed. If something that loses data, exposes something private, or breaks the product is still open, the piece does not land: tell the owner. File the rest.

**Land the exact commit that passed the full check**, on the landing branch: `dev` unless the project's own file names another, `main` only when there is none.

**Never delegate the "should we?" question.** A brief saying "decide whether to do X" is a smell — the orchestrator should have decided. Agents default to the safe/wrong answer.

## Failure modes

- Agent goes off-brief when a subtask blocks → the brief says "continue with the independent sub-steps; report the block."
- Cross-repo cwd trips permission classifiers → never dispatch cross-repo from a session bound to another cwd; start a fresh session there.

## Verification

1. Every "done" verified by a direct diff / test / grep — never by re-asking the agent.
2. Every finding acted on was opened in the file first; the review and the look at the fix each ran once.
3. The landed commit is the orchestrator's, reviewed and fully checked, not blind-passed from a report.

## Cross-references

- **REQUIRED COMPANION for UI work:** [orchestrating-elite-agent-qa](../orchestrating-elite-agent-qa/SKILL.md) — *which gates a slice must clear* (the review, the browser-driving design-critic gate, fresh-case QA), where this skill covers *how to brief and verify*. Hold only this one elsewhere.
- Authoring the skills your agents load: [skillforge](../skillforge/SKILL.md). Their trigger surface: [skill-frontmatter-quality](../skill-frontmatter-quality/SKILL.md).

## Sources

- Practitioner-derived from multi-agent slices run at the CTO layer, including the thrill-skills skill-unification build (PR #136). The review rule is a house ruling.
