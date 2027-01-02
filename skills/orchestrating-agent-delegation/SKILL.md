---
version: "2.1.3"
digest: "150e70a6580b"  # is your copy current? github.com/thrillmade/thrill-skills/blob/main/docs/skill-versions.json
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
- You are the executing agent.

## Core principles

**1. The orchestrator owns synthesis; agents own execution.** You read the spec, decide architecture, rule on ambiguities, and verify; agents implement.

**2. Name the model on every dispatch, each step of a workflow script included.** Use the one the role's file gives; the model you name overrides the file. With neither, the agent runs on your session's model and nothing reports it. With no role file, match the tier (map to your stack's):

| Tier | Tasks |
|---|---|
| haiku | Exploring code; docs; trivial reconciliation |
| sonnet | Building to a spec; reviewing; scoped fixes |
| opus | Designing algorithms and seams; building load-bearing architecture; fixing an algorithm |

**3. Cut the job until each piece holds one concern.** Each rule or calculation is a piece with its own tests; a last piece joins them. A type and its first use stay together, and no piece breaks the build. Test: name each piece's one job, and a check that passes before the later pieces exist.

**4. One agent builds each piece.** Start several builders only when the pieces are separate and each is worth a new agent reading its way in; otherwise one builder takes them in turn. List the files each piece will change, tests and generated files included, and the pieces it needs first. **Two run side by side only when no file is on both lists and neither needs the other.** Land them one at a time, each checked on top of the last. Reviewers are counted separately. **A UI surface is never split, even with disjoint files: one `designer` lane on opus owns it whole.**

**5. Assign the tree in the brief, not just the files.** One checkout has one branch. **Pieces built at the same time that land on their own branches each get their own worktree.** Agents share a checkout only when their files are separate and their work is committed to the same branch, one commit after another. Make each worktree yourself, at a commit that holds what the piece needs: a tool may start it from the default branch.

In a shared checkout every agent, a read-only reviewer too, sees other lanes' half-finished work: a whole-suite green there is not evidence, and a red is yours only if you touched the file. Test your own files there; **a whole-suite claim comes from a disposable worktree at the landing branch's tip with only its diff**, and every number names its tree.

**6. Subagents never commit**, except in a throwaway copy inside the session's scratch folder. No brief or project file changes that. You commit, with an explicit pathspec.

## Prompt structure

Blocks in this order. Each sub-step ends in a scoped check, never "make it work"; the report format is exact.

```
You are the <role> agent for <slice>. Touch ONLY the files named below.

REPO: <name> · branch <name> · BASE <sha>, which holds <pieces this needs> · <N> tests green.
WORK IN: <full path of the checkout>. Other lanes there: <lane → files>; their
files and reds are not yours. Whole-suite claims: worktree at <sha>, only your diff.
FIRST, in the folder you will edit, check all 3; if any fails, stop and report:
`git rev-parse --show-toplevel` prints the WORK IN path · `git branch --show-current`
prints the branch · `git merge-base --is-ancestor <sha> HEAD` exits 0.

NON-NEGOTIABLE RULINGS (implement, don't relitigate; escalate in your report to override):
1. <ruling + one-line rationale>

SPEC: <files/sections that are source of truth, with line ranges>.

TASK:
1. <sub-step> — verify with: <specific test filter / grep / check>

CONSTRAINTS: no commits · no pushes · no test-weakening · no new .md files ·
match existing style · preserve the green count · never `git stash` / `reset --hard` /
`checkout -- .` / `restore` / `clean` · never `git add -A` · if blocked, do the
independent sub-steps and report the block.

REPORT (<500 words): punch list per sub-step · final <check> output tail ·
verification evidence (numeric before/after) · contradictions found · files touched.
```

## Roles are files, not prose

A dispatch names a **role** file, `.claude/agents/<name>.md`, which carries its instructions, `tools`, `model` and `effort`; the brief says only what this job is. Raise `effort` there where being wrong is expensive *and hard to notice* (an audit, a safety claim); not for mechanical work.

## Count the cost before you start a group

- **Estimate first:** how many agents, on which model, for how long, against what is left of the usage limit. Running out stops every agent. To get a figure, run one piece and multiply.
- **When it's tight, use fewer agents before cheaper ones.** Then move the simple stages down a model first.
- **After a run dies, confirm its agents have stopped, then see what survived,** and start only what is missing. If the tool can resume the run, keep finished calls exactly as they were: prompt, model, and options. A changed call runs and costs again, and so can every call after it. [session-heartbeat](../session-heartbeat/SKILL.md) owns pacing and the resume.

## Rules the orchestrator holds

**Trust but verify.** For every "done", run the suite yourself, grep for its claims, and spot-check a load-bearing case.

**Review each finished piece once, before it lands.** Commit it on its own branch; an agent that did not build it reviews that commit. One reviewer normally. Two for money, sign-in, permissions, saved data, client files, a package release, making private material public, or a change to the checks themselves: one looks for bugs, the other only at that risk. A change to looks or spacing gets one light review. Docs get a quick check against the code; copy gets one check of its facts and wording.

**Which reviewer.** First, the review command your project or shared rules name; the `reviewer` role is second, or first where none is named.

**Refute-first reviewers** try to break it and report anything that could break, with a quoted line or a reproduction ([evidence-based-review](../evidence-based-review/SKILL.md)) and how sure they are; no style. An empty report is allowed. Before you believe a finding, open the file, or rerun the reproduction yourself in a throwaway copy, as that skill allows.

**Design, then rule, then build.** The design agent flags decisions, you rule, the build agent implements what was ruled. Only a UI surface has one agent for both.

**One fix agent for the batch, one look, then stop.** Choose each fix's shape yourself and hand over ONE brief. A reviewer looks once at only what the fix changed. If something still loses data, exposes something private, or breaks the product, the piece does not land: tell the owner. File the rest.

**Land the exact commit that passed the full check**, on the landing branch: `dev` unless the project's own file names another. With no such branch, compare with `main`, review, run the full check, then stop and hand it to the owner: only the owner merges to `main`.

**Never delegate "should we?"**

## Failure modes

| What happens | What to do |
|---|---|
| The limit runs out part-way | Confirm its agents have stopped; see what survived; start only what is missing |
| An agent stalls | Confirm it has stopped; check its partial work; dispatch a tighter brief |
| Cross-repo cwd trips permission classifiers | Never dispatch across repos; start a session in that one |

## Verification

1. Every "done" has a diff, test, or grep behind it, never a re-ask.
2. Every finding acted on was opened in the file, or its reproduction rerun as evidence-based-review allows, first; the review and the look at the fix each ran once.
3. A group's estimate was written before it started, and nothing that finished ran twice.

## Cross-references

- **REQUIRED COMPANION for UI work:** [orchestrating-elite-agent-qa](../orchestrating-elite-agent-qa/SKILL.md).

## Sources

Rule by rule: [references/sources.md](references/sources.md).
