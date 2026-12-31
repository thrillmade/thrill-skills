---
version: "2.0.0"
digest: "9e414a23f499"  # is your copy current? github.com/thrillmade/thrill-skills/blob/main/docs/skill-versions.json
origin: "https://github.com/thrillmade/thrill-skills"
name: token-frugal-tooling
description: |
  Use in a project that has logmind (`.logmind/config.yml` or `docs/decisions.md`) when you are about to read or regenerate `docs/timeline.md` or `docs/file-structure.md`, or are looking for a quiet flag for logmind or clud-bug. Says why the 2 files look cut short, how to get the full view, and that neither tool has a quiet mode. For logging a decision, load `logmind`; for landing work, load `clud-bug-collaboration`.
---

# Token-frugal tooling — quick reference

logmind keeps the files it generates short, so an agent spends few tokens
reading them. The defaults below land automatically; this skill is just so
you don't re-learn them every session.

## When to use

- logmind is installed (see frontmatter) and you're about to read a compact
  on-disk artifact, and want the one-line default rather than re-reading the
  tool's full skill.
- You want a tool's output shorter and are about to guess at a quiet flag.

## When NOT to use

- You need the mechanism behind a default, not just the default itself —
  that detail is owned by the per-tool skill this one cross-references, not
  duplicated here.

## No quiet mode

logmind v1.2.0 has no quiet mode. Neither does clud-bug 2.0.0: it ignores
`CLUD_BUG_QUIET`, and `--quiet` is an error. Take both out of old scripts.

## On-disk artifacts default to brief

When you read these files, expect compact format — the legacy verbose
view is opt-in. Both apply org-wide on next regen after a logmind upgrade.

| File | Default since | Shape |
|---|---|---|
| `docs/file-structure.md` | logmind v0.5.0 | Tree capped at **depth 2**. Override per-invocation: `logmind file-structure --max-depth N` or `logmind tree --max-depth 0` for unbounded. |
| `docs/timeline.md` | logmind v0.5.4 | Per month: header with `(N decisions)`, newest entry + `... N-2 more decisions ...` elision + oldest entry. ≤2-entry months show all entries. `logmind timeline --full` recovers the legacy per-decision listing. |

## Verification

- `logmind doctor` flags stale logmind templates, hooks and merge drivers
  and exits non-zero on drift. It does not probe clud-bug, and its version
  line is unreliable in v1.2.0 — check clud-bug's version with its own CLI.

## Cross-references

- [logmind](../logmind/SKILL.md) — when / how to log decisions; reading
  prior context.
- [clud-bug-collaboration](../clud-bug-collaboration/SKILL.md) — getting
  work reviewed and landed where clud-bug is switched on.

## Sources

- The logmind versions and defaults above are drawn from logmind's own
  release notes; the primary citation lives in the logmind skill, which this
  page compresses. The clud-bug line was checked against the 2.0.0 program.
