← back to [docs/timeline.md](../timeline.md)

## 2026-12-31 00:11 - The skills describe clud-bug 2.0.0, not the GitHub bot it replaced

**Reasoning:** clud-bug 2.0.0 runs on a person's machine: it prints briefs, saves what reviewer agents answer, and lands a pull request only when that record holds. The skills still taught the old bot's comments, workflows, strict mode, and byte budgets, and 2.0.0 has none of them. It reads no skills either, so kind and applies_to no longer do anything there

**Alternatives considered:** Retire clud-bug-collaboration and publish a new name: people have it installed, and thrill update would only take their copy away, Keep both versions in 1 skill: an agent would have to work out which half applies, Correct the byte budget in issue 273 to its new value: 2.0.0 has no budget, and a hand-copied number goes stale again

**Implications:**
- clud-bug-collaboration and token-frugal-tooling move to 2.0.0, because what they told agents to do is reversed
- The skill links to clud-bug's own docs for settings, hooks, and tool versions, and copies none of them
- The 2 templates say that nothing holds a blank copy back, so finish one before installing it
- The new-skill form no longer asks for a review mode, which no tool reads
- Issue 273 is settled

---

