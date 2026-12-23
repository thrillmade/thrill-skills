← back to [docs/timeline.md](../timeline.md)

## 2026-12-23 14:51 - Release 1 gates: declare the whole logmind cut since main, and run main's checks before the promotion opens

**Reasoning:** Branch fix/release-1-gates. The prose gate credits 1 new row only when its count covers the whole loss from the base, so the 30-word row plus a 1-word drop failed; a new 31-word row covers it. The promotion steps now run what CI requires before the pull request opens. AGENTS.md now says the logmind skill wins over the tool-owned block

**Alternatives considered:** Edit the 30-word row to 31: the gate credits nothing to a change that takes a ledger line out, Edit the logmind block in AGENTS.md: a tool owns it

**Implications:**
- A promotion step that fails is fixed on dev and the branch is cut again

---

