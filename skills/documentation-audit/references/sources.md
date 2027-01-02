# Sources: documentation-audit

Why [documentation-audit](../SKILL.md) holds what it holds: the research trail for maintainers. The skill states each rule as the catalog's own opinion; this file records where each came from. The web pages were read in December 2026.

## From practice

- The 4 phases, the verdicts DONE, STALE, VALID, and QUESTION, the second check that only DONE and STALE get, and the rule that it moves a verdict only toward less change: used on a roadmap in one of our projects.
- Why the second check is needed at all: [proving-an-absence](../../proving-an-absence/SKILL.md) records an audit in which more than half of the flagged claims were cleared on a second look.
- UNCHECKED, the index of every section in prose, the row for instruction files, and the rule on generated parts: an independent agent followed the skill on a real document and found each of them missing.
- Batches of about 10 claims: a starting size from practice, not a measured limit.
- "No drift found" instead of "correct": the claims marked VALID get 1 check, so how many of them are wrong is unknown.
- Auditing a clean checkout at 1 commit: the project version instead listed the files other agents had open. A named commit makes that list unnecessary.
- The example in the skill is invented.

## House rulings

- 1 agent at a time unless the owner gives a number: [orchestrating-elite-agent-qa](../../orchestrating-elite-agent-qa/SKILL.md) says this for an audit of a whole codebase.
- An estimate before a group starts: [orchestrating-agent-delegation](../../orchestrating-agent-delegation/SKILL.md).
- No votes: the ruling against panels, recorded in orchestrating-elite-agent-qa's [sources](../../orchestrating-elite-agent-qa/references/sources.md).
- The model for each phase follows the table in orchestrating-agent-delegation. Index and Check are exploring code and docs, Confirm is reviewing, and Rewrite is building to a spec: the confirmed list.
- A document is corrected in place, built work comes out of a plan, and a refusal stays with its reason.

## Published pages

- Google, [Documentation best practices](https://google.github.io/styleguide/docguide/best_practices.html), advisory: "First delete what you're certain is wrong, ignore what's unclear." Rewrite removes only what was confirmed and leaves the unclear claims alone. The page also says "Default to delete or leave behind if migrating". The skill doesn't follow that line, because in a plan a wrong deletion loses work nobody has done. It asks the owner instead.
- *Software Engineering at Google*, [chapter 10](https://abseil.io/resources/swe-book/html/ch10.html), advisory: "when a document no longer serves any purpose, either remove it or identify it as obsolete". The skill gives the owner that choice.
- Tan et al., iComment, SOSP 2007, [doi:10.1145/1294261.1294276](https://doi.org/10.1145/1294261.1294276), a study: where comments and code disagreed, some of the faults were in the code. This is why a statement of what the code is meant to do becomes a question when the code differs. The figures are in [retiring-a-superseded-decision](../../retiring-a-superseded-decision/SKILL.md).
