← back to [docs/timeline.md](../timeline.md)

## 2026-12-30 23:34 - clud-bug 2.0.0 checks reviews here, and logmind's generated pages and bots are gone

**Reasoning:** clud-bug 2.0.0 checks that another agent reviewed a change before it lands on dev. check-derived-docs pushed a commit onto a branch when a generated page was out of date, which could come after the review of that branch. check-links and check-derived-docs downloaded logmind on every run. check-decisions did not, and it only looked for a changed decision file; clud-bug's first brief asks for a missing reason on a change with 20 or more lines outside docs. logmind's weekly updater reads its version from 2 of the deleted workflows, so left in place it could only skip, and its notice says to run logmind init, which installs these workflows. The old clud-bug command, commit hook, settings file, and 5 skill copies go too: no script, test, or workflow here read them

**Alternatives considered:** Keep the pages and their check: a generated file to remake on each branch that adds a decision, Keep the decision check: clud-bug's reviewer asks why when a change has no entry, Keep the 2 skill copies whose names appear in agent roles: the roles name the skill, not the copy, and both skills are published from skills/ here

**Implications:**
- main still requires the check check-links (repository ruleset 16434011), and no workflow reports it now. The owner has to take that requirement off before the next release to main, or it waits forever
- GitHub runs the weekly updater from main, which keeps it until the next release. It is turned off on GitHub until then
- logmind timeline --full prints the history from the decision files, which all stay, unedited
- Decision files still link to docs/timeline.md, new ones included. logmind check-links fails because of them, so the command in AGENTS.md leaves those lines out and fails on any other. Nothing on GitHub checks the links between docs now; validate_skills.py still checks the links under skills/
- clud-bug 2.0.0 reads no skills, so the size limit in validate_skills.py loses the reason it was written for. The limit stays, and the text now says so
- A clone where logmind init once ran has git hooks that make both pages again and stage them. Take the hooks out of that clone
- A change to bin, tests, or a root file that can turn pytest off takes 2 reviewers, as the settings file says, and so does a change under .github or .claude

---

