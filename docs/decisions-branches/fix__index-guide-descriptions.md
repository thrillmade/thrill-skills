← back to [docs/timeline.md](../timeline.md)

## 2026-12-25 19:57 - The skill check enforces the format's 1,024-character description limit, and the version index is the same from every clone

**Reasoning:** 6 descriptions were over the limit and nothing failed. The index stored 2 counts that move with the branches a clone has downloaded, and with commit dates out of order one more branch could also change the commit a row cites.

**Alternatives considered:** Take out the 2 counts only: a test with a commit dated before its parent still wrote different files, Count only commits on dev and main: the line would still change at every promotion with no skill changed

**Implications:**
- A SKILL.md description over 1,024 characters fails validate_skills.py. The final newline of a block description counts
- gen_skill_versions.py --write stops in a clone that has no origin/dev or no origin/main, and prints the counts to its log

---

