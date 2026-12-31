# thrill-skills

A free collection of skills for AI coding agents, such as Claude Code, Cursor, and Codex. A skill is a short set of instructions your agent loads when a task calls for it, such as checking color contrast or reviewing a pull request.

## Install

### In your project: `npx skills`

This one is for anyone. It needs [Node.js](https://nodejs.org). Run it in your project's folder:

```bash
npx skills add https://github.com/thrillmade/thrill-skills
```

You get a list and pick the skills you want. If an AI agent runs the command, there is no list, and it installs all of them.

- **1 skill:** add its name, as in `npx skills add https://github.com/thrillmade/thrill-skills --skill type-scale`.
- **1 group:** copy the group's command from [Skills](#skills).
- **Later:** `npx skills update` brings the ones you have up to date.

### On your whole computer: `bin/thrill`

This one is for the people who maintain this repo. It keeps every skill, and the [agent roles](.claude/agents), equal to `main` in `~/.claude`:

```bash
git clone https://github.com/thrillmade/thrill-skills ~/.local/share/thrill/thrill-skills
cd ~/.local/share/thrill/thrill-skills
bin/thrill update    # install, update, and remove what has been retired
bin/thrill status    # show what differs, and install nothing
```

Clone it to that folder and run it from there. `update` keeps that copy of the command up to date, and no other.

It also reads a private source. Without access to that source, `update` still installs and updates everything public, but it never removes a retired skill, and every run ends with "Could not check or finish everything."

It leaves alone any file you wrote or edited. It stops without changing anything if `npx skills` already manages these skills for your whole computer. It needs git, Python 3.9 or later, and macOS or Linux.

## Skills

There are 4 groups. Run a group's command in your project's folder to install just that group.

### Design

Start from 1 of these 4. Each one tells your agent which of the others to load.

| Your work | Start from | What it does |
|---|---|---|
| Making a page or screen | [`composing-a-screen`](skills/composing-a-screen/SKILL.md) | Decides what matters most, what goes together, and what waits behind a click, before any styling. |
| Building a design system | [`designing-a-design-system`](skills/designing-a-design-system/SKILL.md) | Takes you through naming, color, type, spacing, sizing, and releases, in order. |
| Using a design system | [`consuming-a-design-system`](skills/consuming-a-design-system/SKILL.md) | Covers installing tokens, theming, upgrading, and when to extend or fork. |
| Reviewing design work | [`reviewing-design-work`](skills/reviewing-design-work/SKILL.md) | Checks the code, then the rendered page, then the overall quality and the copy. |

```bash
npx skills add https://github.com/thrillmade/thrill-skills --skill \
  apca-contrast chroma-harmonization component-sizing-principles \
  composing-a-screen consuming-a-design-system design-system-consistency \
  designing-a-design-system designing-elite-ui dtcg-format \
  empirical-design-principles frontend-a11y ios-safari-surfaces \
  line-height-grid motion-continuity oklch-color-space \
  palette-relationships reviewing-design-work semver-design-tokens \
  spacing-system token-naming-conventions type-scale usability-heuristics \
  visual-polish wcag-contrast web-interface-guidelines-review
```

| Skill | What it does |
|---|---|
| [`apca-contrast`](skills/apca-contrast/SKILL.md) | Sets contrast targets for text and surface colors, using the APCA contrast model. |
| [`chroma-harmonization`](skills/chroma-harmonization/SKILL.md) | Makes every hue in a palette look equally saturated at each step. |
| [`component-sizing-principles`](skills/component-sizing-principles/SKILL.md) | Sets heights and icon sizes for buttons, inputs, and chips, with a 24 px floor for anything interactive. |
| [`design-system-consistency`](skills/design-system-consistency/SKILL.md) | Finds where a rendered page drifts from its own tokens, scales, and components. |
| [`designing-elite-ui`](skills/designing-elite-ui/SKILL.md) | Describes the visual quality to design to and to review against. |
| [`dtcg-format`](skills/dtcg-format/SKILL.md) | Writes and checks design token files in the W3C Design Tokens (DTCG) format. |
| [`empirical-design-principles`](skills/empirical-design-principles/SKILL.md) | Checks a principle such as Fitts's Law or "7 items max" against the research before you rely on it. |
| [`frontend-a11y`](skills/frontend-a11y/SKILL.md) | Checks accessibility on the rendered page: contrast, focus, tap targets, and motion. |
| [`ios-safari-surfaces`](skills/ios-safari-surfaces/SKILL.md) | Fixes iPhone Safari problems that desktop testing misses, such as bar colors, scroll locks, and first-screen height. |
| [`line-height-grid`](skills/line-height-grid/SKILL.md) | Works out a line height that lands on your spacing grid, for any font size. |
| [`motion-continuity`](skills/motion-continuity/SKILL.md) | Builds transitions between 2 states of the same thing, with no cuts, jumps, or stutter. |
| [`oklch-color-space`](skills/oklch-color-space/SKILL.md) | Picks colors in OKLCH, and generates them from a contrast target. |
| [`palette-relationships`](skills/palette-relationships/SKILL.md) | Builds a palette around 1 starting hue, such as analogous or triadic. |
| [`semver-design-tokens`](skills/semver-design-tokens/SKILL.md) | Works out a token release's version number from what changed. |
| [`spacing-system`](skills/spacing-system/SKILL.md) | Builds a spacing scale from 2 base units, for padding, gaps, heights, and corners. |
| [`token-naming-conventions`](skills/token-naming-conventions/SKILL.md) | Names design tokens so the first part of the name says what kind of token it is. |
| [`type-scale`](skills/type-scale/SKILL.md) | Builds a set of font sizes from 1 ratio, rounded to whole pixels. |
| [`usability-heuristics`](skills/usability-heuristics/SKILL.md) | Says what Nielsen, Norman, and Shneiderman wrote, before you cite them in a review. |
| [`visual-polish`](skills/visual-polish/SKILL.md) | Finds small flaws on a rendered page, such as misalignment, blurry lines, uneven spacing, and missing states. |
| [`wcag-contrast`](skills/wcag-contrast/SKILL.md) | Checks color pairs against the WCAG 2.2 AA contrast rules. |
| [`web-interface-guidelines-review`](skills/web-interface-guidelines-review/SKILL.md) | Reviews UI code against published interface guidelines, plus tokens, contrast, and focus. |

### Review

For reviewing code, tests, and docs, and for checking your own claims before you make them.

```bash
npx skills add https://github.com/thrillmade/thrill-skills --skill \
  api-contract-enforcement critical-issues-only documentation-audit \
  evidence-based-review guarding-a-regression pii-and-compliance \
  proving-an-absence respect-existing-conventions \
  retiring-a-superseded-decision technical-writing test-discipline
```

| Skill | What it does |
|---|---|
| [`api-contract-enforcement`](skills/api-contract-enforcement/SKILL.md) | Flags a public API change that ships with no new version or migration notes. |
| [`critical-issues-only`](skills/critical-issues-only/SKILL.md) | Keeps a review to bugs, security, performance, and missing tests. |
| [`documentation-audit`](skills/documentation-audit/SKILL.md) | Checks every claim in a roadmap, spec, or set of docs against the code, then corrects only what was confirmed. |
| [`evidence-based-review`](skills/evidence-based-review/SKILL.md) | Makes every review comment quote the code or show how to reproduce the bug, and name what goes wrong. |
| [`guarding-a-regression`](skills/guarding-a-regression/SKILL.md) | Makes sure a new test, lint rule, or CI check fails when the bug comes back. |
| [`pii-and-compliance`](skills/pii-and-compliance/SKILL.md) | Catches personal data and secrets on their way into logs, analytics, and outside services. |
| [`proving-an-absence`](skills/proving-an-absence/SKILL.md) | Tests your search before you report that something is missing. |
| [`respect-existing-conventions`](skills/respect-existing-conventions/SKILL.md) | Stops a review from suggesting changes that fight the codebase's own patterns. |
| [`retiring-a-superseded-decision`](skills/retiring-a-superseded-decision/SKILL.md) | Finds every place that still states the old value after a decision changes. |
| [`technical-writing`](skills/technical-writing/SKILL.md) | Catches a new setting, command-line flag, export, or endpoint that ships with no docs. |
| [`test-discipline`](skills/test-discipline/SKILL.md) | Flags test changes that weaken a suite, such as deleted tests, heavy mocking, and skips left behind. |
| [`conventions-template`](skills/conventions-template/SKILL.md) | **A template, so the command leaves it out.** Records how you like your own pull requests reviewed. [Copy it and fill it in](#the-2-templates). |

### Agents

For running several agents, keeping long sessions going, and looking after a set of skills. For a run with several agents, start from `orchestrating-a-multi-agent-run`.

```bash
npx skills add https://github.com/thrillmade/thrill-skills --skill \
  curating-a-skill-catalog finding-a-catalog-skill \
  orchestrating-a-multi-agent-run orchestrating-agent-delegation \
  orchestrating-elite-agent-qa session-heartbeat \
  skill-frontmatter-quality unattended-operation
```

| Skill | What it does |
|---|---|
| [`orchestrating-a-multi-agent-run`](skills/orchestrating-a-multi-agent-run/SKILL.md) | Points to the right skill for each part of a run: handing out work, checking it, recording it, and keeping it going. |
| [`orchestrating-agent-delegation`](skills/orchestrating-agent-delegation/SKILL.md) | Covers how to split a job, brief a subagent, choose its model, estimate the cost, and check what comes back. |
| [`orchestrating-elite-agent-qa`](skills/orchestrating-elite-agent-qa/SKILL.md) | Sets the checks a page or screen built by agents must pass before it lands, and what an audit of a whole codebase covers. |
| [`session-heartbeat`](skills/session-heartbeat/SKILL.md) | Keeps a long session going through usage limits, resumes, and pauses. |
| [`unattended-operation`](skills/unattended-operation/SKILL.md) | Sets what an agent may do while you are away, and what it reports when you return. |
| [`finding-a-catalog-skill`](skills/finding-a-catalog-skill/SKILL.md) | Lists every skill here, so your agent can look before it writes a rule of its own. |
| [`curating-a-skill-catalog`](skills/curating-a-skill-catalog/SKILL.md) | Judges whether a skill should stay, change, or go, and what evidence that takes. |
| [`skill-frontmatter-quality`](skills/skill-frontmatter-quality/SKILL.md) | Reviews a skill's description, so an agent loads it at the right moment. |

### Writing

For the words people read in your product and on your site.

```bash
npx skills add https://github.com/thrillmade/thrill-skills --skill \
  defining-a-voice writing-interface-copy writing-marketing-copy
```

| Skill | What it does |
|---|---|
| [`defining-a-voice`](skills/defining-a-voice/SKILL.md) | Covers what a brand's voice guide needs, where to keep it, and what wins when voice and clarity disagree. |
| [`writing-interface-copy`](skills/writing-interface-copy/SKILL.md) | Writes and reviews buttons, labels, status text, empty states, and error messages. |
| [`writing-marketing-copy`](skills/writing-marketing-copy/SKILL.md) | Writes and reviews landing pages, case studies, headlines, and decks. |
| [`voice-template`](skills/voice-template/SKILL.md) | **A template, so the command leaves it out.** The blank voice guide for 1 brand. [Copy it and fill it in](#the-2-templates). |

### The 2 templates

Copy `conventions-template` or `voice-template` and fill it in. Don't install it as is: an agent such as Claude Code can load a blank one as if it were your real guide. Copy its `SKILL.md` into a new folder in your project's `.claude/skills/`, and follow the steps at the top of the file.

### Only with a tool

These 3 help only if you already use the tool. Each tool has its own repo, and logmind is being rebuilt.

| Skill | What it does |
|---|---|
| [`logmind`](skills/logmind/SKILL.md) | Tells agents when and how to record a decision with [logmind](https://github.com/thrillmade/logmind). |
| [`clud-bug-collaboration`](skills/clud-bug-collaboration/SKILL.md) | Tells agents how to get work reviewed and landed with [clud-bug](https://github.com/thrillmade/clud-bug) 2.0.0 or later. |
| [`token-frugal-tooling`](skills/token-frugal-tooling/SKILL.md) | Says why logmind's generated files look cut short, and how to see all of them. |

## More

- [Keeping copies in your repo](docs/integrating-with-agent-skills.md): check that they are current, see what a removed skill means for you, and propose a new one.
- [AGENTS.md](AGENTS.md): how to change this repo, and what its checks look for.

[MIT license](LICENSE). Published by [thrillmot](https://thrillmot.com).
