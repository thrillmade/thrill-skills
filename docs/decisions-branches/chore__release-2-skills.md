← back to [docs/timeline.md](../timeline.md)

## 2026-12-23 22:28 - Take 14 skills out of the catalog

**Reasoning:** 2 hold one house's taste and way of working, so they move to that owner's private skills: thrill-design and making-decision-artifacts. 8 udts-* skills were empty placeholders that sent readers to a page with nothing on it; they come back with real content when that project is public. 4 were already replaced: brand-voice-review, component-sizing, design-token-naming, skillforge. The version index keeps all 14, marked retired, so a copy someone still holds can be told what happened to it

**Alternatives considered:** Leave a pointer page behind for each: 14 names stay in every agent's skill list and lead nowhere, Keep the placeholders until the content exists: an agent loads one, finds nothing, and has spent the read

**Implications:**
- A repo that still installs one of the 14 keeps its copy, and that copy gets no more updates
- The ledger test accepts a row for a retired skill, because rows are permanent and skills are not
- Every workflow step that looks up logmind's newest version passes a token, and a test fails when one does not: GitHub refused the anonymous step twice in one evening. The download after the lookup takes no token, so it can still be refused until setup-logmind changes

---

