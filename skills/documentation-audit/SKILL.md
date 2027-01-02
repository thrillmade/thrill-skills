---
version: "1.0.0"
digest: "aed568571d3c"  # is your copy current? github.com/thrillmade/thrill-skills/blob/main/docs/skill-versions.json
origin: "https://github.com/thrillmade/thrill-skills"
name: documentation-audit
description: Use when someone asks whether a whole document still matches the code, as in "are these docs still true", "check the roadmap against the code", or "clean up the plan", and before a bulk rewrite, prune, or archive of a roadmap, plan, backlog, spec, README, docs folder, or set of long-lived comments that may have drifted. Also use when several items listed as open turn out to be built already, or when a document states names, numbers, paths, or behavior nobody has checked in a while. Not for editing the wording of 1 document, not for checking the 1 item you are about to build (check that one against the code yourself), not for replacing 1 old value after a decision changes (retiring-a-superseded-decision), and not for a new feature that shipped with no docs (technical-writing).
kind: writing
---

# Documentation audit

Check every claim in a document against the code cheaply. Check again only the verdicts that would
change the document. Then rewrite only what was confirmed, and give the owner 1 list of questions
instead of guesses.

The second check goes where a mistake is expensive. A claim wrongly left alone leaves the document no
worse than it was. A claim wrongly called built deletes work nobody has done, and nothing reports it.

## When to use

- A roadmap, spec, set of docs, or block of long-lived comments may have drifted from the code.
- Someone wants a plan cleaned up, or a document pruned or rewritten in bulk.

## When NOT to use

- 1 item you are about to build: check that one against the code yourself.
- Wording, tone, or layout, with no doubt about the facts.
- 1 decision changed: [retiring-a-superseded-decision](../retiring-a-superseded-decision/SKILL.md).
- A new feature has no docs: [technical-writing](../technical-writing/SKILL.md).

## Before you start

- **Name the commit.** Audit a clean checkout of the landing branch at 1 commit, and put its id on every
  verdict. Work that is uncommitted or on another branch isn't built yet.
- **Name what is settled, and leave it out:** refusals, changelogs, decision logs, dated history.
- **Was a rewrite asked for?** "Are these docs still true?" is a question. Do phases 1 to 3, answer
  with the list, and rewrite only when asked.

| Document | 1 claim is | When the code differs |
|---|---|---|
| Roadmap or plan | 1 item, with all its conditions | Built: take it out. Part built: keep the rest as the item |
| Spec | 1 rule | Not built yet: leave it. Built differently: ask |
| Docs or comments | 1 checkable statement. A TODO is a plan item | What the code is meant to do: ask. A plain description: correct it, or remove it if the thing is gone. Not built yet: say so |
| Instruction file, such as `AGENTS.md` | 1 rule, command, or path | The repository breaks a rule: ask. A command or path moved: correct it |

**The code can be the bug.** A comment says "retries 3 times" and the code never retries: correcting the
comment hides the bug. So outside a plan, a statement of what the code is meant to do is a question
when the code does something else, unless a recorded decision changed it. Correct in place only a plain
description that moved: a name, a path, or a number that just counts what is there. An audit never
changes the code.

## The 4 phases

**1. Index (haiku).** List every claim with its heading and lines, and judge nothing. A claim missing
from the list is never checked, so make a gap show.

- **In a plan,** each item heading is 1 claim. The list, plus the settled items you left out, matches a
  separate count, such as `grep -c '^### ' ROADMAP.md`.
- **In prose,** 1 section holds many. Name every section (for comments, every file) with its lines and its
  number of claims. One with none says "none", and a settled one says "settled".

**2. Check (haiku).** Work in batches of about 10 claims. Judge each claim against the code, never
against its own text: a ticked box is another claim. If the claim gives a command, run it only if it
changes nothing. A commit message isn't evidence; the code at the named commit is.

| Verdict | It means | It needs |
|---|---|---|
| DONE | Plans only: every condition is met | A file and line, or a command and its output, for each condition |
| STALE | Part is built, a plain description moved, or a recorded decision changed it | The evidence, and new wording that claims no more than it shows |
| VALID | Still true, or still to do, as written | What was checked |
| QUESTION | Only the owner can settle it: a ruling is missing or contradicted, or the code may be the bug | 1 sentence they can answer in 1 sentence, with your pick |
| UNCHECKED | Nobody could check it: an outside source, or a test too heavy to run | What stopped the check |

- **When torn, take the verdict that changes less:** STALE over DONE, and VALID, QUESTION, or
  UNCHECKED over STALE. VALID needs a check that ran.
- **Look for a recorded ruling before you ask,** and don't ask what the code can answer.
- **"Not built" is a claim too.** Test the search first:
  [proving-an-absence](../proving-an-absence/SKILL.md).

**3. Confirm (sonnet).** Only DONE and STALE get this. An agent that didn't give the verdict reruns the
searches that decided it and tries to prove it wrong. It can only narrow the new wording, or move
the verdict toward less change. If it thinks more should go, it says so in the report.

**4. Rewrite (sonnet).** 1 agent applies the confirmed list to each document, in place.

- **Built comes out of a plan.** Git keeps it. First move out anything in the item that still holds: a
  refusal, a limit, or a reason.
- **A refusal stays, with its reason.** Without it, the idea comes back as new.
- **VALID, UNCHECKED, and open QUESTION claims don't change by a character.**
- **Never edit a generated part by hand.** Change what makes it, or say so in the report. Rebuild any
  page made from the document.
- **A document with nothing left true** goes to the owner as a question: remove it, or mark it as no
  longer kept.
- **Run the document's own checks,** such as its link check. If it has none, say so in the report.

### Example

> **Orders export.** A button on the orders list, and a nightly email of the same file.

The button is at `src/orders/toolbar.tsx:41`. Searching the scheduled jobs for "export" finds nothing,
and the same search for "report" finds the weekly report job. Verdict: STALE. New wording:

> **Nightly orders email.** Send the file the export button makes (`src/orders/toolbar.tsx`) every night.

## How many agents

**1 at a time, unless the owner gives a number.** 1 agent takes the batches in turn, a different one
confirms, then 1 rewrites. If you can't start a second agent, show the owner every DONE and STALE
with its evidence before you change anything.

More agents only make it faster. They split the batches in phases 2 and 3; each claim still gets 1 check,
and each DONE or STALE 1 more. Nobody votes. Give the owner the estimate before a
group starts.

[orchestrating-agent-delegation](../orchestrating-agent-delegation/SKILL.md) owns the models, the
estimate, and the review of the finished rewrite, which Confirm doesn't replace.

## Silent failures

| What happens | What to do |
|---|---|
| The code moved during the audit | List the files changed since the named commit. Check again any claim that rests on one |
| The document moved, so line numbers point at other claims | Find each claim by its heading or text |
| Something linked to a deleted item | Search the repo for its title and id before deleting |
| The run died part-way | Save each batch's verdicts outside the repo as it ends. Start only what is missing |

## The report

1. The commit, how many claims were indexed, and how many got each verdict. VALID means "no drift found",
   not "correct": nobody checked it twice.
2. How many DONE and STALE verdicts Confirm overturned.
3. What came out and what changed, with the evidence.
4. Each UNCHECKED claim, with what stopped the check.
5. 1 list of questions. Write each answer into the document in the pass it arrives.

## Verification

1. The verdicts add up to the indexed claims, and no section is missing from the index.
2. Every changed line in the diff belongs to a confirmed DONE or STALE, or to an answered question.
3. Every item taken out has evidence for each of its conditions, checked by 2 agents or by the owner.
4. No refusal or reason was lost.

## Cross-references

- [orchestrating-elite-agent-qa](../orchestrating-elite-agent-qa/SKILL.md): an audit of the code itself.

## Sources

Rule by rule: [references/sources.md](references/sources.md).
