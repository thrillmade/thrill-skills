← back to [docs/timeline.md](../timeline.md)

## 2026-12-23 10:28 - Release 1: check main before a promotion, one review rule, drop the unpublished npm package

**Reasoning:** A promotion merges main with -s ours, which silently drops anything only main has. README pointed people at a package name nobody had published. Review text in AGENTS.md and the reviewer role lagged the shared rule.

**Alternatives considered:** A normal merge of main: rejected, squash-only history makes identical files conflict, Comparing with any pull request merged into main: rejected, a dependency update sent straight to main would match itself, Telling a promotion by its branch name: rejected, history says where a branch was cut, Accepting a file because some dev commit once held main's version: rejected, it lets through a change main made later

**Implications:**
- check_release.py runs in validate skills on pull requests into main, on the commit being released, and fails when it cannot tell
- A promotion carries nothing of its own beyond the version index
- A change made straight on main has to be in the dev commit being released, or be named there with a `Takes main <full commit id>` line

---

