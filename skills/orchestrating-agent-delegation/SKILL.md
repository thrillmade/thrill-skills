---
version: "2.1.0"
digest: "d700c3253242"  # is your copy current? github.com/thrillmade/thrill-skills/blob/main/docs/skill-versions.json
origin: "https://github.com/thrillmade/thrill-skills"
name: orchestrating-agent-delegation
description: |
  Use when about to dispatch a subagent (or multiple) to execute work, when splitting a large job into pieces or planning parallel work across agents, when estimating what a group of agents will cost or picking up after one ran out part-way, when writing a prompt or brief for another agent that will do the coding, when choosing which model an agent runs on (the role file's, else haiku, sonnet or opus), when deciding how many agents review a finished piece, or when a subagent reports "done" and you're about to trust its summary instead of the diff. Cite when a prompt says "decide whether to do X" (the orchestrator should have decided already), when a reviewer is prompted to grade rather than break the work, when a panel or a second full review is planned for one piece, when a single agent is asked to both design and build a non-trivial slice, or when a fix agent is dispatched per-finding instead of batched.
---

# Orchestrating agent delegation

## When to use

- Dispatching subagents, or writing the brief.
- Splitting a large job, planning parallel work, or estimating a group's cost.
- Deciding how a finished piece gets reviewed.

## When NOT to use

- A typo or a one-line rename: do it yourself.
- You are the executing agent; this is the layer above.

## Core principles

**1. The orchestrator owns synthesis; agents own execution.** You read the spec, decide architecture, rule on ambiguities, and verify; agents implement.

**2. Name the model on every dispatch, each step of a workflow script included.** Use the one the role's file gives; the model you name overrides the file. With neither, the agent runs on your session's model and nothing reports it. With no role file, match the tier (map to your stack's):

| Tier | Tasks | Why |
|---|---|---|
| haiku | Exploring code; docs; trivial reconciliation | Depth is wasted |
| sonnet | Building to a spec; reviewing; scoped fixes | A spec removes ambiguity; reviewing takes tenacity |
| opus | Designing algorithms and seams; building load-bearing architecture; fixing an algorithm | A wrong seam ripples through the rest |

**3. Cut the job until each piece holds one concern.** An agent given several loses track of some. Each rule or calculation is a piece with its own tests; a last piece joins them. A type and its first use stay together, and no piece breaks the build. Test: name each piece's one job, and a check that passes before the later pieces exist.

**4. One agent builds each piece.** Start several builders only when the pieces are separate and each is worth a new agent reading its way in; otherwise one builder takes them in turn. List the files each piece will change, tests and generated files included, and the pieces it needs first. **Two run side by side only when no file is on both lists and neither needs the other.** Land them one at a time, each checked on top of the last. Reviewers are counted separately. **A UI surface is never split, even with disjoint files: one `designer` lane on opus owns it whole, or the seams show.**

**5. Assign the tree in the brief, not just the files** — an agent not told assumes the main one. A branch is not a tree: agents in one checkout share its files. Builders with separate files can share one; a builder that must run the whole suite gets its own worktree. Make it yourself, at a commit that holds what the piece needs: a tool may start one from the default branch.

In a shared checkout every agent, a read-only reviewer too, sees other lanes' half-finished work: a whole-suite green there is not evidence, and a red is yours only if you touched the file. Test your own files there; **a whole-suite claim comes from a disposable worktree at the landing branch's tip with only its diff**, and every number names its tree.

**6. Subagents never commit**, except in a throwaway copy inside the session's scratch folder. No brief or project file changes that. You commit, with an explicit pathspec.

## Prompt structure

Blocks in this order. Each sub-step ends in a scoped check, never "make it work".

```
You are the <role> agent for <slice>. Touch ONLY the files named below.

REPO: <cwd> · branch <name> · BASE <sha>, which holds <pieces this needs> · <N> tests green.
WORK IN: <main checkout | worktree path>. Other lanes there: <lane → files>; their
files and reds are not yours. Whole-suite claims: worktree at <sha>, only your diff.
FIRST: `git merge-base --is-ancestor <sha> HEAD`. If it fails, stop and report.

NON-NEGOTIABLE RULINGS (implement, don't relitigate; escalate in your report to override):
1. <ruling + one-line rationale>

SPEC: <files/sections that are source of truth, with line ranges>.

TASK:
1. <sub-step> — verify with: <specific test filter / grep / check>

CONSTRAINTS: no commits · no pushes · no test-weakening · no new .md files ·
match existing style · preserve the green count · never `git stash` / `reset --hard` /
`checkout -- .` / `restore` / `clean` (they eat other lanes' work) · never
`git add -A` · if blocked, do the independent sub-steps and report the block.

REPORT (<500 words): punch list per sub-step · final <check> output tail ·
verification evidence (numeric before/after) · contradictions found · files touched.
```

## Roles are files, not prose

A dispatch names a **role** file, `.claude/agents/<name>.md`, which carries its instructions, `tools`, `model` and `effort`; the brief says only what this job is. Raise `effort` there where being wrong is expensive *and hard to notice* (an audit, a safety claim); not for mechanical work.

## Count the cost before you start a group

- **Estimate first:** how many agents, on which model, for how long, against what is left of the usage limit. Running out stops every agent, not only the expensive ones. To get a figure, run one piece and multiply.
- **When it's tight, use fewer agents before cheaper ones.** Then move the simple stages down a model first.
- **After a run dies, see what survived before you start again,** and start only what is missing. If the tool can resume the run, keep finished calls exactly as they were: prompt, model, and options. A changed call runs and costs again, and so can every call after it. [session-heartbeat](../session-heartbeat/SKILL.md) owns pacing and the resume.

## Rules the orchestrator holds

**Trust but verify.** Agents summarize what they intended; the diff is what happened. For every "done", run the suite yourself, grep for its claims, and spot-check a load-bearing case.

**Review each finished piece once, before it lands.** Commit it on its own branch; an agent that did not build it reviews that commit. One reviewer normally. Two for money, sign-in, permissions, saved data, client files, a package release, making private material public, or a change to the checks themselves: one looks for bugs, the other only at that risk. A change to looks or spacing gets one light review. Docs get a quick check against the code; copy gets one check of its facts and wording.

**Which reviewer.** First, the review command your project or shared rules name; the `reviewer` role is second, or first where none is named.

**Refute-first reviewers** try to break it and report anything that could break, with a quoted line or a reproduction ([evidence-based-review](../evidence-based-review/SKILL.md)) and how sure they are; no style. An empty report is allowed. Open the file before you believe a finding.

**Design agent → orchestrator rules → build agent.** The design agent flags decisions, you rule, the build agent implements. Only a UI surface has one agent for both.

**One fix agent for the batch, one look, then stop.** Choose each fix's shape yourself and hand over ONE brief. A reviewer looks once at only what the fix changed. If something still loses data, exposes something private, or breaks the product, the piece does not land: tell the owner. File the rest.

**Land the exact commit that passed the full check**, on the landing branch: `dev` unless the project's own file names another. With no such branch, compare with `main`, review, run the full check, then hand it to the owner: only the owner merges to `main`.

**Never delegate "should we?"** Agents default to the safe/wrong answer.

## Failure modes

| What happens | What to do |
|---|---|
| The limit runs out part-way | See what survived; start only what is missing |
| An agent stalls | Check its partial work; dispatch a tighter brief |
| Cross-repo cwd trips permission classifiers | Start a session in that repo |

## Verification

1. Every "done" verified by a diff / test / grep, never by re-asking the agent.
2. Every finding acted on was opened first; the review and the look at the fix each ran once.
3. The landed commit is yours, reviewed and fully checked.
4. A group's estimate was written before it started, and nothing that finished ran twice.

## Cross-references

- **REQUIRED COMPANION for UI work:** [orchestrating-elite-agent-qa](../orchestrating-elite-agent-qa/SKILL.md) — the gates a slice must clear.

## Sources

Where each rule came from: [references/sources.md](references/sources.md).
