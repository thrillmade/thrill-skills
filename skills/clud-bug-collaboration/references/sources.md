# Sources: clud-bug-collaboration

Why [clud-bug-collaboration](../SKILL.md) holds what it holds: the research trail for maintainers. The skill states each rule as the catalog's own opinion; this file records where each came from. Everything was read, and the commands were run, against clud-bug 2.0.0 in December 2026. `clud-bug lock` and managed settings were read against 2.1.0 in January 2027.

When a new clud-bug is released, check the skill against these again: the program first, then its docs. The skill copies no version number but 2.0.0 and, for `lock`, 2.1.0, no size, and no list of risks, so that a change there has fewer places to go stale.

## From the program

`clud-bug --help` and the code of the published package. Each of these is what the program does, not advice.

- **Switched on:** `check` stops with "this repository is not switched on" unless the landing branch's own settings hold `since`. A branch other than `dev` also has to name itself there, in `lands`. A file from an older version has no `since`.
- **The brief has to be whole:** the hook compares the message with the saved brief, from the line with the review number to the end of the brief. It also refuses 2 briefs in 1 message, an agent that was already doing something else, and an agent that wrote in the repository.
- **Answers:** saved as `<number>.answer.json` in the `clud-bug` folder of the repository's common git folder, which every worktree of a clone shares. `<number>.why.json` holds why the latest one was refused. The hook itself prints nothing.
- **`land`:** judges the commit GitHub has, prints every reason with a `Next:` command, lets every open blocking finding through when given `--owner`, squashes unless told `--merge`, and prints what didn't block under `File these:`.
- **`main` and `master`:** `land` refuses both. The hook leaves out both when it looks for landing branches, so it lets a push to them through.

## From clud-bug's docs

- [The review record](https://github.com/thrillmade/clud-bug/blob/v2.0.0/docs/review-record.md) of 2.0.0: who may review, what a second look covers, what amending and rebasing drop, what `--owner` lets through, a part nobody could read, moving the landing branch, and the hooks.
- [Hooks](https://github.com/thrillmade/clud-bug/blob/v2.1.0/docs/review-record.md#hooks) in the review record of 2.1.0: where `lock` puts the hooks on each system, and who can undo it. `clud-bug check` doesn't look at the hooks, so the skill reads the files. It takes only `.json` files in the managed folders, as Claude Code does.
- [The README](https://github.com/thrillmade/clud-bug/tree/v2.0.0#a-first-run) of 2.0.0: what the machine and the repository need.
- [The changelog](https://github.com/thrillmade/clud-bug/blob/main/CHANGELOG.md#upgrading-from-an-older-version): what 2.0.0 took out, and the upgrade.

## House rulings

These are this catalog's, and clud-bug doesn't enforce them:

- 1 fix pass and 1 look, then stop. clud-bug would print another look. [orchestrating-agent-delegation](../../orchestrating-agent-delegation/SKILL.md) owns the ruling, and which work takes 2 reviewers.
- Open the file before you believe a finding.
- A person adds the hooks, changes the settings, and gives the words for `--owner`. clud-bug can't tell a person's words from an agent's, so the skill has to say it.
- File the findings that didn't block before you start anything else. The record is git notes, which stay on that machine unless someone pushes them.

## Left out on purpose

Every byte budget, model name, and comment format of the versions before 2.0.0. Nothing in 2.0.0 uses them, and a hand-copied budget had already gone stale once (#273).
