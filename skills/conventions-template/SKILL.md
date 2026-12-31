---
version: "1.0.2"
digest: "cccdad82517d"  # is your copy current? github.com/thrillmade/thrill-skills/blob/main/docs/skill-versions.json
origin: "https://github.com/thrillmade/thrill-skills"
name: conventions-template
description: Template for a "review like me" skill - captures one maintainer's review conventions (formatting, what to flag, what to ignore). Copy it, fill it in, and rewrite this description before you install it. Never install it blank.
kind: rule
applies_to:
  author: _REPLACE_ME_
---

# Conventions: <YOUR NAME>

This skill captures how I review pull requests when they're opened by
me. An agent loads it by its `description:`, as it loads any skill. Other PRs
go through the org defaults without my personal preferences applied.

## How to use this template

1. **Rename the directory**: `.claude/skills/conventions-<your-gh-login>/SKILL.md`
2. **Rewrite `description:`** so it names your GitHub login: "Use when reviewing
   a pull request opened by <your-gh-login>." Set `name:` to match the
   directory, and delete the `applies_to:` and `author:` lines. Nothing reads
   them: clud-bug stopped as of 2.0.0.
3. **Fill in the sections below** with YOUR actual preferences
4. **Commit it only when it is complete.** Nothing holds a blank copy back: an
   agent can load it as if it were your real preferences.

clud-bug hands its reviewers no skills. For the reviews it asks for, put these
preferences in your `reviewer` agent's own file too.

A reviewer still applies the org-wide review-discipline skills
(`critical-issues-only`, `evidence-based-review`, etc.) on top — your
conventions skill LAYERS on, not replaces.

## What I always flag

Replace this section with what YOU want a reviewer to flag on YOUR PRs.
Examples:

- Functions over ~50 lines — split or justify
- Missing error handling on async/await
- New dependencies without a one-line "why" in the PR description
- Magic numbers without a named constant
- `any` type in TypeScript (use `unknown` + narrow)

## What I always ignore

What a reviewer should NOT flag on your PRs (overrides any default
behavior that bothers you). Examples:

- Formatting nits — Prettier handles those
- JSDoc requirements — I don't use JSDoc, don't ask for it
- Test coverage on trivial internal helpers
- "Consider using a more functional approach" suggestions

## Structural preferences

Higher-level patterns a reviewer should respect. Examples:

- Prefer pure functions over class hierarchies
- Co-locate tests with source (NOT `__tests__/` dirs)
- One concept per file; files <300 LOC
- Comments explain WHY, not WHAT (skip comments that restate the code)

## How I want findings formatted

Structural rules for how a reviewer composes findings on your PRs.
(Tone — the prose register a reviewer uses when writing — belongs in
a separate `voice-<your-gh-login>` skill, not here.) Examples:

- Always cite the specific line + quote the offending snippet
- Always include a concrete suggested fix, not just "consider X"
- Never bundle multiple unrelated issues into one finding
- One finding per file region; merge near-identical findings
