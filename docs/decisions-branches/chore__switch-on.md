← back to [docs/timeline.md](../timeline.md)

## 2026-12-30 23:34 - clud-bug 2.0.0 checks reviews here, and logmind's generated pages and bots are gone

**Reasoning:** clud-bug 2.0.0 checks that another agent reviewed a change before it lands on dev. check-derived-docs pushed a commit onto a branch when a generated page was out of date, which could come after the review of that branch. check-links and check-derived-docs downloaded logmind on every run. check-decisions did not, and it only looked for a changed decision file; clud-bug's first brief asks for a missing reason on a change with 20 or more lines outside docs. logmind's weekly updater reads its version from 2 of the deleted workflows, so once this reaches main it could only skip, and its notice says to run logmind init, which installs these workflows. The old clud-bug command, commit hook, settings file, and 5 skill copies go too: no script, test, or workflow here read them

**Alternatives considered:** Keep the pages and their check: a generated file to remake on each branch that adds a decision, Keep the decision check: clud-bug's reviewer asks why when a change has no entry, Keep the 2 skill copies whose names appear in agent roles: the roles name the skill, not the copy, and both skills are published from skills/ here

**Implications:**
- main still requires the check check-links (repository ruleset 16434011), and no workflow reports it now. The owner has to take that requirement off before the next release to main, or it waits forever
- The weekly updater runs from main, so it can only skip once this reaches main. It is turned off on GitHub until then
- logmind timeline --full prints the history from the decision files, which all stay, unedited
- Decision files still link to docs/timeline.md, new ones included. logmind check-links reports each one, so AGENTS.md filters those lines out. Nothing on GitHub checks the links between docs now; validate_skills.py still checks the links under skills/
- A change to bin, tests, or a root file that can turn pytest off takes 2 reviewers, as the settings file says, and so does a change under .github or .claude

---

