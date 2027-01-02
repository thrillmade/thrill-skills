# AGENTS.md

This is the canonical instruction file for AI coding agents working in this
repository. Tools that understand `AGENTS.md` (Cursor, Codex, Windsurf,
Claude Code, Cline, Continue, Aider, ...) read this file directly. Per-tool
files like `CLAUDE.md` or `.cursorrules` are stubs that point here so the
guidance lives in one place.

## How work lands here

Finished work goes into `dev`, through clud-bug. When a piece is finished and committed, `clud-bug review <commit>` prints the briefs. Send each one whole to its own `reviewer` agent, fix what blocks, push, open a pull request into `dev`, and run `clud-bug land <pull request>` once every check has finished. [clud-bug's review record](https://github.com/thrillmade/clud-bug/blob/main/docs/review-record.md) has the rest. Only the owner merges into `main`.

clud-bug needs Node 22.12 or later, a `reviewer` agent, and the 2 hooks that `clud-bug lock` sets up. Without the hooks no review is saved, so `clud-bug land` refuses. [Its README](https://github.com/thrillmade/clud-bug#a-first-run) has the steps.

## Say why

A change that decides something says why, in `docs/decisions-branches/<branch>.md`: what was decided, the reason, what else was considered, and what follows from it. [logmind](https://logmind.dev) writes the entry:

```bash
logmind log --no-commit --no-interactive "what" -r "why" -a "what else was considered" -i "what follows"
```

Commit that file by name, with your own files. Without `--no-commit`, logmind commits every changed file in the folder. `logmind timeline --full` prints the history. `logmind log` also warns about links to `docs/timeline.md`, a page that's gone. Ignore those.

## Project Overview

The public catalog of thrillmade's agent skills (`skills/`) and agent roles (`.claude/agents/`). [README.md](README.md) says how to install them.

## Development Commands

```bash
python3 .github/scripts/validate_skills.py              # the skill gate — run it before you push
python3 .github/scripts/validate_agents.py              # the agent-role gate
python3 .github/scripts/gen_skill_directory.py --check  # the generated directory skill is current
python3 .github/scripts/gen_skill_versions.py --check   # every version-history row was published
python3 .github/scripts/stamp_versions.py --check       # every version/digest/origin stamp matches
python3 .github/scripts/check_prose_retention.py        # no undeclared prose removal
! logmind check-links | grep '  - ' | grep -v 'missing -> ../timeline.md'   # fails, and lists each broken link
pytest tests/ -q                                        # the gates' own regression guard
logmind log --no-commit --no-interactive "…" -r "…"     # writes the decision; commits nothing (see "Say why")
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
committed there; "0 changed" on a change that touched skills is a failed run.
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
  the commands: an agent would load a blank one as if it were a real guide, and no tool reads the
  `applies_to.author` line that says to hold it off.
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
  is no grandfather list and no exception path. An agent loads `SKILL.md` whole and opens
  `references/` only when it is told to, so a rule moved there can go unread.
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
change rather than per batch, so it carries the weight. `clud-bug review` and `clud-bug land`
carry it out: see [How work lands here](#how-work-lands-here).

**Into `main`: a person merges.** An agent prepares the promotion, opens the pull request, and
hands off. It never merges it.

**A red check is fixed, not merged past.** Read the failing step first.

**Every failing step is real** — including one where the check's own step never ran because a
*setup* step died. A skipped verdict is not a passing verdict. Re-run it or fix it; do not
reason your way past it.

**The forge enforces little of the above.** On `dev` it requires a pull request and a passing
`ci`, and no approving review
(`gh api repos/thrillmade/thrill-skills/rules/branches/dev` shows what is live). `main`'s
approving-review rule is bypassed in practice. Nothing there checks that an independent review
happened, or tells an agent from a person. `clud-bug land` checks for the review, but GitHub's
merge button goes around it. That a rule is not enforced is a property of the forge, not a
permission.

## Promoting `dev` to `main`

A person merges the promotion; an agent prepares the branch. The promotion is opened from a
`promote/<date>` branch, never with `dev` as the head: squash-only merging keeps `dev` and `main`
from sharing a recent merge base, so a `dev` head conflicts. The branch takes `main` in by
ancestry only (`git merge -s ours`), which **throws away, without a word, anything `main` has and
`dev` does not**. Dependabot security updates go straight to `main`, so check first.

1. Finish the reviews first. A fix from one goes to `dev`, never onto the promotion branch. A
   release holding work that skipped `dev`, or the first release under the review rule above, gets
   2 reviewers. `clud-bug check` lists what landed on `dev` with no review record. The records stay
   on the machine that landed the work.
2. Freeze `dev` at a named commit.

   ```bash
   git fetch origin && git rev-parse origin/dev               # the frozen commit
   python3 .github/scripts/check_prose_retention.py --base origin/main --head origin/dev
   ```

   The second command adds up every cut since the last release, so it can ask for rows that no
   single pull request needed. Land those on `dev` first, then freeze again.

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
   ! logmind check-links | grep '  - ' | grep -v 'missing -> ../timeline.md'   # fails on a broken link
   pytest tests/ -q
   ```

5. Open the pull request into `main`. The owner merges it. Until the owner takes `check-links` off
   the checks `main` requires, it can't merge: no workflow reports that check now.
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
