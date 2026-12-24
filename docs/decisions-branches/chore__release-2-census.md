← back to [docs/timeline.md](../timeline.md)

## 2026-12-23 21:58 - Take out the weekly census and the 2 clud-bug workflows

**Reasoning:** The census filed 20 weekly reports and re-filed the same suggestions, and nothing acted on them. notify-clud-bug proposed each baseline-skill change to clud-bug, where 9 of its pull requests have sat open since November; clud-bug-self-update kept clud-bug's own files here up to date. clud-bug is being rebuilt, and how it takes its skills is settled there. CATALOG_NAMES moved to skill_version.py first, because the version index is generated from it, and its rename guard moved with it

**Alternatives considered:** Turn the schedule off and keep the code: 4,000 lines and as many of tests to keep green for something nobody reads

**Implications:**
- Skills are judged when something happens to them (a finding, a change), not on a timer
- An edit to a baseline review skill no longer opens a pull request on clud-bug. Until its rebuild lands, someone updates it by hand: the steps are in docs/integrating-with-agent-skills.md, under "By hand today"
- The secrets AI_GATEWAY_API_KEY and CLUD_BUG_NOTIFY_PAT have no user here any more

---

