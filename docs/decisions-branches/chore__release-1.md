← back to [docs/timeline.md](../timeline.md)

## 2026-12-23 10:28 - Release 1: check main before a promotion, one review rule, drop the unpublished npm package

**Reasoning:** A promotion merges main with -s ours, which silently drops anything only main has. README pointed people at a package name nobody had published. Review text in AGENTS.md and the reviewer role lagged the shared rule.

**Alternatives considered:** A normal merge of main: rejected, squash-only history makes identical files conflict, Comparing with any pull request merged into main: rejected, a dependency update sent straight to main would match itself

**Implications:**
- check_release.sh runs in validate skills on pull requests into main and fails when it cannot tell
- After a commit lands straight on main the check fails until dev has taken every file that differs since the last promotion

---

