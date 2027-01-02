## 2027-01-01 19:52 - The clud-bug skill looks for the hooks in Claude Code's managed settings too, and sends a person to clud-bug lock

**Reasoning:** clud-bug 2.1.0 can put its 2 hooks in managed settings. The old check read only ~/.claude/settings.json, so on a computer set up with clud-bug lock an agent would report them missing and ask for them again.

**Alternatives considered:** Point at clud-bug check instead: it doesn't look at the hooks

**Implications:**
- The check reads both places on macOS, Linux, and WSL

---

