# AGENTS.md

This is the canonical instruction file for AI coding agents working in this
repository. Tools that understand `AGENTS.md` (Cursor, Codex, Windsurf,
Claude Code, Cline, Continue, Aider, ...) read this file directly. Per-tool
files like `CLAUDE.md` or `.cursorrules` are stubs that point here so the
guidance lives in one place.

<!-- logmind-start -->
<!-- logmind-block-version: v8-pointer -->
## Decision logging — `logmind log` is REQUIRED for substantive commits

**`logmind log` replaces `git add` + `git commit` + `git push` for any change that carries a decision** — do not run those git commands directly.

> **DO NOT run raw `git add` / `git commit` / `git push` for substantive code changes.**
> The commit-msg hook installed by `logmind init` warns when raw git is used on
> a substantive commit; the intent is to prevent the warning, not bypass it via
> `--no-verify`. Typo / whitespace / dep-bump-only commits MAY use raw git.

```bash
logmind log "summary" -r "why" -a "alternative" -i "implication"
```

This project uses [logmind](https://logmind.dev). What counts as a decision, branch routing, `--stage scoped` for unrelated WIP, `logmind doctor`, and the required-reading list ([`docs/timeline.md`](docs/timeline.md), [`docs/decisions.md`](docs/decisions.md), [`docs/file-structure.md`](docs/file-structure.md), `docs/decisions-branches/<branch>.md`) all live in the **`logmind` agent skill** at https://github.com/thrillmade/thrill-skills/tree/main/skills/logmind.
<!-- logmind-end -->

Where the block above and the `logmind` skill disagree, the skill wins: use `logmind log --no-commit`,
then commit the decision file and your own files by name. Plain `logmind log` commits every changed
file, so in a shared folder another agent's unfinished work rides along.

## Project Overview

<!-- Replace with a short description of what this project does. -->

## Development Commands

```bash
python3 .github/scripts/validate_skills.py              # the skill gate — run it before you push
python3 .github/scripts/validate_agents.py              # the agent-role gate
python3 .github/scripts/gen_skill_directory.py --check  # the generated directory skill is current
python3 .github/scripts/gen_skill_versions.py --check   # every version-history row was published
python3 .github/scripts/stamp_versions.py --check       # every version/digest/origin stamp matches
python3 .github/scripts/check_prose_retention.py        # no undeclared prose removal
logmind check-links                                     # every markdown link resolves
logmind check-decisions                                 # changed code needs a decision entry (the check prints its own rule)
pytest tests/ -q                                        # the gates' own regression guard
logmind log --no-commit "…" -r "…" -a "…" -i "…"        # writes the decision; commits nothing (see above)
```

The validator runs in about a second. The suite takes minutes: most of its wall clock is the
two mutation files (`test_prose_retention_mutations.py`, `test_skill_directory_mutations.py`),
which each run the real suites in a subprocess once per mutation — that is what makes "this
guard can fail" a fact rather than a claim, and it is worth the wait. Run the fast subset while
iterating —
`pytest tests/ -q --ignore=tests/test_prose_retention_mutations.py --ignore=tests/test_skill_directory_mutations.py`
— and the whole thing before you push. **Neither the validator nor the suite is optional before opening a
PR** — CI runs both, unconditionally. (No test count or duration is quoted here on purpose: a
hand-kept number with no gate reads as true until one quietly isn't. Run it and read the
output.)

Each `--check` generator has a `--write` that repairs its own staleness; never hand-edit a
stamp or the directory. `check_prose_retention.py` and `gen_skill_versions.py` read git history,
not the working tree, so an agent that may not commit runs them in a scratch clone with its changes
committed there; "0 changed" on a change that touched skills is a failed run. Locally
`logmind check-decisions` reads only staged changes; CI runs the same rule on the PR diff,
excluding `docs/` and every `*.md`.
`logmind log` commits and stages the whole tree by default; an agent that may not commit drafts
the entry with `logmind log --no-commit` and reports it.

## Changing a skill here

This catalog's own rules for writing a skill. The authoring craft lives in the `skill-smith`
agent (`.claude/agents/skill-smith.md`), which is generic and obeys whatever repo it works in;
this is what it finds here.

- **Upstream.** This repo, `thrillmade/thrill-skills`, is the origin every skill's `origin` field
  names. A change to an installed copy is made here, by PR into `dev`, with the research behind
  it in the PR body.
- **Placement.** A new skill gets its row in `docs/placement-map.json` before it is written, with
  its `family` and `owns` (32 bytes at most); then
  `python3 .github/scripts/gen_skill_directory.py --write` regenerates `finding-a-catalog-skill`.
  That directory is a skill because a skill is the only thing that reaches a repo holding copies.
  Run the script with no arguments to see how much room it has left. Nothing checks that an
  `owns` line still fits a skill you have rewritten, so read it.
- **README.** Its 4 groups are the only list of them. A new skill gets a table row, and its name goes
  in that group's command: `npx skills add` skips a name it doesn't know and says nothing, so a
  test compares each command with its table. The 2 blank templates have a row and stay out of
  the commands, because only clud-bug reads the `applies_to.author` line that holds them off.
- **Removing a skill.** Take out its folder, its map entry, its README row, and its name in the
  command, then regenerate the directory. The version index keeps it, marked retired. If something
  replaces it, add a row to the table in
  [the guide](docs/integrating-with-agent-skills.md#when-a-skill-is-removed). A skill marked
  `SUPERSEDED` that stays for a while sits in a `deprecated` family in the map (add it back if it is
  gone), so the directory doesn't send agents to it.
- **House shape.** Re-measure it (`grep -h '^## ' skills/*/SKILL.md | sort | uniq -c | sort -rn`).
  At the time of writing: `## When to use` / `## When NOT to use` / body / `## Verification` /
  `## Cross-references` / `## Sources`, with `**REQUIRED BACKGROUND:** <skill>` marking a hard
  dependency.
- **Provenance.** Each skill's research trail is its `references/sources.md`, and `## Sources` is
  one line linking it. The catalog is mid-migration from inline citation; a planned clean-up
  converts the rest.
- **Frontmatter.** `name` equals the directory name (`^[a-z][a-z0-9-]{0,62}$`); a `description`
  saying when to reach for it; optional `kind` (`rule` | `writing` | `design`); optional
  `applies_to` with `paths` globs and `extensions`. Never `review_mode` — removed from the schema;
  only stale docs mention it. `version`, `digest` and `origin` are written by
  `stamp_versions.py --write`, except that you type a MAJOR `version` (the guidance reversed) or a
  MINOR one (new guidance) yourself, in the edit that earns it. `validate_skills.py` owns the
  contract.
- **Size.** The body cap is `SIZE_LIMIT` in `validate_skills.py`, which owns the argument; there
  is no grandfather list and no exception path. The consumer that sets it is clud-bug, which
  reads `SKILL.md` alone: `references/` appears nowhere in its source or templates, and its
  prompt does `head -c $MAX_SKILL_BYTES`. Here, moving prose to `references/` takes it out of
  review.
- **Removing prose** from a `SKILL.md` needs a row in [`docs/prose-removals.md`](docs/prose-removals.md),
  or the retention gate fails it. That file says what counts and why the gate exists.
- **Old inventories.** 3 reports from 2026-07-16 are kept as a record, and nothing updates them:
  [clud-bug](docs/skill-census/2026-07-16-clud-bug.md),
  [logmind](docs/skill-census/2026-07-16-logmind.md), and
  [tokenomics](docs/skill-census/2026-07-16-tokenomics.md).

## The `dev` branch

Work lands on `dev` first and reaches `main` in batches. `dev` is somewhere work *passes
through*, not somewhere work *lives*. These are the organisation's rules, not this repo's;
changing them is not a local decision.

**Branch from `dev`, and open the pull request into `dev`.** The default base is `main`, so set
it by hand. Never push straight to `dev` — no workflow runs on a push there, so the commit is
checked by nothing.

**Into `dev`: an independent review, once per finished piece.** A change may merge once an agent
that did **not** build it has reviewed it, when the piece is finished rather than after every
commit, and what it found has been dealt with. **One reviewer normally. Two where the work is
risky or changes a check**: one looks for bugs, the other only at that risk. Fix in one pass, have
a reviewer look once at only what the fix changed, then stop. If something that loses data,
exposes something private, or breaks the product is still open, the change does not merge.
A part that wasn't reviewed is still open: it gets reviewed before the change merges.
**Independence means a different agent.** A fresh context window on the same agent is not a
different agent, and neither is the same agent asked to look again. The review is not a GitHub
approval; a PR into `dev` reports no review decision at all. This is the only rule applied per
change rather than per batch, so it carries the weight.

**Into `main`: a person merges.** An agent prepares the promotion, opens the pull request, and
hands off. It never merges it.

**A red check is fixed, not merged past.** Read the failing step first.

**Every failing step is real** — including one where the check's own step never ran because a
*setup* step died. A skipped verdict is not a passing verdict. Re-run it or fix it; do not
reason your way past it.

(`check-links` and `check-derived-docs` used to check out the head branch by name, so a run
still in flight when the PR merged died at the checkout step with `A branch or tag with the
name '…' could not be found` — a red that was an artifact, not a verdict. Fixed in #223 by
checking out the SHA instead; if you see that exact message again, it's a regression, not a
known quirk.)

**Batching dilutes exactly one check.** `check-decisions` asks only whether *some* decision file
is in the diff, so one entry clears a whole batch. Every change still logs its own regardless.

**The forge enforces little of the above.** On `dev` it requires a pull request and a passing
`ci`, and no approving review
(`gh api repos/thrillmade/thrill-skills/rules/branches/dev` shows what is live). `main`'s
approving-review rule is bypassed in practice. Nothing there checks that an independent review
happened, or tells an agent from a person. That a rule is not enforced is a property of the forge,
not a permission.

## Promoting `dev` to `main`

A person merges the promotion; an agent prepares the branch. The promotion is opened from a
`promote/<date>` branch, never with `dev` as the head: squash-only merging keeps `dev` and `main`
from sharing a recent merge base, so a `dev` head conflicts. The branch takes `main` in by
ancestry only (`git merge -s ours`), which **throws away, without a word, anything `main` has and
`dev` does not**. Dependabot security updates go straight to `main`, so check first.

1. Finish the reviews first. A fix from one goes to `dev`, never onto the promotion branch. A
   release holding work that skipped `dev`, or the first release under the review rule above, gets
   2 reviewers.
2. Freeze `dev` at a named commit and check its 2 derived docs. Use a clone in a folder named
   `thrill-skills`, because `docs/file-structure.md` records the folder's name. A workflow pushes a
   commit onto the promotion branch when either doc is out of date, and `check_release.py` then
   refuses the branch (#356).

   ```bash
   git fetch origin && git rev-parse origin/dev               # the frozen commit
   git checkout <frozen commit>
   logmind timeline --write docs/timeline.md --check
   logmind file-structure --write docs/file-structure.md --check
   ```

3. Cut the branch from that commit, take `main` in, and rebuild the version index:

   ```bash
   git checkout -b promote/<date> <frozen commit>
   git merge -s ours origin/main
   python3 .github/scripts/gen_skill_versions.py --write   # full clone, origin fetched
   git add docs/skill-versions.json && git commit -m "Regenerate the version index"
   ```

4. Run the checks on that exact commit. They need `gh`, the network, and a full clone.

   ```bash
   python3 .github/scripts/check_release.py promote/<date>
   python3 .github/scripts/check_prose_retention.py --base origin/main --head promote/<date>
   python3 .github/scripts/validate_skills.py
   python3 .github/scripts/validate_agents.py
   python3 .github/scripts/gen_skill_versions.py --check
   python3 .github/scripts/gen_skill_versions.py --lag
   logmind check-links
   pytest tests/ -q
   ```

5. Open the pull request into `main`. The owner merges it.
6. Confirm `main` has the branch's files: `git fetch origin && git diff --exit-code origin/main promote/<date>`.
7. Run `bin/thrill update`, then `bin/thrill status`. If a skill or role is moving to or from another
   source, wait until that source's release is on its `main` too, and merge the release that takes
   the name out first. `thrill update` removes a copy that no source publishes, and stops when 2
   sources publish the same name.

**If any check in step 2 or 4 fails, stop.** Bring the fix to `dev` by pull request, then cut the
branch again from step 2. `check_release.py` names each file and the `main` commits that touched it;
its header has the exact rule. If `dev` already has a change in another form, put a line
`Takes main <full commit id>` for each of those commits in the message of a commit on `dev`: a squash
makes the pull request's description that message, so write the lines there.

The version index is rebuilt in step 3 because a version gets its history row in
`docs/skill-versions.json` only after a squash lands it on `dev`, and nothing pushes to `dev`:
`dev`'s copy of the index lags by the newest row of each skill changed since the last promotion.
The tool subscribers run to check their copies reads `main`, so that lag is harmless until the
promotion. The `validate-skills` workflow's `--lag` step runs only on pull requests whose base is
`main` and fails while a row is still missing; its message repeats the repair.
A version committed on a pull request into `main` that skips `dev` cannot get a row yet, because a
row may cite only a commit on `dev` or `main` (a squash leaves a pull request branch's commits
unreachable): `--lag` warns by name and does not fail, and the next promotion's regeneration adds
the row.

<!-- clud-bug-start -->
<!-- clud-bug-block-version: v2 -->
## clud-bug — Claude PR review

This repo uses [clud-bug](https://cludbug.dev) for automatic PR reviews.
Full collaboration rules — fix-push flow, skill structure, comment format,
strict-mode mechanics, workflow-edit constraint — live in the bundled
[`clud-bug-collaboration` skill](skills/clud-bug-collaboration/SKILL.md).
Read that skill before pushing fixes addressing prior review threads.

Strict mode is **on** in this repo (workflow check fails on critical findings). Toggle via `.claude/skills/.clud-bug.json`
(read from PR **base ref**, so PRs can't disable strict-mode on themselves).

For agent invocations of the `clud-bug` CLI, prefer `CLUD_BUG_QUIET=1`
(or pass `--quiet`) — suppresses progress chatter and emits a single
`ok <key-value>` summary line per command.

_Installed at clud-bug v0.7.0-rc.20._
<!-- clud-bug-end -->

### clud-bug review coverage here is intermittent — measure it, don't assume it

The block above describes the mechanism and is regenerated by `clud-bug update`, so
nothing measured belongs inside it. What is measured belongs here. The `clud-bug-review`
check on this repo has had five eras (the first four measured 2026-11-03, the fifth
2026-11-13; probe control-tested against the known hits below):

- Before #188, mixed — not a clean era: #187 carries a workflow-produced `success` (from
  the then-extant `clud-bug-review.yml` on its own branch) *and* an App-posted `neutral`;
  #150 is an App `failure`; #120 has no run at all.
- `neutral` *"clud-bug review unavailable"* from #188 through at least #269 — the outage era.
- `success` *"clud-bug review — clean (notarized)"* from the App on #274 and #277
  (October) — the App did produce real reviews after the outage.
- **Absent entirely** on #293–#296 (November): no check-run at all. The review *workflow*
  was removed in #117 (the App migration), so a check-run exists only when the App posts
  one, and in that stretch it posted nothing. Strict mode cannot fail on a review that
  never runs.
- **Posting again, not every time**, from #316 (2026-11-11): of the seven PR heads #316,
  #318, #320, #322, #323, #324 and #325, five carry `success` *"clean (notarized)"* and
  two carry `neutral` (#320 a coverage-gap notice, #324 *"review unavailable"*). #295's
  head, checked in the same pass, still has no check-run.

So a `success` here is a real review of the head. A `neutral` means the head was not
certified: a review may still be attached, but it can sit on an earlier commit (#324's
does) or carry a coverage gap (#320's check says so). A missing check-run is no review at
all. The per-change review gate above is carried by an independent agent every time; a clud-bug
review is extra evidence when it arrives, never the gate. Re-check before relying on it,
and control-test an empty result against #274's head SHA (the cleanest known hit) before
reading absence as fact:

```bash
gh api repos/thrillmade/thrill-skills/commits/<sha>/check-runs \
  --jq '.check_runs[] | select(.name=="clud-bug-review") | "\(.conclusion) \(.output.title)"'
```
