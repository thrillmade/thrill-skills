---
version: "2.1.4"
digest: "c4072616f84f"  # is your copy current? github.com/thrillmade/thrill-skills/blob/main/docs/skill-versions.json
origin: "https://github.com/thrillmade/thrill-skills"
name: orchestrating-elite-agent-qa
description: Use when subagents build something people will look at or use by hand — a page, a screen, an interactive editor — and you must decide which checks it clears before it lands. Covers one independent review of the commit, a browser-driven design check, QA on a fresh case, one fix pass, then landing. Also use when the owner asks for an audit of a whole codebase. Cite when a panel of reviewers or a second full review is planned for one slice, or when a pass came from a headless engine, a responsive emulator or a narrowed desktop window rather than the shipping engine and device, or from a check never shown able to fail.
---

# Orchestrating Elite Agent QA

## When to use

- Shipping UI, interactive editors, or any surface where one build pass plus a polite review lets bugs through.
- Gating a landing on more than a build agent's "done".
- A slice needs a browser-driven visual gate, not just a code read.

## When NOT to use

- Single-agent, low-stakes changes — overhead isn't worth it; [orchestrating-agent-delegation](../orchestrating-agent-delegation/SKILL.md) alone covers the brief and tiering.
- Pure backend/logic changes with no rendered surface — the design-critic gate has nothing to check; its review rule covers them. An audit the owner asked for is the exception (below).
- A change to looks or spacing only — one light review, then the owner looks.
- You are the executing agent, not the orchestrator running the pipeline.

## Overview

One build pass plus one agreeable review ships bugs. Quality comes from three independent checks on every slice:

1. **An independent review** — an agent that did not build it tries to break the commit.
2. **An independent visual gate** — an agent that *drives the browser* (not just reads code).
3. **Realistic QA** — a *fresh, simple* case exercised with *real-mouse-like* events, not the dense seed clicked by exact handle.

Run all three; each catches what the others miss, and repeating one replaces none.

## The Per-Slice Pipeline (run in order)

1. **Scope ONE slice → branch** off the project's landing branch: `dev`, unless the project's own file names another; off `main` when there is no such branch. Small, able to land on its own.
2. **Design first (complex slices)** — a planning agent reads the *real code* and designs the logic + exact file/function seams before any build. Skip for trivial slices.
3. **Build** — one agent implements on the branch. It must NOT commit. **For UI that one agent is a single `designer` lane on opus owning the whole surface (every state, every mode step 6 names); never split a surface across builders — the seams show.** The reviewer and the critic stay separate: they check, not shape.
4. **Commit** — the orchestrator does, on the slice's branch, with an explicit pathspec. Steps 5–7 check that commit, named by its id.
5. **Review, once** — one agent that did not build it. Two for money, sign-in, saved data, and the other risks [orchestrating-agent-delegation](../orchestrating-agent-delegation/SKILL.md) lists: the second hunts only that risk. Prompt it to **try to break it** and report anything that could break, with a quoted line or a reproduction and how sure it is, and no style. Give it the known issues, so it reports new ones. An empty report is allowed. Before you believe a finding, open the file, or rerun the reproduction yourself in a throwaway copy, as [evidence-based-review](../evidence-based-review/SKILL.md) allows.
6. **Design-critic visual gate** — a dedicated agent drives the browser (cache-bust the JS, screenshot each of the bar's modes: light, dark, increased contrast, forced colors; open menus/states) and challenges the render against the elite bar.
7. **QA on a FRESH + REALISTIC setup** — verify on a *fresh simple* case (2–3 named items), not only the complex seed, with realistic pointer sequences (pointer-capture, `pointermove` with `buttons:1`, dispatch at the *location*, not the exact `data-*` handle).
8. **Fix in one pass, look once, stop** — one agent fixes what steps 5–7 found, and you commit it. A reviewer looks once at only what the fix changed, in the browser when the fix is visual. If something that loses data, exposes something private, or breaks the product is still open, the slice does not land: tell the owner. File the rest.
9. **Full check, then land** — run it on the exact commit that will land, then land that commit on the landing branch. With no such branch, compare with `main`, then stop and hand it to the owner: only the owner merges to `main`. Update the SPEC/docs and plan **in the same pass**.
10. **Show the owner** — a preview and a short list of what to look at; looks are theirs to judge. **Interaction slices need their real-mouse pass before release** — synthetic events can't exercise pointer-capture, hover, or thin hit-targets.

## Orchestration Discipline

- **Slices built at the same time each get their own worktree:** each has its own branch, and one checkout has one branch. Which slices can run together, and which test numbers count, are in [orchestrating-agent-delegation](../orchestrating-agent-delegation/SKILL.md), principles 4 and 5.
- **"Completed" ≠ done.** A workflow can stop cleanly with the build finished but the *review unrun*. Verify the artifact (gate-check + a functional probe) before trusting any "done."
- **When a workflow dies part-way, don't just retry.** Confirm its agents have stopped and see what survived ([orchestrating-agent-delegation](../orchestrating-agent-delegation/SKILL.md)), then resume, use direct agents, or finish inline. A review that died reruns.
- **Cache is the silent liar.** Cache-bust the JS (fetch-reload + page reload) and confirm the new symbol loaded before believing a browser-QA result.
- **Verify on the engine and device that ship.** A headless engine, a responsive emulator or a narrowed desktop window is evidence about modules, not the product: it lacks the real compositor, browser chrome, scroll process and input. Every QA result names its engine and device; a phone surface needs a simulator or a device ([ios-safari-surfaces](../ios-safari-surfaces/SKILL.md)).
- **Prove every check can fail.** Before believing a check, run a control both ways: a known-bad case must go red, a known-good case green ([guarding-a-regression](../guarding-a-regression/SKILL.md), [proving-an-absence](../proving-an-absence/SKILL.md)).

## Auditing a whole codebase

Outside the pipeline, only when the owner asks. They say how many agents; with no number, one agent takes the areas in turn. For docs: [documentation-audit](../documentation-audit/SKILL.md).

- **Cover 7 areas:** core correctness; what the spec or contract promises; security and untrusted input; the same output for the same input; error handling; tests that can't fail or that lock in a bug; concurrency and the command line. Findings meet step 5's bar; the report names any area not covered.
- **Hand over the known issues and accepted trade-offs first,** so the report holds only what is new, or worse than listed.

## Common Mistakes

| Mistake | Reality |
|---|---|
| Synthetic exact-handle QA (grab the `data-*` el) | Masks real-mouse bugs (thin targets, missing pointer capture). Use location-based events + a human pass. |
| Skip the design-critic "it's just logic" | UI slices have visual bugs (clipping, off-center, contrast) invisible to code review. |

## Verification

1. The review, the design-critic pass, and fresh-case QA are each independently confirmed to have run on the slice's commit — never inferred from a "completed" status alone.
2. The design-critic's screenshots come from cache-busted JS, in every mode step 6 names.
3. QA ran against a fresh, simple case with realistic pointer events — not only the dense seed clicked by exact handle.
4. The fix got one look, the full check ran on the commit that landed, and no serious problem is open.
5. For interaction slices, a human gave real-mouse confirmation before release.
6. Every gating check has a recorded control run (known-bad red, known-good green), and every QA result names the engine and device it ran on.

## Cross-references

- **For two claims a review often accepts unchecked:** [guarding-a-regression](../guarding-a-regression/SKILL.md) — a fix's regression test is evidence only once watched going red; and [proving-an-absence](../proving-an-absence/SKILL.md) — "no test covers this", "I could not reproduce it" and any bare count are absence claims, and an uncontrolled probe is how a false one survives review.
- **For a run that outlives one sitting:** [session-heartbeat](../session-heartbeat/SKILL.md) — pacing, checkpoints, and rerunning a dead gate.

## Sources

Rule by rule, with where each came from: [references/sources.md](references/sources.md).
