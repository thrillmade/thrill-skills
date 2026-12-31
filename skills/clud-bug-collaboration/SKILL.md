---
version: "2.0.0"
digest: "97da0c122b17"  # is your copy current? github.com/thrillmade/thrill-skills/blob/main/docs/skill-versions.json
origin: "https://github.com/thrillmade/thrill-skills"
name: clud-bug-collaboration
description: |
  Use in a repository where clud-bug 2.0.0 or later is switched on, whenever you are about to commit a finished piece of work, get it reviewed, push it, open or merge its pull request, or land it. You can tell by a `since` value in `.claude/skills/.clud-bug.json`, or by an AGENTS.md or CLAUDE.md that mentions `clud-bug review` or `clud-bug land`. Also use when `clud-bug land` refuses a pull request, when a hook stops a push or a merge and says to use `clud-bug land`, when a reviewer's answer wasn't saved, or when a person asks to switch clud-bug on. Covers what to run from the commit to the landing, how to send each brief to a `reviewer` agent that didn't build the work, the 1 fix and the 1 look at it, what to do about each refusal, what to file, and what only a person may do.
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

Run `clud-bug check`. It names the landing branch, the one that finished work goes to, and lists the commits there with no record. If the repository isn't switched on, it says so. Tell a person about any commit it lists.

If you can't run it, read the settings on the landing branch, usually `dev`:

```bash
git fetch origin
git show origin/dev:.claude/skills/.clud-bug.json
```

It is on when that file has a `since` value. The copy on your own branch doesn't count, and a file left by an older version has no `since`.

Switch a repository on only when a person asks. Follow [the first run](https://github.com/thrillmade/clud-bug#a-first-run).

## What has to be in place

- **On the machine:** the tools [the first run](https://github.com/thrillmade/clud-bug#a-first-run) lists, an agent named `reviewer`, and [the hooks](https://github.com/thrillmade/clud-bug/blob/main/docs/review-record.md#hooks) in the person's own Claude settings.
- **In the repository:** a GitHub remote named `origin`, a landing branch that isn't `main` or `master`, and the settings file on that branch.

Check the hooks before the first review. This prints both names, `before-command` and `agent-finished`:

```bash
grep -o 'clud-bug hook [a-z-]*' ~/.claude/settings.json
```

If something is missing, ask the person to add it. Don't edit their settings yourself.

## From the commit to the landing

1. **Finish first.** Work on a branch cut from the landing branch. Run the project's own checks, and write down why if it keeps [decision files](../logmind/SKILL.md). Then commit. A review covers 1 commit: it misses files you haven't committed, and a later commit needs a look of its own.
2. **Print the briefs:** `clud-bug review HEAD`. You get 1, for Beetle, or 2 when the change is risky, with Wasp looking only at the risk. The settings name risky paths. When the work is risky in a way they don't name, say so: `clud-bug review HEAD --second "saved data"`. [orchestrating-agent-delegation](../orchestrating-agent-delegation/SKILL.md) says which work takes 2.
3. **Send each brief whole, to its own new `reviewer` agent.** Paste the text into the message, from the line that starts `[clud-bug review cb-` to the last line of its answer format. Never use an agent that built any of the work, or 1 agent for both briefs.
4. **Fix in 1 pass.** Open the file behind each finding before you believe it. Fix everything you mean to fix, run the checks again, and commit. If you change nothing, go to step 6.
5. **Get 1 look at the fix:** `clud-bug review HEAD --after <review number>`, with the number from the first brief. Send it to the agent that did the first review, or to a new one. If it prints 2 briefs, use 2 agents. Then stop. If something that blocks is still open, don't start another round: tell the person.
6. **Push the branch and open the pull request** into the landing branch: `gh pr create --base dev --fill`. Without `--base`, GitHub uses the default branch, which is often `main`.
7. **Land it** once every GitHub check has finished: `clud-bug land <pull request number>`. This is a real merge. It squashes unless you add `--merge`. Where the project leaves landing to a person, stop here and give them the command.
8. **File what is left.** `land` ends with the findings that didn't block, under `File these:`. Put each one wherever the project keeps its open work, before you start anything else.

Every change takes this path, a docs fix or a Dependabot update included.

## When `land` refuses

It gives every reason at once, each with a `Next:` command to run. A commit named there is the one on GitHub, so after a fix put your new commit in its place.

| Reason | What to do |
|---|---|
| A commit has no review | Take the review or the look it names. A commit that only fixes a failed check needs one too. |
| A reviewer has no answer that counts | The reason is in brackets. If the answer couldn't be read, ask the same agent to send it again in the brief's format. Otherwise send the new briefs to new agents. |
| A part wasn't checked, such as an image | If no agent can read it, `land` can't take it. A person merges it on GitHub. |
| A blocking finding is still open | If it had no fix yet, do steps 4 and 5. If it had, a person decides. |
| The change doesn't say why | Add the decision file, commit, and take the look it names. |
| A GitHub check failed | Read the failing step and fix it. |
| A reviewed commit isn't on GitHub | Push it and run `land` again. The other reasons are about the older commit. |

**Don't amend or rebase a reviewed commit:** its review goes with it. To take in the landing branch, merge it. A merge git makes by itself needs no new look. One where you settled a conflict does.

## Leave to a person

- **Letting a blocking finding through.** `--owner` takes the person's own words about that finding. Show them the finding and let them decide. Never write those words yourself.
- **Merging into `main` or `master`,** and any merge with GitHub's own button. `land` refuses `main`, but the hook doesn't stop a push there, so nothing will catch you.
- **The settings file.** Don't change it to get past a refusal. [Moving the landing branch](https://github.com/thrillmade/clud-bug/blob/main/docs/review-record.md#moving-the-landing-branch) is a person's job too.

When the hook stops a command, don't look for another route to the same merge. If it says it can't tell the branch or the folder, write both out without variables.

## What fails without a word

- **A brief you shortened, summarized, or pointed to in a file.** The agent reviews, the report reads well, and the answer doesn't count.
- **Missing hooks.** The reviews run and nothing is saved.
- **Another clone.** The record is in the git folder of the clone you ran `review` in. Land from that clone or 1 of its worktrees.

To catch the first 2 early, list the record after each reviewer finishes. A saved answer is named `<brief number>.answer.json`. A `.why.json` file says why an answer didn't count, and stays there after a good one arrives.

```bash
ls "$(git rev-parse --git-common-dir)/clud-bug"
```

Never edit or delete a file there, unless clud-bug names that file and tells you to.

## Verification

1. Every brief you sent has its `.answer.json`.
2. `land` printed `Merged pull request`, and `git log -1 --notes=clud-bug <merged commit>` shows the record.
3. Every finding under `File these:` is filed.

## Cross-references

- [orchestrating-agent-delegation](../orchestrating-agent-delegation/SKILL.md): how many reviewers, and how to brief and check agents.
- [orchestrating-a-multi-agent-run](../orchestrating-a-multi-agent-run/SKILL.md): where this fits in a longer run.
- [evidence-based-review](../evidence-based-review/SKILL.md): what a finding has to show.
- [logmind](../logmind/SKILL.md): writing the decision.

## Sources

Rule by rule: [references/sources.md](references/sources.md).
