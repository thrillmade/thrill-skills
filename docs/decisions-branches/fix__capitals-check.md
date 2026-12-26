← back to [docs/timeline.md](../timeline.md)

## 2026-12-25 21:37 - The skill check refuses 2 published paths that are one name on a Mac disk

**Reasoning:** A skill holding 2 files whose names differ only in capitals can leave a clone of the catalog on a Mac unable to update, and nothing stopped one being published.

**Alternatives considered:** Read the names from disk: a Mac cannot hold both, so the check would pass there. Check only skills and agent roles: a clash anywhere in the repository sticks the same clone.

**Implications:**
- The check reads git's index, so a new file is seen once it is staged
- Composed and decomposed forms of an accented letter count as one name
- bin/thrill does not repair a clone that is already stuck

---
