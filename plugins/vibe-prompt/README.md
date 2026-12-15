# Vibe Prompt

**Close the prompt loop: audit, eval, grade, remediate.**

Vibe Prompt is a Claude Code plugin that audits the LLM prompts your app ships. It finds every prompt site in your repo, flags structural smells with file and line evidence, and tests prompts against your production model to surface drift.

The default pass is static and read-only. Real vendor calls happen only in `/vibe-prompt:eval`, after you confirm a cost estimate. A bare `/vibe-prompt:remediate` stages fixes and writes nothing to your source.

## Commands

| Command | What it does |
| --- | --- |
| `/vibe-prompt` | State-aware router. Reads cached state and recommends your next move |
| `/vibe-prompt:scan` | Inventories every prompt site, registry and inline. Read-only |
| `/vibe-prompt:audit` | Audits the inventory for the F1 to F14 smells, including model-migration API breakage and retiring model ids. Read-only |
| `/vibe-prompt:eval` | Tests prompts against the production model and an in-session Claude baseline. Cost-gated |
| `/vibe-prompt:grade` | Combines audit and eval scores into per-prompt and app grades, and tracks regressions against a baseline |
| `/vibe-prompt:remediate` | Closes the audit to fix loop. Stages diffs by confidence, with backup and rollback |
| `/vibe-prompt:iterate` | Suggests 3 to 5 prompts your app could add |
| `/vibe-prompt:radar` | Read-only digest of model news for the vendors your app uses |
| `/vibe-prompt:evolve-prompt` | Reads past sessions and proposes changes to the plugin itself. Never auto-applies |

## What is in this folder

- `commands/`: one entry point per command. Each loads its skill.
- `skills/`: the full instructions for each command, plus reference files for smells, scoring, eval, and remediation.
- `schemas/`: JSON schemas for the files the plugin writes, such as inventory, audit, and composer.
- `tests/`: tests for the commands, schemas, and skills.

The commands are Markdown instructions. The only code in this folder is the test suite, and no command runs it.

## What it stores, and where

- `.vibe-prompt/` in your app: scan, audit, eval, grade, iterate, and remediate state, plus `composer.json`.
- `docs/vibe-prompt/` in your app: dated audit, eval, grade, and iterate reports.
- `~/.claude/plugins/data/vibe-prompt/`: append-only session and friction logs, `sessions.jsonl` and `friction.jsonl`.

## What it sends

Three commands can reach outside your machine.

- `/vibe-prompt:eval` calls your app's model vendor. The documented path is Gemini, with a key read from the `VIBE_PROMPT_GEMINI_API_KEY` environment variable. The key is never written to disk or printed. The command shows a cost estimate and waits for your confirmation first. The one exception is `--inject-attacks` with `--auto`, which skips the wait.
- `/vibe-prompt:radar` queries vendor news sources through context7 and web fetch. It makes no model API call.
- `/vibe-prompt:audit` can look up a model id through context7 when the id is not in the plugin's bundled list. Without context7 it uses the bundled list only.

`/vibe-prompt:iterate` uses an in-session subagent and makes no vendor API call. The repository README states that the plugin has no telemetry.

## Install

```text
/plugin marketplace add estevanhernandez-stack-ed/vibe-plugins
/plugin install vibe-prompt@vibe-plugins
```

Then open your app and run `/vibe-prompt:scan`, or run `/vibe-prompt` and follow its recommendation.

## More

- [Repository README](https://github.com/estevanhernandez-stack-ed/Vibe-Prompt/blob/main/README.md): the smell rubric, version notes, and eval setup
- [CHANGELOG](https://github.com/estevanhernandez-stack-ed/Vibe-Prompt/blob/main/CHANGELOG.md): release history
- [Vibe Plugins marketplace](https://github.com/estevanhernandez-stack-ed/vibe-plugins): the rest of the family

Built by [626Labs LLC](https://626labs.dev), Fort Worth, TX. MIT license.
