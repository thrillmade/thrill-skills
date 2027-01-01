---
version: "2.0.1"
digest: "2278b99ecbf2"  # is your copy current? github.com/thrillmade/thrill-skills/blob/main/docs/skill-versions.json
origin: "https://github.com/thrillmade/thrill-skills"
name: clud-bug-collaboration
description: |
  Use in a repository where clud-bug 2.0.0 or later is switched on, whenever you are about to commit a finished piece of work, get it reviewed, push it, open or merge its pull request, or land it. You can tell by a `since` value in `.claude/skills/.clud-bug.json`, or by an AGENTS.md or CLAUDE.md that mentions `clud-bug review` or `clud-bug land`. Also use when `clud-bug land` refuses a pull request, when a hook stops a push or a merge and says to use `clud-bug land`, when a reviewer's answer wasn't saved, or when a person asks to switch clud-bug on. Covers what to run from the commit to the landing, how to send each brief to a `reviewer` agent that didn't build the work, the 1 fix and the 1 look at it, what to do when it refuses, what to file, and what only a person may do.
---

# Landing work where clud-bug is switched on

clud-bug makes sure another agent reviewed a change before it lands. It runs on your machine, inside Claude Code, and reviews nothing itself. It prints briefs, you send them to `reviewer` agents, a hook saves what they answer, and `clud-bug land` merges only when that record holds up.

This skill describes clud-bug 2.0.0 and later. If `clud-bug --version` prints a lower number, or a clud-bug workflow comments on pull requests, don't use these steps: ask a person to [upgrade](https://github.com/thrillmade/clud-bug/blob/main/CHANGELOG.md#upgrading-from-an-older-version).

## When to use

- You finished a piece of work there and are about to commit, review, push, or land it.
- `clud-bug land` refused, or a hook stopped your push or merge.
- A person asks you to switch a repository on.

## When NOT to use

- **You are the `reviewer`.** Your brief has everything, including the format your report must end with.
- **You built the work as a subagent.** Hand it back. Whoever sent you gets it reviewed.
- **The repository isn't switched on.** [orchestrating-agent-delegation](../orchestrating-agent-delegation/SKILL.md) has the review rules that hold anywhere.

## Is it switched on?

Run `clud-bug check`. It says whether the repository is switched on, names the landing branch, where finished work goes, and lists the commits there with no record. Tell a person about any it lists.

If you can't run it, read the settings on the landing branch, usually `dev`:

```bash
git fetch origin
git show origin/dev:.claude/skills/.clud-bug.json
```

It is on when that file has `since`. The copy on your own branch doesn't count.

Switch a repository on only when a person asks. Follow [the first run](https://github.com/thrillmade/clud-bug#a-first-run).

## What has to be in place

- **On the machine:** what the first run lists, an agent named `reviewer`, and [the hooks](https://github.com/thrillmade/clud-bug/blob/main/docs/review-record.md#hooks), in managed settings or the person's own.
- **In the repository:** a GitHub remote named `origin`, a landing branch that isn't `main` or `master`, and the settings file on that branch.

Before the first review, check that this prints `before-command` and `agent-finished`:

```bash
grep -hos 'clud-bug hook [a-z-]*' ~/.claude/settings.json
grep -rhos --include='*.json' 'clud-bug hook [a-z-]*' /etc/claude-code '/Library/Application Support/ClaudeCode'
```

Ask the person to add what's missing. `clud-bug lock` (2.1.0 or later) sets up the hooks. Don't edit their settings yourself.

## From the commit to the landing

1. **Finish first.** Work on a branch cut from the landing branch. Run the project's own checks, and write down why if it keeps [decision files](../logmind/SKILL.md). Then commit. A review covers 1 commit: it misses files you haven't committed, and a later commit needs a look of its own.
2. **Print the briefs:** `clud-bug review HEAD`. You get 1, for Beetle, or 2 when the change is risky, with Wasp looking only at the risk. The settings name risky paths. When the work is risky in a way they don't name, say so: `clud-bug review HEAD --second "saved data"`. `orchestrating-agent-delegation` says which work takes 2.
3. **Send each brief whole, to its own new `reviewer` agent.** Paste it all, from the line that starts `[clud-bug review cb-` to the end of its answer format. Never use an agent that built any of the work, or 1 agent for both briefs.
4. **Fix in 1 pass.** Open the file behind each finding before you believe it. Fix everything you mean to fix, run the checks again, and commit. If nothing blocked and you change nothing, go to step 6. If a blocking finding is wrong, take step 5 without a new commit: the reviewer can answer that it isn't real.
5. **Get 1 look at the fix:** `clud-bug review HEAD --after <review number>`, with the number from the first brief. Send it to the agent that did the first review, or to a new one. If it prints 2 briefs, use 2 agents. Then stop, even if something still blocks: tell the person.
6. **Push the branch and open the pull request** into the landing branch: `gh pr create --base dev --fill`. Without `--base`, GitHub uses the default branch, which is often `main`.
7. **Land it** once every GitHub check has finished: `clud-bug land <pull request number>`. This is a real merge. It squashes unless you add `--merge`. Where the project leaves landing to a person, stop here and give them the command.
8. **File what is left.** `land` ends with the findings that didn't block, under `File these:`. Put each where the project keeps its open work, before you start anything else.

Every change takes this path, a docs fix or a Dependabot update included.

## When `land` refuses

It gives every reason at once, each with a `Next:` command. A commit named there is the one on GitHub, so after a fix put your new commit in its place. These reasons need more than the command:

| Reason | What to do |
|---|---|
| A commit has no review | Take the review or the look it names. A commit that only fixes a failed check needs one too. |
| A reviewer has no answer that counts | The reason is in brackets. If the answer couldn't be read, ask the same agent to send it again in the brief's format. Otherwise send the new briefs to new agents. |
| A part wasn't checked, such as an image | If no agent can read it, `land` can't take it. A person merges it on GitHub. |
| A blocking finding is still open | If it had no look yet, do steps 4 and 5. If it had, a person decides. A refused answer can be listed here too, and a good one doesn't clear it: take the look. |
| The change doesn't say why | Add the decision file, commit, and take the look it names. |
| A reviewed commit isn't on GitHub | Do what `Next:` says, a push or a fix. The other reasons are about the older commit. |

**Don't amend or rebase a reviewed commit:** its review goes with it. To take in the landing branch, merge it. A merge git makes by itself needs no new look. One where you settled a conflict does.

## Leave to a person

- **Letting a blocking finding through.** `--owner` takes the person's own words, and lets through every blocking finding still open, not only the one they mention. Show them each one and let them decide. Never write those words yourself.
- **Merging into `main` or `master`,** and any merge with GitHub's own button. `land` refuses `main`, but the hook doesn't stop a push there, so nothing will catch you.
- **The settings file and the hooks.** Only a person decides to change them or [move the landing branch](https://github.com/thrillmade/clud-bug/blob/main/docs/review-record.md#moving-the-landing-branch).

When the hook stops a command, don't look for another route to the same merge. If it says it can't tell the branch or the folder, write both out without variables.

## What fails without a word

- **A brief you shortened, summarized, or pointed to in a file.** The report reads well, and the answer doesn't count.
- **Missing hooks.** The reviews run and nothing is saved.
- **Another clone.** The record is in the git folder of the clone you ran `review` in. Land from that clone or 1 of its worktrees.

To catch the first 2 early, list the record after each reviewer finishes. A saved answer is named `<brief number>.answer.json`. A `.why.json` file says why an answer didn't count, and stays there after a good one arrives.

```bash
ls "$(git rev-parse --git-common-dir)/clud-bug"
```

Never edit or delete a file there unless clud-bug names it and tells you to.

## Verification

1. Every brief you sent has its `.answer.json`.
2. `land` printed `Merged pull request`, and `git log -1 --notes=clud-bug <merged commit>` shows the record.
3. Every finding under `File these:` is filed.

## Cross-references

- [orchestrating-agent-delegation](../orchestrating-agent-delegation/SKILL.md): how many reviewers, and how to brief and check agents.
- [orchestrating-a-multi-agent-run](../orchestrating-a-multi-agent-run/SKILL.md): a longer run.
- [evidence-based-review](../evidence-based-review/SKILL.md): what a finding has to show.

## Sources

Rule by rule: [references/sources.md](references/sources.md).
