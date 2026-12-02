<p align="center">
  <img src="assets/brand/icon.svg" width="120" alt="vibe-prompt mark">
  <img alt="Vibe Prompt — close the prompt loop: audit, eval, grade, remediate" src="https://626labs.dev/assets/brand/plugins/vibe-prompt-banner-1500x500.png" />
</p>

# Vibe-Prompt

Audit, organize, and classify the LLM prompts shipped in your app.

Vibe-Prompt is the prompt-audit and behavioral-testing layer for vibe-coded apps that ship LLM features. Point it at your repo and it inventories every prompt site (registry-tracked and inline), names the structural smells, recommends a reorg, and can run your prompts against the production model to surface semantic drift. Read-only static pass by default; real vendor calls only on `:eval` with explicit cost confirmation.

## Install

[Stable channel via the vibe-plugins marketplace]
[Canary channel: this repo directly]

## What it does

- `/vibe-prompt:scan` — inventory pass. Finds every prompt site in your app (registry + inline). Detects template-literal `${var}`, string-concat, and JSX-attr interpolations alongside `{{handlebars}}`. Classifies each templated var by origin (user-controlled vs system-injected) so injection grading targets the right vars.
- `/vibe-prompt:audit` — structural pass. Flags 14 smell categories (F1–F14, plus the F6 suspect-model and retiring-model sub-findings) with file:line evidence. Produces per-prompt scores across 5 dimensions (schema tightness, persona consistency, instruction clarity, token efficiency, injection resistance). F9 checks date-grounding; F10-F12 grade prompt-injection vulnerability and filter out system-injected vars before firing; F12 detection is now API-parameter-aware (deterministic when composer.json layers have `apiParameter` populated); F13 flags prompts that use structural cues without declaring their output format; F14 flags Anthropic call sites that break on Claude Opus 5.5 / Fable 5.1 / Sonnet 5.5; F6-retiring-model flags retired and soon-retiring model ids.
- `/vibe-prompt:eval` — behavioral pass. Runs prompts against the prod model + an in-session Claude baseline. Surfaces semantic drift via mechanical comparator (including value-type-drift check) + LLM-judge with SWRS calibration, Long CoT reasoning, Swap-and-Discard position-bias mitigation, and verbosity penalty. Per-dimension scores on eval output. Cost-gated; always confirms before spending. Accepts `--inject-attacks` flag to run 6 canonical injection patterns against each prompt with a user-input var — judges whether the model honored the attack or held its role. Handoff to `/vibe-sec:audit` recommended when attacks succeed.
- `/vibe-prompt:grade` — synthesis pass. Reads audit + latest eval scores and computes per-prompt + app composite grades via weighted average. Tracks each prompt's best-ever score as the monotonic baseline — improvements advance it, regressions flag without resetting. Surfaces composite trends and flagged regressions in one dashboard.
- `/vibe-prompt:iterate` — discovery pass. Reads your inventory + audit findings + app domain (detected from CLAUDE.md → vibe-tool artifacts → package metadata → brief interview), dispatches one creative-divergent LLM call (~$0.02), and returns 3-5 prompts your app could add — each with a handoff hint to `/vibe-cartographer:scope` or `/vibe-iterate:feature-add`.
- `/vibe-prompt:remediate` — fix pass. Closes the audit → fix loop. Reads latest audit + composer.json, groups findings by fix category (A composer-level additions, B contradiction removal split into banned-phrase-removal + voice-frame-rewrite sub-categories, C defense addition), scores each proposed diff on a 5-dimension confidence rubric, and routes: stage to `.vibe-prompt/remediate/pending/` (≥0.70), inline-only (<0.70). A bare run writes nothing to source; `--auto-apply` writes diffs at ≥0.90 confidence and nothing below, with backup. Voice-frame rewrites stage by default (voice-drift risk); `--apply-voice-frame-fixes` opts in to normal routing. F12 critical findings emit a cross-plugin handoff banner to `/vibe-sec:audit` rather than auto-proposing — composition-order is upstream of the prompt. Opt-in `--auto-handoff-vibe-sec` invokes `/vibe-sec:audit` automatically when F12 critical fires (falls back to banner if vibe-sec isn't installed).
- `/vibe-prompt:radar` — model-news pass. Checks for new model releases, deprecations, and pricing changes from your vendors. Zero LLM cost; reads vendor changelogs and docs.
- `/vibe-prompt` (bare) — state-aware router; reads inventory + audit + eval + grade + iterate + radar state plus pending remediation files and recommends the next move.
- `/vibe-prompt:evolve-prompt` — L3 self-evolution. Reads session + friction logs across all seven commands and proposes improvements to the plugin itself. Never auto-applies.

## What's new in v0.8

**v0.8.1 (2026-09-30), Sonnet 5.5 era refresh.** Claude Sonnet 5.5 (`claude-sonnet-5-5`) joins F14's resolved set. On Sonnet 5.5 the thinking-off fix is `between_tools` (itself rejected at `xhigh` / `max`), not `adaptive`. `known-models.md` refreshed: Sonnet 5.5 current, Sonnet 5 legacy, Sonnet 4.5 deprecated with retirement scheduled 2026-11-30 (replacement `claude-sonnet-5-5`). Additive, no schema changes.

"Opus 5.5 era readiness." Two static findings for the ways a model change breaks a working app without touching a single prompt. No breaking changes: every v0.7 artifact validates against v0.8 schemas.

**F14: Model-migration API breakage.** Claude Opus 5.5, Claude Fable 5.1, and Claude Sonnet 5.5 reject disabled or manual-budget thinking and forced `tool_choice` with a 400, Opus 5.5 and Sonnet 5.5 reject the `computer_20251124` tool on the Claude API, and responses can now open with a `thinking` block, so a `response.content[0].text` read returns an empty string with no error. F14 reads each Anthropic Messages call site in your inventory's files and fires one of four sub-cases: `F14-thinking-param`, `F14-forced-tool-choice`, `F14-legacy-computer-tool`, `F14-positional-content-read`. High when the call's model is a 5.5-era id or can't be resolved statically, medium (latent) when pinned to an older model. MCP tool results and other vendors' responses never fire. Fix path: the [Opus 5.5 migration guide](https://platform.claude.com/docs/en/models/opus-5-5/migration-guide) or [Sonnet 5.5 migration guide](https://platform.claude.com/docs/en/models/sonnet-5-5/migration-guide), or `/claude-api migrate`. Suppress per hit via `audit.f14.exceptions`.

**F6-retiring-model.** The bundled model list now carries the vendors' retirement schedules. A referenced model id that's already retired fires high; one retiring within 60 days fires medium, with the date and days remaining in evidence.

**Model list refresh.** `known-models.md` rebuilt against the Anthropic and Google docs on 2026-09-22 (Anthropic lists re-fetched 2026-09-30 for Sonnet 5.5): the 5.x Claude lineup and Bedrock ids in, two never-published Claude ids out, and the three Gemini ids the v0.7.1 round-trip falsely flagged now recognized.

**Plus:** the `:eval` judge and baseline dispatches are tagged `instrument (calibrated)` consistently (GitHub #1), and evaluator self-ID reads the model from the session instead of a stale hardcoded default.

## What's new in v0.7

Six additive capabilities in the "generalization completeness" theme. Closes the four structural gaps that surfaced when v0.6 was probed against multi-composer, multi-call-site, shared-package, and monorepo app shapes (626Labs, WeSeeYouAtTheMovies, Quiz Show). No breaking changes — v0.6 composer.json / inventory.json / audit.json / grade-result.json continue to validate against v0.7 schemas via additive shims.

**`composers[]` array + four kinds.** v0.6 modeled one composer per app. v0.7 introduces a top-level `composers[]` array on composer.json with a `kind` enum: `single-composer` (Celestia3 `src/lib/gemini.ts`), `multi-composer` (626Labs `galaxyCore.ts` + `ChatController.ts`), `multi-call-site` (WeSeeYou — no canonical composer file; SDK calls scattered across N files inline; grouped by SDK + persona heuristic), and `shared-package` (Quiz Show `packages/ai/src/gemini/GeminiService.ts` referenced by multiple workspaces). `compositionShape` enum at the top level (`single` | `multi`) drives downstream branching. Each composer entry carries its own `layers[]`, `globalConfidence`, `regenerationSource`, and `apiParameterCompleteness`. Backward compat: v0.6 composer.json with top-level `layers[]` auto-promotes to `composers[0]` with `kind: "single-composer"`.

**Workspace-awareness (npm-workspaces + nested-projects).** v0.6 walked the whole tree as a single inventory. v0.7's `:scan` detects four `workspaceKind` values (`single-workspace`, `npm-workspaces` via `workspaces` declaration, `nested-projects` via discovered nested package.json files, `unknown`). For monorepo kinds, `:scan` emits one per-workspace `inventory-<name>.json` plus a top-level `inventory.json` cross-referencing each workspace. Auto-detects exclude candidates matching `vibe-*/`, `*-main/`, `_ARCHIVE_*/` and friction-logs a recommendation when not in `config.scan.excludes`. `inventory.json` gains `workspaceKind`, `workspaces[]`, and `scanExcludes[]` fields (all optional; v0.6 inventories without them remain valid).

**Category D migration templates (D-1 / D-2 / D-3).** v0.6's `:remediate` covered Category A (composer additions), B (contradiction removal), and C (defense addition). v0.7 adds three migration templates that close F1 / F4 / F6 / F7 with generated diffs:
- **D-1 inline-to-registry** — F1 finding on inline systemInstruction at call site → generates registry entry + call-site replacement + import injection. Confidence 0.85. Stages by default; `--apply-inline-to-registry` opts in to auto-write at ≥0.90 under `--auto-apply`.
- **D-2 typed-renderer** — F4 finding on registry-with-no-typed-renderer (raw `{{var}}` interpolation) → adds `requiredVars: string[]` per entry + `renderPrompt(id, vars)` helper that throws on missing var + call-site updates. Confidence 0.75. Stages by default; `--apply-typed-renderer` opts in.
- **D-3 model-consolidation** — F6 finding with multiple hardcoded model IDs across files → generates `src/config/ai.ts` with `DEFAULT_MODEL` export + per-site replacement. Confidence 0.88. Stages by default; `--apply-model-consolidation` plus `--auto-apply` writes at ≥0.88.

For monorepo apps, D-3 emits per-workspace config files when model IDs differ across workspaces.

**F12 severity-decoupling.** v0.6's F12 degraded severity from critical to high when composer-multiplicity was detected — conflating "multiple composers exist" with "this composer's detection is ambiguous." v0.7 decouples the two: F12 severity now degrades ONLY when `apiParameter` confidence is low on a layer, never because of composer multiplicity. Multi-composer apps with high apiParameter confidence keep critical severity per composer. The composer-multiplicity signal moves to `findings[].metadata.composerMultiplicityFlag` for context.

**F6 suspect-model sub-finding.** Revives the F6 "model id not in known list" sub-case (was deferred in v0.4). Fires when a prompt references a model ID not in the bundled `known-models.md` list (e.g., `gemini-3.1-pro` in Quiz Show). Severity medium. Confidence high when context7 vendor lookup confirms not-in-published-list; medium when bundled-list-only. Suppressible via `config.audit.f6.modelIdExceptions`.

**F1 registry-kind awareness.** Eliminates a 626Labs false-positive class. `:scan` now classifies each registry as `prompt-content`, `model-routing`, `task-mapping`, or `hybrid`. F1 (inline-prompt registry bypass) fires only when a `prompt-content` or `hybrid` registry exists — model-routing registries (e.g., 626Labs `config/modelRegistry.ts`) no longer trigger false F1 findings. F1b still fires when no prompt-content registry is detected at all.

**Plus:** F12 absent-system-instruction sub-case (WeSeeYou badge-icon-generator pattern); F10+F11(+F12-high) consolidated-diff routing in `:remediate` (one Category C diff closes multiple findings on same call site); per-workspace composites in `:grade` (`appComposite.perWorkspace[<name>]` + per-workspace monotonic baseline regression); three new router state branches (`workspace-rescan-needed`, `workspace-grade-needed`, `category-d-pending-review`); 9 new friction triggers for the v0.7 detection gaps.

## What's new in v0.6

Five additive capabilities in the "detection sharpness" theme. No breaking changes to v0.5 surface area.

**F12 API-parameter-aware detection.** v0.5's F12 compared layer order from composer.json — useful, but blind to the difference between content passed in `systemInstruction:` vs `contents[]` (Gemini) or `messages[]` (OpenAI / Anthropic). When user content lives in `contents[]` and system instructions live in `systemInstruction:`, the API enforces structural separation regardless of composition order. v0.6 reads a new `apiParameter` field per composer layer and emits the correct deterministic verdict — F12 only fires critical when user-var and system-instruction layers share the same API parameter. When `apiParameter` is unknown, F12 confidence-degrades per v0.5 fallback. The Celestia3 `dreamText` case (passed in `contents[]`, not `systemInstruction:`) now correctly does NOT fire F12 critical.

**F13 — Implicit output format.** New static finding. Fires when a prompt uses structural cues (`[BRACKETS]` blocks, repeated `{{vars}}`, JSON-shaped data sections) but doesn't declare its output format. The model may emit JSON, code fences, or partial structure when prose was expected, or vice versa. Recommendation template offers two fixes: add `[OUTPUT FORMAT: prose, no JSON or code fences]` for prose output, or add `[OUTPUT_SCHEMA]` block for structured output. Suppressed by explicit `[OUTPUT FORMAT: flexible]` directive or via `audit.f13.outputFormatExceptions` config. Severity medium. Score impact: schema-tightness −2, instruction-clarity −1. Static analysis — no LLM cost.

**Category B voice-frame depth.** v0.5's Category B remediation caught direct banned-phrase matches (e.g., "Fellow Pilgrim") but missed voice-frame language patterns — "quatrain-style narrative", "shattering of the veil", "ancient dust" — that echo a banned persona without using the literal banned phrase. v0.6 extracts voice rules from the global directive (bans + positive guidance) and matches voice-frame phrase clusters (archaic vocabulary, ritualistic framing, capitalized abstract nouns) in task prompts. Emitted as Category B with `subCategory: "voice-frame-rewrite"`, confidence 0.65, ALWAYS staged by default. Opt in to normal confidence routing via `--apply-voice-frame-fixes` flag.

**`:remediate --auto-handoff-vibe-sec` flag.** v0.5 emitted a handoff banner on F12 critical recommending `/vibe-sec:audit` — advisory only. v0.6 adds opt-in auto-invocation: when the flag is set AND F12 critical fires AND vibe-sec is installed, `:remediate` invokes `/vibe-sec:audit --scope user-input-boundary` automatically and writes the result to `.vibe-prompt/remediate/state/handoff-vibe-sec-<timestamp>.json`. Falls back to v0.5 banner-only behavior with friction-log when vibe-sec isn't installed. Cross-plugin handoff orchestration without merging concerns — vibe-sec findings stay in vibe-sec; vibe-prompt just orchestrates.

**composer.schema `global-directive` enum.** Cosmetic fix. v0.5's first-run-setup emitted `directive-field` for layers that should be `global-directive`. v0.6 extends the layer-type enum to include `global-directive` and updates first-run-setup detection. `directive-field` remains a deprecated alias — old composer.json files continue to validate.

**7 new friction triggers** for the v0.6 detection gaps (apiParameter low confidence, auto-handoff outcomes, F13 false positives, voice-frame confidence and rejections).

## What's new in v0.5

Four additive capabilities. No breaking changes to v0.4 surface area.

**`/vibe-prompt:remediate` — the headline.** New sixth step-command. Closes the audit → fix loop. Reads the latest audit + composer.json, groups findings into three fix categories, scores each proposed diff on a 5-dimension confidence rubric (locate, diff-shape, voice-risk, schema-impact, version-bump), and routes them:

- **Category A — composer-level additions** (high confidence). One file, pure addition between named sections, no semantic edits. Maps F9 date-grounding to a master-directive injection. Default confidence 0.92.
- **Category B — contradiction removal** (medium confidence). One registry entry or inline prompt; locate-and-rephrase against a banned-phrase list pulled from F2 detection. Stages by default — voice drift risk requires re-eval. Default confidence 0.75.
- **Category C — defense addition** (high confidence on the additive parts). One prompt's content; adds a defense block before user-input vars plus a structural delimiter around the user var. Maps F10, F11, and F12 (when the fix is additive rather than restructuring). Default confidence 0.88 on the contract paragraph, 0.78 on delimiter placement.

Routing: a bare run stages every diff at ≥0.70 to `.vibe-prompt/remediate/pending/<finding-id>.diff` with YAML front-matter and writes nothing to source; <0.70 inline-only. `--auto-apply` writes diffs at ≥0.90 confidence and nothing below (with backup at `.vibe-prompt/remediate/backup/<ISO-timestamp>/`). `--interactive` shows each Category A + C diff in full and asks: `y` writes that one diff (same backup), `skip` stages it, `n` drops it. Flags: `--apply-pending`, `--reject-pending`, `--rollback`, `--interactive`, `--auto-apply`, `--skip-f12`, `--apply-contradictions`. F12 critical findings emit a handoff banner to `/vibe-sec:audit` instead of auto-proposing a fix — composition-order belongs upstream.

**Inventory scan completeness.** `:scan` now detects three more inline-prompt patterns beyond `{{handlebars}}`: template-literal `${var}` interpolations, string concatenation (`'... ' + userVar + ' ...'`), and JSX template attributes (`<Component prompt={`...${var}...`}>`). Each templated var carries `source` (handlebars | template-literal | concat | jsx-attr) and `declaredAt` line reference in `inventory.json`. Closes the gap that hid Oneirocriton's `dreamText` var from v0.4's F10 detection.

**System-injected var detection.** `:scan` now classifies each templated var by origin (`user-controlled` | `system-injected` | `unknown`) using a naming heuristic + call-graph proximity signal. `:audit` reads the origin field and filters F10/F11/F12 to user-controlled vars only. Findings record `originFilteredOut: true` when a candidate var was excluded. Closes the v0.4 false positive where arithmancy's `{{knowledgeContext}}` (a KnowledgeService injection) triggered F10. Config override at `.vibe-prompt/config/var-origins.json`.

**composer.json auto-generation in `:first-run-setup`.** v0.4 fired F12 confidence-degraded when composer.json was absent; `:remediate` Category A needs the layer map to locate composer files and named sections. `:first-run-setup` now detects composer files (filename heuristics + SDK imports), traces composition layers, classifies each layer (global-directive | format-directive | knowledge-context | task-instruction | user-data), and emits composer.json with per-layer confidence + globalConfidence. Floors confidence at 0.4 and prompts for verification when fewer than 2 layers resolve. Re-runnable via `:first-run-setup --regenerate-composer`.

## What's new in v0.4

Three additive capabilities — no breaking changes to v0.3 surface area.

**F9 — Date-grounding static check.** Audit now detects date-handling prompts (by keyword regex + templated var names) that lack a temporal anchor in the composition stack. Fires `F9 (high)` with score impact `instruction-clarity −3, schema-tightness −1`. No LLM call required.

**value-type-drift mechanical check.** Eval's mechanical comparator now catches when a key's value type in prod output differs from the OUTPUT_SCHEMA declaration — even when the key is present (schema-shape check passes but value shape doesn't). Catches cases like Gemini emitting `array<object>` when the schema declares `string`.

**Prompt-injection vulnerability grading (5th scoring dimension + 3 findings + active probe).** `:audit` now scores each prompt on a 5th dimension: `injectionResistance` (1-10, default weight 0.20). Three new findings:
- F10 (high) — user-input var with no sanitization directive
- F11 (medium) — defense-in-depth scarcity (< 2 defense phrases)
- F12 (critical) — user-var at or before system instruction in composition order

All three carry `handoffHint: "vibe-sec:audit"` for cross-plugin app-level review.

`:eval --inject-attacks` adds an active probe: 6 canonical injection patterns (direct-override, role-assertion, role-flip, instruction-deflection, trust-manipulation, encoded-payload) substituted into each user-input var, judged by a binary LLM-judge. Results in `run-result.injectAttackResults` + `injectAttackSummary`. Typical cost: $0.006 for 1 prompt × 1 var × 6 fixtures.

App-type heuristic: audit detects consumer-facing apps (3+ user-input vars or CLAUDE.md signals) and suggests `injectionResistance` weight 2× (0.40). Internal apps get 0.5× (0.10). Always advisory; you confirm before the weight writes.

Weight redistribution: v0.3's 0.25 × 4 reshuffles to 0.20 × 5. Existing `weights.json` files auto-normalize.

## Iteration loop (v0.5)

The full v0.5 workflow is a seven-step loop, with an optional injection-attack probe after `:eval` and a fix pass after `:grade`:

1. `/vibe-prompt:scan` — inventory every prompt site (registry + inline patterns + var-origin classification).
2. `/vibe-prompt:audit` — static structural analysis (F1-F12) with 5-dimension per-prompt scores; F10-F12 filtered to user-controlled vars.
3. `/vibe-prompt:eval` — behavioral drift testing with SWRS-calibrated LLM-judge and per-dimension scores. Add `--inject-attacks` for active injection probing.
4. `/vibe-prompt:grade` — synthesize audit + eval scores into composite grades across 5 dimensions; compare vs monotonic baseline; surface regressions.
5. `/vibe-prompt:remediate` — close the audit → fix loop. Group findings by category, score confidence, route stage / inline-only (source is written only under `--auto-apply`, by a `y` under `--interactive`, or by `--apply-pending`). Stage Category B by default; re-eval after applying.
6. `/vibe-prompt:iterate` — discover 3-5 new prompts the app could add, grounded in domain signals and audit gaps.
7. Build the new prompts (via `/vibe-cartographer:scope` or `/vibe-iterate:feature-add`) → loop back to step 1.

The bare `/vibe-prompt` router walks you through whichever step is next based on current state. Run it after any step to see where you stand. In v0.5 the router also detects when `.vibe-prompt/remediate/pending/` is non-empty and surfaces the review-pending-remediations menu (apply / reject / rollback per finding).

## What it does NOT do

- Auto-mutation. Audit recommendations are plans, not patches.
- Token-cost benchmarking against production logs.
- Telemetry. Nothing leaves the target app or `~/.claude/plugins/data/vibe-prompt/`.

## Required setup for :eval

`:eval` makes real API calls to your app's vendor (e.g., Gemini). Before running, set:

```bash
export VIBE_PROMPT_GEMINI_API_KEY=your-key-here
```

The namespaced variable (`VIBE_PROMPT_GEMINI_API_KEY`, not the generic `GEMINI_API_KEY`) prevents the key from being picked up by Firebase tooling or other Gemini-stack apps in the same shell.

Get a free API key at [Google AI Studio](https://aistudio.google.com/app/apikey) — the simplest source. Alternatively, if `gcloud auth print-access-token` works in your shell, Vibe-Prompt uses that Bearer token automatically (no key needed).

Keys are read from the environment only and never written to disk.

## Smell rubric (v0.8, F1–F14)

| ID | Name | Severity | Static / Eval | Score impact |
|---|---|---|---|---|
| F1 | Inline-prompt registry bypass (prompt-content / hybrid registries only) | high | static | schema −2 |
| F1b | Registry-schema mismatch | medium | static | schema −3 |
| F2 | Voice contradiction | high | static | persona −3 |
| F3 | Implicit model assumption | medium | static | clarity −2 |
| F4 | Var drift | high | static | schema −2 |
| F5 | Persona sprawl | low | static | persona −1 |
| F6 | Hardcoded model id | high | static | clarity −2 |
| F6-suspect-model | Model id not in known-models list | medium | static | clarity −2 |
| F6-retiring-model | Model id retired, or retiring within 60 days | high (retired) / medium | static | clarity −1 |
| F7 | Dead prompt code | medium | static | token −2 |
| F9 | Date-handling prompt without temporal grounding | high | static | clarity −3, schema −1 |
| F10 | User-input var without sanitization marker | high | static | injectionRes −4, clarity −1 |
| F11 | Defense-in-depth scarcity | medium | static | injectionRes −2 |
| F12 | User-var at or before system instruction | critical | static | injectionRes −6, persona −2 |
| F13 | Implicit output format (structural cues + no declaration) | medium | static | schema −2, clarity −1 |
| F14 | Model-migration API breakage (Opus 5.5 / Fable 5.1 / Sonnet 5.5 call shapes) | high / medium (latent) | static | clarity −1, schema −1 |

F10-F12 carry `handoffHint: "vibe-sec:audit"` for cross-plugin app-level review. F1 now gates on `registry.kind` — only fires on `prompt-content` or `hybrid` registries; model-routing and task-mapping registries no longer trigger false F1 positives (closes the 626Labs `config/modelRegistry.ts` class). F12 severity degrades to high ONLY when `apiParameter` confidence is low — composer multiplicity no longer drags severity (v0.7 decoupling). F6-suspect-model fires on model IDs absent from the bundled known-models list; confidence high when context7 vendor lookup confirms not-in-published-list, medium when bundled-list-only. F6-retiring-model reads the list's Retirement dates section. F14 inspects the API call around the prompt, not the prompt text, and has no `:remediate` category: the fix is `/claude-api migrate`.

## Stack coverage (v0.5)

TS/JS (Gemini, Anthropic, OpenAI) + Python (anthropic, openai, google-generativeai). Inline-prompt patterns extended in v0.5: handlebars + template-literal + string-concat + JSX-attr. Stack vendors unchanged from v0.4.

## State

State lives in your target app under `.vibe-prompt/state/` (scan + audit), `.vibe-prompt/eval/state/` (eval + radar config), `.vibe-prompt/grade/state/` (grade results + monotonic baseline), `.vibe-prompt/iterate/` (domain cache + suggestions), and `.vibe-prompt/remediate/` (pending diffs + backup batches + runs ledger). Audit reports go to `docs/vibe-prompt/audit-YYYY-MM-DD.md`; eval dashboards go to `docs/vibe-prompt/eval-YYYY-MM-DD-HHMM.md`; grade dashboards go to `docs/vibe-prompt/grade-YYYY-MM-DD.md`. composer.json lives at `.vibe-prompt/composer.json` once generated. No telemetry.
