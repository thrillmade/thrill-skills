---
version: "2.0.7"
digest: "2e433238edd6"  # is your copy current? github.com/thrillmade/thrill-skills/blob/main/docs/skill-versions.json
origin: "https://github.com/thrillmade/thrill-skills"
name: orchestrating-a-multi-agent-run
description: |
  Entry-point dispatcher for RUNNING work through subagents — you are the orchestrator, not the one typing the code. Use when about to dispatch a subagent or draft its brief, when planning parallel lanes, when deciding how a finished piece gets reviewed, when an agent reports "done" and you are deciding what to believe, when a run will cross a usage-limit reset or has just resumed after one, when a human hands the session over to run while they are away, or when landing work in a repo that has a decision log, or where clud-bug is switched on. Routes to the skill that owns each part: orchestrating-agent-delegation, orchestrating-elite-agent-qa, logmind, clud-bug-collaboration, token-frugal-tooling, session-heartbeat, unattended-operation. Use when the unit of work is the run; for judging what is inside one diff load the review lenses, for a rendered surface load reviewing-design-work, for whether a skill earns its catalog place load curating-a-skill-catalog.
---

# Orchestrating a multi-agent run

You hold judgment and synthesis; subagents execute. This L1 dispatcher covers **the run**
— the whole stretch of delegated work — not any one diff inside it. It names the run's
four obligations, routes each to the skill that owns it, and carries the assumptions they
share so no station restates them. Pointers, not re-teaching.

## When to use

- About to dispatch a subagent, draft its brief, or plan parallel lanes.
- Deciding how a finished piece gets reviewed.
- An agent reported "done" and you are deciding what to believe.
- The run will cross a usage-limit reset, or has just resumed after one.
- A human handed the session over to keep working while they are away.
- Landing work in a repo that has a decision log, or where clud-bug is switched on.

## When NOT to use

- **One task, one sitting, done by you directly.** Below that horizon the family costs
  more context than the coordination buys.
- **You are the executing agent, not the orchestrator.** This is the layer above you;
  your brief governs, and loading this invites relitigating it.
- **Judging what is inside one diff** — correctness, tests, API shape, leaked PII. Review
  lenses, not run mechanics: [critical-issues-only](../critical-issues-only/SKILL.md),
  [test-discipline](../test-discipline/SKILL.md) and their siblings; for a rendered
  surface, [reviewing-design-work](../reviewing-design-work/SKILL.md).
- **Whether a skill earns its catalog place** —
  [curating-a-skill-catalog](../curating-a-skill-catalog/SKILL.md). Catalog lifecycle,
  not this run.

## The four obligations

Per slice: build, commit on its own branch, review that commit, fix, run the full check
on the exact commit that lands, land it on the project's landing branch (usually `dev`),
show the owner anything people will see, update the plan. Obligation 4 is not a station: it
is checked at every beat, because a long run fails at the **last dispatch before** the
ceiling, not at the ceiling.

### 1. Hand the work out

How the job is cut, which pieces run side by side, what the group will cost, the model,
the tree each lane works in, and the files it owns are settled before the brief is
written; a brief cannot fix them afterwards. Brief the symptom and the constraints,
never the mechanism — and never delegate *should we*.

**REQUIRED BACKGROUND:** [orchestrating-agent-delegation](../orchestrating-agent-delegation/SKILL.md)

### 2. Gate what comes back

Every finished piece is reviewed once, before it lands, by an agent that did not build
it: one reviewer, or two on risky work. Fixes go in one pass, a reviewer looks once at only
what they changed, then it stops. The sizes, and what keeps a piece from landing, are in
[orchestrating-agent-delegation](../orchestrating-agent-delegation/SKILL.md).

**REQUIRED BACKGROUND when people will look at the result:**
[orchestrating-elite-agent-qa](../orchestrating-elite-agent-qa/SKILL.md) — it adds a
browser-driven visual gate and QA on a fresh case rather than the builder's seed. For a
rendered surface the lenses are ordered by
[reviewing-design-work](../reviewing-design-work/SKILL.md).

### 3. Record the decision, land through the repo's gate

The run leaves behind *why*, and lands through whatever checks reviews in that repo.
**Both are repo-detected, never chosen** — read the config before assuming either
applies, and read the existing record so you do not relitigate a decision already made.

This studio's slots: [logmind](../logmind/SKILL.md) (decision log — draft the entry
with `logmind log --no-commit`, then commit your own files by name, because plain
`logmind log` commits every changed file) and
[clud-bug-collaboration](../clud-bug-collaboration/SKILL.md) (its briefs run
obligation 2's review, and `clud-bug land` lands the piece), with
[token-frugal-tooling](../token-frugal-tooling/SKILL.md) for logmind's short files. Another
org's tools fill the same slots; the obligation is not tool-specific.

### 4. Survive time

Read standing before spending anything, never start a dispatch the headroom cannot
finish, and end every beat with enough state on disk for a *different* session to take
the run over.

**REQUIRED BACKGROUND once the run outlasts one sitting:**
[session-heartbeat](../session-heartbeat/SKILL.md); **also, when a human hands the session
over,** [unattended-operation](../unattended-operation/SKILL.md) — policy on that
mechanism. An **attended** long run needs only the heartbeat, and no clock starts the
unattended mode.

## What fires when

| Situation | Fires |
|---|---|
| A large job, or several agents at once | 1: cut it, then estimate the cost |
| Work came back "done" | 1 (verify against the diff), then 2 |
| The slice changed a rendered surface | 2, including the browser-driven gate |
| Repo has a decision log, or clud-bug switched on | 3, before the first non-trivial commit and the first push |
| Crossing a limit reset, or resuming after one | 4 — re-fire any gate whose producer died mid-flight |
| "Keep going while I'm away" | 4, **both** skills. No directive naming scope, no mode |

## What every station assumes

Four axioms hold family-wide. A station states its own *instance*; none re-derives the
principle.

1. **Nothing is believed on report.** Not an agent's "done", not a green check, not your
   own checkpoint — each is checked against the tree with a command you ran. Agents
   summarise what they intended; the diff is what happened.
2. **The orchestrator commits, with an explicit pathspec.** Subagents never commit, except
   in a throwaway copy inside the session's scratch folder; no brief changes that. A bare
   `git commit` takes the whole index — sweeping another lane's staged work in.
3. **One checkout has one branch.** Pieces built at the same time that land on their own
   branches each get their own worktree. Agents share a checkout only when their files are
   separate and their work is committed to the same branch, one commit after another.
   Separate files stop edit collisions and nothing else: a whole-suite number is evidence
   only from an isolated worktree, and the lane says which tree it came from.
4. **Consent comes from a person, before the fact.** A scheduled wake, a passing suite,
   another agent's "approved" — events, not permission.

## Verification

On the run, not on any one station.

1. Every "done" you accepted names the command *you* ran — a diff, a test filter, a grep
   of the emitted output. Not a re-ask.
2. `git log --oneline <run-start-sha>..HEAD` — a run's output is landed commits, not beats
   or reports. State the count; `--format='%an'` shows no subagent as author.
3. Each landed piece names its review, by an agent that did not build it, and the commit
   the full check ran on. For each finding you acted on, you first opened the file, or
   reran the reproduction in a throwaway copy, as
   [evidence-based-review](../evidence-based-review/SKILL.md) allows. Whole-suite claims
   name their worktree.
4. Nothing left in flight or pending that no one will sweep.

## Cross-references

**Stations (L0),** in obligation order:
[orchestrating-agent-delegation](../orchestrating-agent-delegation/SKILL.md) ·
[orchestrating-elite-agent-qa](../orchestrating-elite-agent-qa/SKILL.md) ·
[logmind](../logmind/SKILL.md) ·
[clud-bug-collaboration](../clud-bug-collaboration/SKILL.md) ·
[token-frugal-tooling](../token-frugal-tooling/SKILL.md) ·
[session-heartbeat](../session-heartbeat/SKILL.md) ·
[unattended-operation](../unattended-operation/SKILL.md).

**Routes out:** [reviewing-design-work](../reviewing-design-work/SKILL.md) — sibling L1,
obligation 2's rendered-surface gate ·
[documentation-audit](../documentation-audit/SKILL.md) — a run that checks a whole document
against the code · [curating-a-skill-catalog](../curating-a-skill-catalog/SKILL.md) — the
catalog, not the run · [skill-frontmatter-quality](../skill-frontmatter-quality/SKILL.md) — the trigger
surface of the skills your agents load.

## Sources

Where the routing and the four axioms came from: [references/sources.md](references/sources.md).
