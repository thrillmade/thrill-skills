# Keeping thrill-skills in your repo

For a repo that holds copies of these skills. To install them, start with the [README](../README.md#install).

## Look after your copies

- **Take what you need.** An agent reads the description of every installed skill in every session, so start with 1 group.
- **Commit what the installer writes.** `npx skills` puts each skill in `.agents/skills/` and records it in `skills-lock.json`. For Claude Code it also adds a link in `.claude/skills/`. Commit all 3, and leave the links as links.
- **Don't edit an installed copy.** The next update that changes the skill replaces your edit. To change a skill for everyone, [propose it here](#propose-a-skill). To change it only for you, copy it to a new folder with a new `name`.
- **Pin a version if you need the same bytes every time.** `npx skills add thrillmade/thrill-skills#<commit>` records that commit, and `npx skills update` then leaves the skill where it is.
- **If you use clud-bug,** it installs its own 4 review skills and lists them in `.claude/skills/.clud-bug.json`. Commit that file too. `clud-bug update` refreshes those 4.

Nothing here opens a pull request in your repo, and this catalog doesn't know who has copies. You check, and you update.

## Is my copy current?

Run this from your repo's root. It needs Python 3, reads only your own files, and downloads 1 public list:

```bash
curl -fsSLO https://raw.githubusercontent.com/thrillmade/thrill-skills/main/.github/scripts/skills_current.py
python3 skills_current.py
```

It looks in both `.agents/skills` and `.claude/skills`, and counts a link and its target once.

| It says | It means |
|---|---|
| `current` | Your `SKILL.md` is what `main` publishes. |
| `STALE n` | Your copy is `n` published versions behind. |
| `DIVERGED` | Your copy was never published here. Someone edited it, or it is newer than `main`. |
| `unpublished` | Your copy came from a branch, so it isn't behind. |
| `mirrored` | The skill is written in another repo, and this catalog can't say whether your copy is old. |
| `retired` | The skill [has been removed](#when-a-skill-is-removed) from this catalog. |
| `local-skill` | The skill isn't from this catalog. |

It compares only `SKILL.md`. 4 skills also have a `references/` folder, and a change there doesn't show: `defining-a-voice`, `empirical-design-principles`, `writing-interface-copy`, and `writing-marketing-copy`.

It exits `0` when nothing needs you, `1` when a copy is stale, diverged, or retired, and `2` when it couldn't check anything. Treat `2` as a failure in your own CI.

To update a copy that is behind, run `npx skills update`, or the `npx skills add` line the check prints.

### The 3 fields in every skill

Every `SKILL.md` here opens with these. They are for you: the check works out the digest from the file itself, so editing a field changes nothing.

```yaml
version: "1.4.2"
digest: "c894961136c7"
origin: "https://github.com/thrillmade/thrill-skills"
```

- **`version`** says which revision you have. Each skill has its own. The first number goes up when the advice reverses, the second when there is new advice, and the third when the same advice is tightened or corrected.
- **`digest`** identifies the exact file. To work it out by hand: change CRLF line endings to LF, delete the `version:`, `digest:`, and `origin:` lines from the frontmatter, take the SHA-256 of what is left, and keep the first 12 characters.
- **`origin`** says where the skill comes from.

[`docs/skill-versions.json`](skill-versions.json) lists the current `version` and `digest` of every skill, and the past ones. The `computedHash` in `skills-lock.json` is a different number that `npx skills` makes for itself, so don't compare it with a digest.

## When a skill is removed

Your copy stays and keeps working. It gets no more updates, `skills_current.py` reports it as `retired`, and `npx skills add` can no longer find it. Decide whether you still want it. To delete it, run `npx skills remove <name>`.

Some removed skills have a replacement to install instead:

| Removed | Use |
|---|---|
| `brand-voice-review` | `writing-interface-copy`, `writing-marketing-copy`, and `defining-a-voice` |
| `component-sizing` | `component-sizing-principles` |
| `design-token-naming` | `token-naming-conventions` |
| `skillforge` | The [`skill-smith`](../.claude/agents/skill-smith.md) agent role |

The rest have no public replacement. `docs/skill-versions.json` marks every removed skill `"retired": true`.

A skill may first be marked instead: its description opens with `SUPERSEDED` and names what to use. Switch when you see that, because the skill will be removed later.

## When a repo leaves

A repo can leave the organization that set it up, for example when it is handed to a client. Nothing in it changes on that day. Its skills keep working, and it can still run `skills_current.py` and `npx skills update`, because this catalog is public.

What stops is help from outside. Nobody in the old organization can open an update there, and nobody will tell the new owner that a skill was changed or removed. Keep `skills-lock.json`. It is the record of what the repo was given. A recent `npx skills` also writes down the commit. Where there is none, the `version` in each `SKILL.md` says which revision it is.

## If your tool reads skills itself

Most agents load an installed `SKILL.md` on their own. A tool that puts a skill's text into its own prompt can fetch it from `https://raw.githubusercontent.com/thrillmade/thrill-skills/<commit>/skills/<name>/SKILL.md`. Name a commit, so the text changes only when you decide. Ship a copy inside the tool for when the download fails, and refresh that copy when you change the commit.

## Propose a skill

1. Use the skill in your own repo first, in `.claude/skills/<name>/`, until it stops changing.
2. [Open a proposal](https://github.com/thrillmade/thrill-skills/issues/new/choose) with at least 3 real cases where it helped or would have helped. A maintainer has to approve it before a pull request can land.
3. Open a pull request into `dev`. [AGENTS.md](../AGENTS.md#changing-a-skill-here) says what it must contain and which checks to run.
4. Agree where the skill will be edited from then on. Either this catalog holds the original and your repo installs a copy, or your repo holds the original and sends changes here by pull request. The answer goes in the [placement map](#the-placement-map).

Changes to an existing skill skip steps 1, 2, and 4. A maintainer can say no at any step.

## The placement map

[`docs/placement-map.json`](placement-map.json) has an entry for every skill, and one for every agent role in `.claude/agents/`, named `agents/<name>`. An agent role's entry has no `family` or `owns`.

| Field | What it says |
|---|---|
| `authoring_home` | Where the skill is edited: `catalog` for this repo, `repo-mirrored:<repo>` for another one, or `undecided`. |
| `distribution` | Who gets it: `default-on`, `opt-in`, or `catalog-only`. |
| `subscribers` | The repos known to hold copies. Most lists are empty. |
| `family` and `owns` | Its group and its few words in [`finding-a-catalog-skill`](../skills/finding-a-catalog-skill/SKILL.md). |

Nothing compares the map with what a repo really holds. When they differ, a person corrects one of them, by pull request like any other change.

## By hand today

clud-bug installs 4 of these skills from 1 pinned commit of this repo: `critical-issues-only`, `evidence-based-review`, `respect-existing-conventions`, and `clud-bug-collaboration`. Nothing moves that pin by itself.

After an edit to 1 of the 4 reaches `main` here, open a pull request into clud-bug's `dev` that does both of these:

1. Copies all 4 `skills/<name>/SKILL.md` files to `templates/skills/baseline/<name>.md`.
2. Sets `BASELINE_SKILLS_REF` in `src/cli/skills.ts` to that commit.

The pin moves all 4 at once. If you copy only the one you edited, the other 3 no longer match what the pin fetches.
