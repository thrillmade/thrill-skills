← back to [docs/timeline.md](../timeline.md)

## 2026-12-23 10:45 - Add bin/thrill, one command that keeps installed skills and roles equal to what is published

**Reasoning:** Nothing installed, updated, removed, or rolled back skills and roles in one safe step. git does the download, the private access, and the history, so one standard-library file is enough; the record holds commits only, and every verdict is worked out from git

**Alternatives considered:** Move the older Go program's subscribe code, Grow skills_current.py in place, which outside copies depend on

**Implications:**
- A file is replaced or removed only when it matches the history of the commit being installed, or a commit thrill installed before; --at, on that run and for that source, also allows copies from other branches
- A published copy that is not on main yet is left alone until main has it
- Hard stop scripts and shared rules are never removed automatically
- The first install still needs skills that npx skills manages to be taken out of its lock file

---

