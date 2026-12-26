---
version: "1.0.0"
digest: "3dfcc151cb5e"  # is your copy current? github.com/thrillmade/thrill-skills/blob/main/docs/skill-versions.json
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
- Several items listed as open turned out to be built.

## When NOT to use

- 1 item you are about to build: check that one against the code yourself.
- Wording, tone, or layout, with no doubt about the facts.
- 1 decision changed: [retiring-a-superseded-decision](../retiring-a-superseded-decision/SKILL.md).
- A new feature has no docs: [technical-writing](../technical-writing/SKILL.md).

## Before you start

- **Name the commit.** Audit a clean checkout of the landing branch at 1 commit, and put its id on every
  verdict. Work that is uncommitted or on another branch isn't built yet.
- **Name what is settled, and leave it out:** refusals, changelogs, decision logs, dated history. They
  record what was true or decided then.
- **Was a rewrite asked for?** "Are these docs still true?" is a question. Do phases 1 to 3 and answer
  with the list. Rewrite when the owner asks for it.

| Document | 1 claim is | When the code differs |
|---|---|---|
| Roadmap or plan | 1 item, with all its conditions | Built: take it out. Part built: keep the rest as the item |
| Spec | 1 rule | Not built yet: leave it. Built differently: the code may be the bug, so rewrite only if a recorded decision changed the rule. Otherwise ask |
| Docs | 1 checkable statement: a name, number, path, command, or behavior | Correct it in place. If the thing is gone, remove the statement. If it isn't built yet, say so |
| Comments | 1 statement of behavior or a limit. A TODO is a plan item | Correct the comment, never the code |

## The 4 phases

| Phase | Model | What it does |
|---|---|---|
| 1. Index | haiku | Lists every claim, with its heading and lines. Judges nothing |
| 2. Check | haiku | Gives each claim 1 verdict, with evidence |
| 3. Confirm | sonnet | Tries to prove each DONE and STALE wrong. Skips the rest |
| 4. Rewrite | sonnet | Applies the confirmed list to the document, and nothing else |

**1. Index.** In a plan the claims are its item headings, so a search lists them. In prose, 1 section can
hold several. Compare the number of claims in the list, plus the settled ones you left out,
with a separate count, such as `grep -c '^### ' ROADMAP.md`. A claim missing from the list is never checked, and nothing says so.

**2. Check.** Work in batches of about 10 claims. Judge each claim against the code, never against its own
text: a ticked box is another claim. If the claim gives a command, run it only if it changes nothing. A commit
message shows that someone tried; the code at the named commit shows what is there.

| Verdict | It means | It needs |
|---|---|---|
| DONE | Plans only: every condition is met | A file and line, or a command and its output, for each condition |
| STALE | Part is built, or a name, number, or premise has moved | The evidence, and new wording that claims no more than it shows |
| VALID | Still true, or still to do, as written | What was checked |
| QUESTION | Only the owner can settle it: a ruling is missing, unclear, or contradicted | 1 sentence they can answer in 1 sentence, with your pick |

- **When torn, take the verdict that changes less:** STALE over DONE, VALID or QUESTION over STALE.
- **Look for a recorded ruling before you ask,** and don't ask what the code can answer.
- **"Not built" is a claim too.** Test the search first:
  [proving-an-absence](../proving-an-absence/SKILL.md).

**3. Confirm.** An agent that didn't give the verdict reruns the searches that decided it. It can narrow
the new wording, or move the verdict toward less change: DONE to any of the others, STALE to VALID or
QUESTION. It never moves one toward more change. If it thinks more should go, it says so in the report.

**4. Rewrite.** 1 agent edits each document, in place.

- **Built comes out of a plan.** Git keeps it. First move out anything in the item that still holds: a
  refusal, a limit, or a reason.
- **Part built: the rest becomes the item,** in the document's own format.
- **A refusal stays, with its reason.** Without it, the idea comes back as new.
- **VALID claims and open questions don't change by a character.**
- **Run the document's own checks,** such as its link check, and rebuild any page made from it. If it has
  none, say so in the report.

### Example

> **Orders export.** A button on the orders list, and a nightly email of the same file.

The button is at `src/orders/toolbar.tsx:41`. Searching the scheduled jobs for "export" finds nothing,
and the same search for "report" finds the weekly report job, so the search works. Verdict: STALE. New wording:

> **Nightly orders email.** Send the file the export button makes (`src/orders/toolbar.tsx`) every night.

## How many agents

**1 at a time, unless the owner gives a number.** 1 agent takes the batches in turn, a different one
confirms, then 1 rewrites. If you can't start a second agent, show the owner every DONE and STALE
with its evidence before you change anything.

More agents make it faster, and change nothing else. They split the batches in phases 2 and 3; each claim
still gets 1 check, and each DONE or STALE 1 more. Nobody votes. Each extra agent also spends
tokens reading its way in. Run 1 batch, multiply, and give the owner the estimate before a group starts.

[orchestrating-agent-delegation](../orchestrating-agent-delegation/SKILL.md) owns the models, the
estimate, and the review of the finished rewrite, which Confirm doesn't replace.

## Silent failures

| What happens | What to do |
|---|---|
| The code moved during the audit | List the files changed since the named commit. Check again any claim that rests on one |
| The document moved, so line numbers point at other claims | Find each claim by its heading or text |
| A spec was rewritten to match a bug | Ask, unless a recorded decision changed the rule |
| Something linked to a deleted item | Search the repo for its title and id before deleting |
| The run died part-way | Save each batch's verdicts outside the repo as it ends. Start only what is missing |
| "The rest is correct" | Say "no drift found". Nobody checked VALID twice |

## The report

1. The commit, how many claims were indexed, and how many got each verdict.
2. How many DONE and STALE verdicts Confirm overturned.
3. What came out, and what changed, with the evidence for each.
4. 1 list of questions. Write each answer into the document in the pass it arrives.

## Verification

1. The verdicts add up to the indexed claims.
2. Every changed line in the diff belongs to a confirmed DONE or STALE, or to a question the owner answered.
3. Every item taken out has evidence for each of its conditions, checked by 2 agents or by the owner.
4. No refusal or reason was lost, and no question was answered by a guess.

## Cross-references

- [orchestrating-elite-agent-qa](../orchestrating-elite-agent-qa/SKILL.md): an audit of the code itself.
- [guarding-a-regression](../guarding-a-regression/SKILL.md): turning a claim that keeps drifting into a
  check.

## Sources

Rule by rule: [references/sources.md](references/sources.md).
