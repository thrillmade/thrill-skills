← back to [docs/timeline.md](../timeline.md)

## 2026-12-25 22:16 - Add documentation-audit: check a whole document against the code, and check twice only what would change it

**Reasoning:** Roadmaps and docs drift from the code, and nothing re-checks a claim until someone picks it up. The catalog covered the search behind 1 claim, 1 old value after a decision changes, and docs a new feature never got. It had nothing for a whole document.

**Alternatives considered:** Extend proving-an-absence or retiring-a-superseded-decision: both are nearly at the size limit, and each owns 1 search, not a pass over a document, Check every verdict twice: a claim wrongly left alone does no new harm, so the second check goes only to verdicts that would change the document, Several agents voting on each claim: the review rules allow no panels, so 1 agent takes the batches in turn unless the owner gives a number

**Implications:**
- A spec that differs from the code becomes a question for the owner, because the code may be the bug
- 5 sibling skills now point to it, and 2 of them lost a few words to stay under the size limit

---

