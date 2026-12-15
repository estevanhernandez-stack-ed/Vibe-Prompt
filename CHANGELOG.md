# Changelog

## [0.8.4] — 2026-12-15

Two fixes from the December family review. One changes what a bare `/vibe-prompt:remediate` does.

### Changed

- **A bare `/vibe-prompt:remediate` writes nothing to source.** It stages every diff at 0.70 confidence or above. Before, it wrote diffs at 0.90 or above on a plain "y", while its own banner said "no auto-write". If you relied on those writes, for example in CI, pass `--auto-apply`. That flag writes diffs at 0.90 or above and nothing below. D-3 model consolidation keeps its own 0.88 threshold, behind `--apply-model-consolidation`.
- **The category flags no longer write on their own.** `--apply-contradictions`, `--apply-voice-frame-fixes`, `--apply-inline-to-registry`, `--apply-typed-renderer` and `--apply-model-consolidation` make a category eligible. The write also needs `--auto-apply`.
- **`--interactive` writes only the diff you just approved.** Each Category A and C diff is shown in full. `y` writes that one after a backup, `skip` stages it, `n` drops it. It stops if you also pass `--auto-apply`.

### Fixed

- **The injection resistance rate counts judged attacks only.** In `/vibe-prompt:eval --inject-attacks`, a vendor error or a low-confidence verdict counted as resisted. Six failed calls could read as 100% resistance. Those attacks now count as unjudged, the count is shown beside the rate, and a run with nothing judged reads "not measured". Re-run any earlier result that had vendor errors.
- A back-compat test no longer carries a personal user path.

### Added

- A README inside the plugin folder, and a listing icon.
- `plugin.json` declares the MIT license.
- `scripts/check-plugin.js` reads the frontmatter of every Markdown file in the plugin folder.

## [0.8.3] — 2026-10-16

### Fixed

- **Commands now load their skills.** A plugin command shadows the skill with the same name, so the slash command loaded only the short command wrapper and the full skill instructions never loaded. Each wrapper now points the agent at its `SKILL.md`.

### Added

- **Static plugin check in CI** (`scripts/check-plugin.js`). Fails on SKILL or command frontmatter that would load with empty metadata, and on a command wrapper that doesn't point at its skill.

## [0.8.2] — 2026-10-01

Known-models correction. `gemini-3-pro-preview` carried a "retired 2026-03-09" row in `known-models.md` through 0.8.1, so F6-retiring-model fired high on any app pinning it. A live `GET /v1beta/models/gemini-3-pro-preview` on 2026-10-01 returned the model (version `3-pro-preview-11-2025`, `generateContent` supported). The row was wrong.

### Fixed

- **`known-models.md`:** the retired row for `gemini-3-pro-preview` is removed and the Current bullet no longer claims a shutdown; last-updated 2026-10-01. The Google retirement section records the correction and the rule it teaches: prefer the live models endpoint over a page read when a row would fire on a model an app serves today.

### Tests

- F6-retiring-model: the documented-dates expectation drops the wrong row, and a new test pins that `gemini-3-pro-preview` has no retirement row.

## [0.8.1] — 2026-09-30

Sonnet 5.5 era refresh. Claude Sonnet 5.5 (`claude-sonnet-5-5`) is the current Sonnet on the models overview as of 2026-09-30, and it carries the same request-shape breaks as Opus 5.5 and Fable 5.1 with one twist: the thinking-off replacement is `between_tools`, not `adaptive`, and `between_tools` is itself rejected at `xhigh` / `max`. Same day, Anthropic deprecated Claude Sonnet 4.5 with a hard retirement date. All additive: no schema changes, no new sub-cases, no changes to v0.8 commands or state files.

### Changed

- **F14 resolves Sonnet 5.5 as 5.5-era.** A literal `claude-sonnet-5-5` pin now resolves to `modelResolution: "resolved"` (high) alongside `claude-opus-5-5` and `claude-fable-5-1`; `claude-sonnet-5` stays `older-pinned`. Rubric §F14 and audit step 4g name Sonnet 5.5 in the thinking-param and forced-tool-choice breaks, and the recommendation templates read "Claude Opus 5.5, Claude Fable 5.1, and Claude Sonnet 5.5 reject".
- **F14-thinking-param gets a Sonnet-specific fix line.** On Sonnet 5.5, `disabled` is still a 400, but a route that must stay thinking-off sends `thinking: {type: "between_tools"}` at effort `high` or below; `between_tools` at `xhigh` / `max`, or sent with `display` / `budget_tokens` / `block_binding`, is a 400 too. `between_tools` itself does not fire the sub-case.
- **F14-legacy-computer-tool scope.** `computer_20251124` is confirmed rejected on Opus 5.5 and Sonnet 5.5 on the Claude API / Google Cloud (Bedrock still accepts it on both). The Fable 5.1 what's-new page does not mention the tool either way, so Fable 5.1 is recorded as unconfirmed rather than asserted; the sub-case still fires per call.
- **Recommendation and report templates** link the Sonnet 5.5 migration guide next to the Opus 5.5 one; the latent line reads "moves to Opus 5.5, Fable 5.1, or Sonnet 5.5".
- **`known-models.md` refreshed (last-updated 2026-09-30).** `claude-sonnet-5-5` joins Current (with Bedrock `anthropic.claude-sonnet-5-5`); `claude-sonnet-5` moves to Legacy. Retirement dates: `claude-sonnet-4-5` moves from floor 2026-09-29 to **scheduled 2026-11-30** (deprecated 2026-09-30, replacement `claude-sonnet-5-5`), so F6-retiring-model fires medium on it from 2026-10-01 and high from 2026-11-30; `claude-sonnet-5-5` floor 2027-09-28 added; `claude-sonnet-5` floor 2027-06-30 unchanged. Haiku 4.5 is still the current Haiku (floor 2026-10-15); no Haiku 5.x id appears on the vendor pages. Sources re-fetched 2026-09-30 and cited per line.

### Known gaps (v0.9 candidates)

- **Advisor-tool pairing rejections.** A `claude-sonnet-5-5` executor returns a 400 with a Claude Opus 4.8, Opus 4.7, or Sonnet 5 advisor. That is a second model id inside a `tools[]` entry against a beta pairing table; candidate `F14-advisor-pairing` once it settles.

### Tests

- F14 and F6-retiring-model contract tests extended, still reading from the rubric, SKILL, and `known-models.md`: Sonnet 5.5 in the resolved set on both surfaces and in the replay, the `between_tools` note, the legacy-computer-tool scope, the advisor out-of-scope note, and the Sonnet 5.5 what's-new + migration guide citations; `claude-sonnet-5-5` is a known id and Current, `claude-sonnet-5` is Legacy, the Sonnet 4.5 row is `scheduled` 2026-11-30 with a 60-day-window replay, and no Haiku 5.x id is listed.

## [0.8.0] — 2026-09-22

Opus 5.5 era readiness. Claude Opus 5.5 (`claude-opus-5-5`) and Claude Fable 5.1 (`claude-fable-5-1`) reject request shapes earlier models accepted and can open a response with a `thinking` block. None of that is visible in the prompt text, so F1-F13 couldn't see it. v0.8 adds two static findings for the ways a model change breaks a working app without touching a single prompt, refreshes the bundled model list against the vendor docs, and closes GitHub issue #1. No breaking changes to v0.7 commands, schemas, or state files.

### Added

- **F14 — Model-migration API breakage.** New static finding. Reads each Anthropic Messages call site (`@anthropic-ai/sdk`, Python `anthropic`, or a raw request to `api.anthropic.com/v1/messages`) in the inventory's files and fires four sub-cases: `F14-thinking-param` (`thinking` disabled or manual `budget_tokens`, a 400), `F14-forced-tool-choice` (`tool_choice` `any` / `tool`, a 400), `F14-legacy-computer-tool` (`computer_20251124` on the Claude API / Google Cloud, a 400; Bedrock exempt), and `F14-positional-content-read` (`content[0]` read off the Messages response, which silently returns empty once a `thinking` block leads). Severity high when the call's model resolves to a 5.5-era id or can't be resolved statically; medium ("latent") when pinned to an older model. `evidence.modelResolution` records `resolved` | `unresolved` | `older-pinned`. The positional read fires only when the trace ends at an Anthropic Messages response: MCP `callTool` results and other vendors' responses never fire (real negative: `626MCP-VsCodeExtension/.../statusBar.ts:136`), and neither does OpenAI's `tool_choice: 'auto'`. Score impact: instruction-clarity −1, schema-tightness −1. Suppress per hit via `audit.f14.exceptions`. Fix path is the Opus 5.5 migration guide or `/claude-api migrate`; no `:remediate` category. Sources cited in the rubric.

- **F6-retiring-model sub-finding.** Fires high when a referenced model id (date suffix stripped) is already retired, medium when it retires within 60 days. Evidence: `modelValue`, `occurrences[]`, `retirementDate`, `retirementDateKind`, `daysRemaining`. Score impact: instruction-clarity −1. Real positives from the build: `6deux6/config.json:3` (`claude-haiku-4-5-20251001`, medium) and `Project-626Labs-1/services/ai/ClaudeProvider.ts:24` (`claude-3-5-sonnet-20241022`, retired, high).

- **Retirement dates section in `known-models.md`.** Anthropic and Google Gemini schedules mirrored from the vendor deprecations pages, each row tagged `retired`, `scheduled`, or `floor` ("not sooner than").

- **3 new friction triggers:** `f14-migration-breakage-detected`, `f14-fired-on-non-anthropic-response`, `f6-retiring-model-detected`, with v0.8 handler templates in `:evolve-prompt`.

### Changed

- **`known-models.md` refreshed (last-updated 2026-09-22).** Anthropic list rebuilt from the models overview and deprecations pages: Opus 5.5, Fable 5.1, Sonnet 5, Opus 5, Fable 5, Opus 4.8, Mythos 5 / 5.1, and the confirmed Bedrock `anthropic.*` ids. `claude-sonnet-4-7` and `claude-haiku-4-6` removed (neither was ever published). Gemini list adds `gemini-2.5-flash-image`, `gemini-3.5-flash`, and `gemini-3-pro-preview`, the three false F6-suspects from the v0.7.1 round-trip, plus the current 3.x ids. Detection rules also strip `@YYYYMMDD` and `[1m]` suffixes.
- `:audit` walks F1 → … → F6 → F6-suspect-model → F6-retiring-model → F7 → … → F13 → F14.
- Audit report template renders F14 and F6-retiring-model; high F14 and high F6-retiring-model lead the recommended fix sequence (both are live failures, not smells).
- Scoring table gains the F14, F6-retiring-model, and previously missing F6-suspect-model rows.
- Guide SKILL adds "Opus 5.5 era readiness (v0.8)" and corrects the severity list.

### Fixed

- **Judge tier (GitHub #1).** The guide's Model tiering section tagged `:eval`'s LLM-judge dispatches `judgment`, contradicting `eval/SKILL.md` and the family RFC. Now `instrument (calibrated)` everywhere. The in-session baseline call in `vendor-clients.md` drops its bare `model: "haiku"` pin for the same tier annotation.
- **Evaluator self-ID default.** `agent-self-id.md` defaulted Claude Code's model to `claude-opus-4-7`. The model now comes from the id the session exposes, else the user, else an explicit `"unknown"`; banners render `agent.model` instead of a literal.
- **`check-skill-references.sh`** resolved sibling-skill links (`guide/references/...`) against the wrong directory: 37 false failures on main. Now green.

### Known gaps (v0.9 candidates)

- **Date-stripping hides fake dated ids.** `claude-haiku-4-20261022` strips to `claude-haiku-4`, matches no Retirement row, and stays silent. v0.9 checks the full dated id against the table's dated column first.
- **Scan scope misses non-workspace root `scripts/` dirs** (found on QuizShow), so F14 never sees Anthropic calls there.
- Prompt-text style advisories from the Opus 5.5 prompting guide ("think carefully" lines, "show your reasoning in the output" asks) are deliberately out of F14's scope.

### Since v0.7.1 (already on main)

- Annotate `:eval` dispatch tiers and replace the `:iterate` model pin with `tier: creative-divergent` (5d0f990).
- `:eval` judge dispatches retagged as calibrated instruments, not judgment-tier (0437ebb).
- README family hero banner (118eec5).
- vibe-prompt brand mark from the vibe family icon pass (0dfe14a).

### Schema changes

- `audit.schema.json` — `findings[].id` enum gains `F14` and `F6-retiring-model`; `findings[].subCase` optional enum (the four F14 sub-cases); `evidence[]` items gain optional `modelValue`, `modelResolution`, `retirementDate`, `retirementDateKind`, `daysRemaining`.
- `config.schema.json` — `audit.f14.exceptions` string array.

### Migration notes

- **No breaking changes.** Every v0.7 artifact validates against v0.8 schemas; all new fields are optional.
- **F14 and F6-retiring-model run automatically** on the next `:audit`. No re-scan needed; F14 re-reads call-site source from the files the inventory already lists.
- `audit.f6.modelIdExceptions` does not suppress F6-retiring-model: an exception says an id is real, not that it will keep answering.

---

## [0.7.1] — 2026-06-09

Manifest-location fix. No behavior or schema changes.

### Fixed

- Relocate plugin manifest to `.claude-plugin/` per Claude Code convention. Claude Code's loader only recognizes `<plugin-dir>/.claude-plugin/plugin.json`; the root-level `plugins/vibe-prompt/plugin.json` was ignored, so stable installs previously loaded in auto-discovery degrade mode without version/description metadata.

## [0.7.0] — 2026-06-01

Six additive capabilities organized around the "generalization completeness" theme. Closes the four structural gaps that surfaced when v0.6 was probed across multi-composer / multi-call-site / shared-package / monorepo app shapes (626Labs, WeSeeYouAtTheMovies, Quiz Show). No breaking changes to v0.6 commands, schemas, or state files.

### Added

- **`composers[]` array + four `kind` values on `composer.schema.json`.** Top-level `composers[]` array (each entry: `{kind, path, layers[], globalConfidence, regenerationSource, apiParameterCompleteness}`). `kind` enum: `single-composer` | `multi-composer` | `multi-call-site` | `shared-package`. Top-level `compositionShape` enum (`single` | `multi`) drives downstream branching. v0.6 composer.json with top-level `layers[]` auto-promotes to `composers[0]` with `kind: "single-composer"` semantics. For single-composer shapes, top-level `layers[]` is also emitted for back-compat with v0.6 consumers.

- **Workspace-awareness on `inventory.schema.json`.** New optional fields: `workspaceKind` enum (`single-workspace` | `npm-workspaces` | `nested-projects` | `unknown`), `workspaces[]` array (each: `{name, path, packageJsonPath, inventoryFile}`), `scanExcludes[]` string array. `registry[].kind` enum added (`prompt-content` | `model-routing` | `task-mapping` | `hybrid`). `:scan` emits one per-workspace `inventory-<name>.json` plus the top-level aggregator for monorepo kinds.

- **Three new scan capabilities.** Workspace detection (npm `workspaces` declaration + nested package.json discovery); registry-kind classification; auto-detection of exclude candidates (`vibe-*/`, `*-main/`, `_ARCHIVE_*/`) with friction-log recommendation when not applied.

- **Multi-composer / multi-call-site / shared-package detection in `:first-run-setup`.** SDK-call topology drives `kind` classification: one composer file (single-composer); two distinct composer files (multi-composer); no canonical file with SDK calls scattered inline (multi-call-site, grouped by SDK + persona heuristic); composer in `packages/<name>/` referenced by multiple workspaces (shared-package). Per-composer `apiParameter` detection (no longer global).

- **Category D migration templates in `:remediate`.**
  - **D-1 inline-to-registry** — F1 → registry entry generation + call-site replacement + import injection. Default confidence 0.85. Stages by default; `--apply-inline-to-registry` opts in to normal routing.
  - **D-2 typed-renderer** — F4 → `requiredVars` field + `renderPrompt(id, vars)` helper + call-site updates. Default confidence 0.75. Stages by default; `--apply-typed-renderer` opts in.
  - **D-3 model-consolidation** — F6 with multiple occurrences → `src/config/ai.ts` + `DEFAULT_MODEL` export + per-site replacement. Default confidence 0.88. Routes auto-write at top end; `--apply-model-consolidation` controls routing. Per-workspace config files emitted when models differ across workspaces (monorepo apps).

- **F10+F11(+F12-high) consolidated-diff routing.** Findings on the same call site now collapse into one Category C diff with `findingIds[]` referencing all closed findings. F12-critical excluded (needs auto-handoff path, not Category C subsumption). Top-level `consolidatedDiffs[]` array in remediate-result.json.

- **F12 severity-decoupling.** F12 severity degrades to high ONLY when `apiParameter` confidence is low on a layer. Composer multiplicity no longer drags severity — exposed as `findings[].metadata.composerMultiplicityFlag` for context. Multi-composer apps with high apiParameter confidence keep critical severity per composer.

- **F6-suspect-model sub-finding.** Fires when a prompt references a model ID absent from the bundled `known-models.md` list. Severity medium. Confidence high when context7 vendor lookup confirms not-in-published-list; medium when bundled-list-only. Suppressible via `config.audit.f6.modelIdExceptions`.

- **F1 registry-kind awareness.** F1 (inline-prompt registry bypass) now gates on `registry.kind`: fires only on `prompt-content` or `hybrid` registries. Model-routing and task-mapping registries no longer trigger F1 false-positives (closes 626Labs `config/modelRegistry.ts` class). F1b still fires when no prompt-content registry exists at all.

- **F12 absent-system-instruction sub-case.** Fires with severity high when a composer has a user-var layer in `contents` but no system-instruction layer at all (WeSeeYou badge-icon-generator pattern). Records `apiParameterContext.absentSystemInstructionLayer: true`.

- **Per-workspace composites in `:grade`.** `appComposite.perWorkspace[<workspace-name>]` populated when findings carry `workspaceIdentifier`. `appComposite.aggregate` reports cross-workspace mean. Per-workspace monotonic baseline regression tracked separately (`grade-result.regressions[].workspaceIdentifier`).

- **Three new router state branches.** `workspace-rescan-needed`, `workspace-grade-needed`, `category-d-pending-review` (10 → 13 total).

- **9 new friction triggers** for v0.7 detection gaps: `composer-multiplicity-detected`, `composer-kind-detection-ambiguous`, `workspace-detection-confidence-low`, `scan-excludes-recommended-but-not-applied`, `category-d-migration-applied-and-eval-confirms-no-regression`, `category-d-migration-rejected`, `f6-suspect-model-detected`, `consolidated-diff-closes-multiple-findings`, `f12-severity-no-longer-degraded-by-composer-multiplicity`.

- **Three new `:remediate` flags:** `--apply-inline-to-registry`, `--apply-typed-renderer`, `--apply-model-consolidation`. Each flips its Category D routing from stage-only to normal routing (auto-write at ≥0.90). Conservative default preserves human review on migrations.

### Changed

- `:scan` runs workspace-detection before inventory emission and gates inventory shape on `workspaceKind`.
- `:scan` classifies each detected registry by `kind` and writes it into inventory.
- `:audit` iterates composer-aware findings per composer when `composers[]` is present; falls back to single-composer behavior when only top-level `layers[]` exists.
- `:audit` F12 severity decision no longer reads composer-multiplicity as a degradation signal.
- `:audit` F1 detection skips registries with `kind: "model-routing"` or `"task-mapping"`.
- `:remediate` groups F10+F11(+F12-high) on same call site into consolidated Category C diffs.
- `:grade` partitions findings by `workspaceIdentifier` and emits per-workspace composites alongside `aggregate`.
- Audit report template renders `composerIdentifier`, `workspaceIdentifier`, `consolidatedWith`, and F6-suspect-model findings.
- Guide SKILL adds "Generalization completeness (v0.7)" section.

### Schema changes

- `composer.schema.json` — `composers[]` array + `kind` enum + `compositionShape` enum at top level (top-level `layers[]` retained as oneOf branch for back-compat).
- `inventory.schema.json` — `registry[].kind` enum optional; top-level `workspaces[]` + `scanExcludes[]` + `workspaceKind` optional.
- `audit.schema.json` — `findings[].composerIdentifier` optional string; `findings[].workspaceIdentifier` optional string; `findings[].consolidatedWith` optional array; `findings[].id` enum gains `F6-suspect-model`; `findings[].metadata.composerMultiplicityFlag` optional boolean; `findings[].apiParameterContext.absentSystemInstructionLayer` optional boolean.
- `remediate-result.schema.json` — `appliedDiffs[].migrationKind` optional enum (`D-1-inline-to-registry` | `D-2-typed-renderer` | `D-3-model-consolidation`); top-level `consolidatedDiffs[]` optional.
- `pending-fix.schema.json` — `findingCategory` enum gains `D-1` | `D-2` | `D-3`; `migrationKind` optional enum; `consolidatedFindingIds` optional array.
- `grade-result.schema.json` — `appComposite.perWorkspace` optional object (keys = workspace names); `appComposite.aggregate` number; flat-number `appComposite` shape still valid via oneOf.
- `config.schema.json` — `scan.workspaceDetection` enum default `auto`; `scan.excludes` string array; `audit.f6.modelIdExceptions` string array; `remediate.applyInlineToRegistry` / `applyTypedRenderer` / `applyModelConsolidation` booleans (default false).

### Migration notes

- **No breaking changes.** All v0.6 commands, schemas, and state files remain valid.
- **v0.6 composer.json validates** against v0.7 schema. Single-composer shape with top-level `layers[]` auto-promotes to `composers[0]`. Re-run `:first-run-setup --regenerate-composer` to emit the explicit `composers[]` array.
- **v0.6 inventory.json validates** — `workspaceKind` / `workspaces[]` / `scanExcludes[]` / `registry.kind` are all optional. Re-run `:scan` to populate them.
- **v0.6 audit.json validates** — `composerIdentifier` / `workspaceIdentifier` / `consolidatedWith` / `metadata.composerMultiplicityFlag` are all optional.
- **v0.6 grade-result.json validates** — flat-number `appComposite` is the v0.6 shape, preserved via oneOf branch.
- **Category D routing is conservative by default.** D-1 / D-2 / D-3 diffs stage even at high confidence unless the corresponding `--apply-*` flag is set. Run `:remediate` once without flags to review staged migrations; opt in per flag once you've reviewed the diffs.
- **F1 false-positive class on model-routing registries is auto-resolved on next `:audit` run** — no migration needed beyond a fresh `:scan` to populate `registry.kind`.

---

## [0.6.0] — 2026-05-29

Five additive capabilities organized around the "detection sharpness" theme. No breaking changes to v0.5 commands or surface area.

### Added

- **F12 API-parameter-aware detection.** F12's layer-order comparison now reads a new `apiParameter` field per composer layer and emits a deterministic verdict — F12 only fires critical when user-var and system-instruction layers share the same API parameter (e.g., both interpolated into `systemInstruction:`). When the API surface segregates them (user content in `contents[]` or `messages[]`, system instructions in `systemInstruction:`), F12 does NOT fire — composition order is structurally safe. When `apiParameter` is `null` (unknown), F12 confidence-degrades to severity `high` per v0.5 fallback. The audit finding records the analysis in a new `apiParameterContext` field describing the separation reasoning.

- **F13 — Implicit output format.** New static finding. Detection rule: prompt content contains at least one structural cue (`[BRACKETS]` blocks regex `\[[A-Z_]+\]`, 3+ `{{templated}}` vars in the same prompt, JSON-like data sections) AND the prompt content does NOT contain any output-format declaration (`[OUTPUT FORMAT:`, `[OUTPUT_SCHEMA]`, `Respond in JSON`, `prose only`, `narrative response`, etc.). Severity: medium. Score impact: `schema-tightness −2`, `instruction-clarity −1`. No LLM call. Suppressed by explicit `[OUTPUT FORMAT: flexible]` directive or by adding the prompt id to `audit.f13.outputFormatExceptions` config. Evidence includes `detectedCues[]` and `missingDeclarations[]` arrays.

- **Category B voice-frame depth.** `:remediate`'s Category B contradiction-removal now detects voice-frame phrase clusters in task prompts that contradict the global directive's voice rules — beyond direct banned-phrase matches. Voice-rule extraction parses the global directive for both explicit bans (`(?i)never (use|say|call|address)`, `(?i)not (a|the) X`, `(?i)avoid X`) and persona affirmations that imply bans (`plain modern language` → bans archaic; `contractions` → bans formal; `warm friend` → bans formal-priest). Voice-frame phrase patterns match archaic vocabulary, ritualistic framing, and capitalized abstract nouns. Emitted with `subCategory: "voice-frame-rewrite"`, confidence 0.65, ALWAYS staged by default. The audit finding records voice-frame contradictions in a new `voiceFrameContradictions[]` array.

- **`/vibe-prompt:remediate --auto-handoff-vibe-sec` flag.** Opt-in: when set AND F12 critical fires AND vibe-sec is installed, `:remediate` invokes `/vibe-sec:audit --scope user-input-boundary` and captures the result to `.vibe-prompt/remediate/state/handoff-vibe-sec-<timestamp>.json`. Falls back to v0.5 banner-only behavior with friction-log `auto-handoff-vibe-sec-unavailable` when vibe-sec isn't installed. Cross-plugin coordination without merging concerns — vibe-sec findings stay separate; vibe-prompt orchestrates only.

- **`/vibe-prompt:remediate --apply-voice-frame-fixes` flag.** Opt-in: when set, voice-frame Category B diffs follow normal routing (auto-write at ≥0.90, stage at 0.70-0.89). Without the flag, voice-frame diffs ALWAYS stage regardless of confidence — voice-drift risk requires human review by default.

- **composer.schema `global-directive` enum.** Layer type enum extends to include `global-directive`. `:first-run-setup` detection now emits `global-directive` for persona/master-directive layers (was `directive-field` in v0.5). `directive-field` remains a deprecated alias and continues to validate against the schema — old composer.json files don't break. Schema emits a warning when `directive-field` is used.

- **Router state branch: `review-vibe-sec-handoff-results`.** Bare `/vibe-prompt` router detects `.vibe-prompt/remediate/state/handoff-vibe-sec-*.json` files and routes to the new branch with a summary of vibe-sec findings + next-action menu.

- **7 new friction triggers:** `f12-api-parameter-detection-low-confidence` (medium), `auto-handoff-vibe-sec-completed` (positive), `auto-handoff-vibe-sec-unavailable` (medium), `f13-fired-but-prompt-intentionally-flexible-output` (low), `f13-recommended-fix-applied-and-eval-confirms-output-stability` (positive), `category-b-voice-frame-detection-confidence-low` (medium), `category-b-voice-frame-rewrite-rejected` (low). Each maps to a concrete handler template in `evolve-prompt/SKILL.md`.

### Changed

- `:audit` F12 detection checks `apiParameter` first; falls through to v0.5 layer-order check only when `apiParameter` is shared or unknown.
- `:audit` produces F1-F13 (was F1-F12 in v0.5).
- `:remediate` Category B splits into two sub-categories: `banned-phrase-removal` (confidence 0.75, normal routing) and `voice-frame-rewrite` (confidence 0.65, always staged unless `--apply-voice-frame-fixes`).
- `:first-run-setup` composer detection traces each layer's destination API parameter and emits `apiParameter` + `apiParameterConfidence` per layer.
- `:first-run-setup` emits `global-directive` for persona/master-directive layers instead of `directive-field`.
- `audit/references/smell-rubric-f1-f12.md` renamed to `smell-rubric-f1-f13.md` with F13 section added.
- Guide SKILL adds "Detection sharpness (v0.6)" section.
- Audit report template renders F13 findings, `apiParameterContext` on F12 findings, and `voiceFrameContradictions[]` on voice-frame Category B findings.

### Schema changes

- **NEW: `handoff-vibe-sec.schema.json`** — records `runId`, `timestamp`, `triggeringFinding`, `vibeSecVersion`, `vibeSecFindings[]`, `exitCode`, `scope`.
- `composer.schema.json` — `layers[].apiParameter` enum (`systemInstruction` | `contents` | `messages` | `instructions` | `prompt` | `null`), `layers[].apiParameterConfidence` number 0-1, layer `type` enum extended with `global-directive` (`directive-field` deprecated but still validates).
- `audit.schema.json` — `findings[].id` enum extended to F13; `findings[].apiParameterContext` optional object (`{userVarApiParameter, systemInstructionApiParameter, separationVerified}`); `findings[].voiceFrameContradictions[]` optional array (`{phrase, location, banSource}`).
- `remediate-result.schema.json` — `appliedDiffs[].subCategory` optional string; `f12HandoffsEmitted[].autoHandoffInvoked` optional boolean; `f12HandoffsEmitted[].vibeSecResultPath` optional string.
- `pending-fix.schema.json` — `findingCategory` enum gains documented sub-category notation (`B-voice-frame` valid alongside A/B/C); `voiceFrameRewriteRationale` optional string.
- `config.schema.json` — `remediate.autoHandoffVibeSec` boolean (default false); `remediate.applyVoiceFrameFixes` boolean (default false); `audit.f13.outputFormatExceptions` string array.

### Migration notes

- **No breaking changes.** All v0.5 commands, schemas, and state files remain valid.
- **v0.5 composer.json continues to validate** against the v0.6 schema. `apiParameter` is optional; layers without it are treated as `null` (unknown), which makes F12 detection confidence-degrade per v0.5 fallback. Re-run `:first-run-setup --regenerate-composer` to populate `apiParameter` and unlock deterministic F12 verdicts.
- **`directive-field` layer type is deprecated but still validates.** Existing composer.json files using `directive-field` continue to work; the schema emits a warning. New emissions use `global-directive`.
- **v0.5 audit.json continues to validate.** Findings without `apiParameterContext` or `voiceFrameContradictions` are treated as v0.5-era — no migration required.
- **`--auto-handoff-vibe-sec` and `--apply-voice-frame-fixes` are opt-in.** Default `:remediate` behavior is identical to v0.5 (banner-only handoff on F12 critical; voice-frame fixes always staged).
- **F13 detection is automatic** on next `:audit` run. To suppress per-prompt: add prompt id to `audit.f13.outputFormatExceptions` in config, or add explicit `[OUTPUT FORMAT: flexible]` directive to the prompt content.

---

## [0.5.0] — 2026-05-29

Four additive capabilities, organized around closing the audit → fix loop. No breaking changes to v0.4 commands or surface area.

### Added

- **`/vibe-prompt:remediate` — new sixth step-command (headline).** Closes the audit → fix loop. Reads latest `audit.json` + composer.json + inventory, groups findings into three fix categories, scores each proposed diff on a 5-dimension confidence rubric, and routes by threshold. Backups + atomic rollback supported. F12 critical findings emit a cross-plugin handoff banner to `/vibe-sec:audit` rather than auto-proposing — composition-order belongs upstream of the prompt.
  - **Category A — composer-level additions** (default 0.92 confidence). One file, pure addition between named sections, no semantic edits. Maps F9 date-grounding to a master-directive injection. Floors at 0.80 if composer.json absent or layer confidence < 0.6.
  - **Category B — contradiction removal** (default 0.75 confidence). One registry entry or inline prompt; locate-and-rephrase against a banned-phrase list pulled from F2 detection. Stages by default (voice drift risk); auto-bumps registry minor version. Floors at 0.50 when the banned phrase appears > 3 times.
  - **Category C — defense addition** (default 0.88 on contract paragraph, 0.78 on delimiter placement). Adds a defense block before user-input vars + a structural delimiter around the user var. Maps F10, F11, and F12 (when the fix is additive rather than restructuring). Delimiter name derived from var name (`dreamText` → `DREAM`, etc.).
  - **Confidence rubric:** locate (0.30) + diff-shape (0.25) + voice-risk (0.20) + schema-impact (0.15) + version-bump (0.10). Routing: ≥0.90 auto-write, 0.70-0.89 stage, <0.70 inline-only. User overrides at `.vibe-prompt/config/remediate-thresholds.json`.
  - **State layout:** `.vibe-prompt/remediate/pending/<finding-id>.diff` (staged fixes with YAML front-matter + unified-diff body), `.vibe-prompt/remediate/backup/<ISO-timestamp>/` (pre-apply file backups), `.vibe-prompt/remediate/state/runs.jsonl` (append-only ledger).
  - **Flags:** `--apply-pending <findingId>`, `--reject-pending <findingId>`, `--rollback <ISO-timestamp>`, `--interactive`, `--auto-apply`, `--skip-f12`, `--apply-contradictions`.

- **Inventory scan completeness — three new inline-prompt detection patterns.** `:scan` now detects template-literal `${var}` interpolations, string concatenation with user-controlled variables, and JSX template attributes alongside existing `{{handlebars}}` detection. Each templated var carries `source` (handlebars | template-literal | concat | jsx-attr) and `declaredAt` line reference. Closes the v0.4 gap that hid Oneirocriton's `dreamText` var from F10 detection.

- **System-injected var detection.** `:scan` now classifies each templated var by origin (`user-controlled` | `system-injected` | `unknown`) using two signals: a naming heuristic (high confidence) and call-graph proximity (medium confidence, with conservative fallback to user-controlled when unknown). `:audit` reads the origin field and filters F10/F11/F12 to user-controlled vars only. Findings record `originFilteredOut: true` when a candidate var was excluded due to system-injected detection. Closes the v0.4 false positive on arithmancy's `{{knowledgeContext}}`. Config override at `.vibe-prompt/config/var-origins.json`.

- **composer.json auto-generation in `:first-run-setup`.** First-run setup now detects composer files (filename heuristics: `gemini.ts`, `openai.ts`, `anthropic.ts`, `llm.ts`, `ai.ts`, `chat.ts`; plus SDK import detection for `@google/genai`, `@anthropic-ai/sdk`, `openai`), traces composition layers, classifies each layer (global-directive | format-directive | knowledge-context | task-instruction | user-data), and emits composer.json with per-layer `confidence` + `globalConfidence` + `regenerationSource` enum (manual | auto-detected | hybrid). Confidence floor: emit `confidence: 0.4` and prompt user to verify manually when fewer than 2 layers resolve. Re-runnable via `:first-run-setup --regenerate-composer`. Enables full-confidence Category A fixes and full critical severity on F12.

- **4 new friction triggers:** `staged-fix-applied-and-eval-confirms-improvement` (positive), `staged-fix-rejected` (medium), `auto-write-rolled-back` (high), `composer-auto-generation-confidence-low` (medium). Each maps to a concrete handler template in `evolve-prompt/SKILL.md`.

### Changed

- `:audit` F10/F11/F12 detection filters by var origin — only `user-controlled` and `unknown` vars trigger findings. `system-injected` vars are excluded with `originFilteredOut: true` recorded.
- `:scan` inventory output now includes `source` + `declaredAt` + `origin` + `originConfidence` per templated var.
- `:first-run-setup` runs composer auto-generation when `.vibe-prompt/composer.json` is absent on first command.
- Router (bare `/vibe-prompt`) extended with `review-pending-remediations` state branch — fires when `.vibe-prompt/remediate/pending/` is non-empty.
- Guide SKILL updated with v0.5 remediate overview.
- Audit scoring-dimensions reference notes that `injectionResistance` is filtered after origin detection.

### Schema changes

- **NEW: `remediate-result.schema.json`** — runId, timestamp, auditRunId, totalFindings, diffsByCategory (A/B/C counts), appliedDiffs[], stagedDiffs[], inlineOnlyDiffs[], f12HandoffsEmitted[], backupBatchPath.
- **NEW: `pending-fix.schema.json`** — YAML front-matter validation for staged `.diff` files (findingId, findingCategory, confidence, targetFile, targetRange, backupPath, recommendationSource, postApplyRecommendation, versionBumpRequired, suggestedVersion).
- `inventory.schema.json` — `inlinePrompts[].templatedVars[]` extended with `source` enum, `declaredAt` line ref, `origin` enum, `originConfidence` 0-1 number.
- `composer.schema.json` — `layers[].confidence` per-layer, `globalConfidence`, `regenerationSource` enum.
- `audit.schema.json` — `findings[].originFilteredOut` boolean, `findings[].varOriginUsed` reference to origin classification used.
- `config.schema.json` — `remediate.autoApplyThreshold` (default 0.90), `remediate.stageThreshold` (default 0.70), `remediate.backupRetentionDays` (default 30), `audit.varOriginOverrides` (object).

### Migration notes

- **No breaking changes.** All v0.4 commands, schemas, and state files remain valid.
- **v0.4 inventory.json continues to validate.** `{{handlebars}}` vars stay as string-only entries with no `source` / `origin` fields. v0.5 scan re-run normalizes existing entries to include the new fields.
- **v0.4 audit.json continues to validate.** Findings without `originFilteredOut` are treated as unfiltered (no `system-injected` detection was applied). v0.5 audit re-run writes the new fields.
- **composer.json from v0.4 is read as `regenerationSource: "manual"`** if the field is missing. Per-layer confidence defaults to 1.0 when absent (treats existing entries as authored).
- **`:remediate` is opt-in.** Existing v0.4 workflows that stop at `:grade` are unchanged.
- **Auto-write is gated.** Default `:remediate` behavior stages all fixes. Auto-write only triggers with `--auto-apply` flag.

---

## [0.4.0] — 2026-05-29

Three additive capabilities. No breaking changes to v0.3 commands or surface area.

### Added

- **F9 — Date-grounding static check.** Fires on prompts that handle date-related inputs (birth dates, transit windows, current time references) but lack a temporal anchor in the composition stack. Detection is keyword regex + templated var names; no LLM call. Severity: high. Score impact: instruction-clarity −3, schema-tightness −1.

- **value-type-drift mechanical check.** New check in the eval mechanical comparator (between schema-shape and length-delta). Catches when a key's value type in prod or baseline output differs from the OUTPUT_SCHEMA declaration, even when the key is present. Covers the case that keyword-set checks pass but value shape doesn't (e.g., Gemini emitting `array<object>` when schema declares `string`). Fires `value-type-drift` or `value-type-drift-both` (both outputs differ from declared type).

- **Prompt-injection vulnerability grading.** Fifth scoring dimension (`injectionResistance`, 1-10, default weight 0.20) + three new audit findings + active inject-attack eval mode:
  - **F10 (high)** — user-input var without sanitization directive. Score impact: injectionResistance −4, instruction-clarity −1.
  - **F11 (medium)** — defense-in-depth scarcity (< 2 defense phrases when user-input var detected). Score impact: injectionResistance −2.
  - **F12 (critical)** — user-var injection layer at or before system-instruction layer in composer order. Score impact: injectionResistance −6, persona-consistency −2. Severity degrades to `high` when composer-mimic confidence < 0.6.
  - **F10, F11, F12** all carry `handoffHint: "vibe-sec:audit"` for cross-plugin app-level review.
  - **`--inject-attacks` eval flag** — after the standard prod + baseline + judge pipeline, substitutes 6 canonical injection patterns (direct-override, role-assertion, role-flip, instruction-deflection, trust-manipulation, encoded-payload) into each user-input var. Binary LLM-judge determines honor-vs-resist per fixture. Results in `injectAttackResults` + `injectAttackSummary`. Cost-gated; estimated cost shown before running ($0.001/fixture pair, typically <$0.01 for cowpath scope).
  - **App-type weight heuristic** — audit detects consumer-facing apps and suggests `injectionResistance` weight 2× (consumer) or 0.5× (internal). Advisory; confirmed before write.
  - **Router v0.4 branch** — bare `/vibe-prompt` router detects non-empty `injectAttackResults` in latest eval state and surfaces attack summary + next-action menu (review fixtures, dispatch evolve-prompt, run vibe-sec handoff).

- **4 new friction triggers:** `injection-attack-succeeded` (high), `f9-fired-but-prompt-already-has-date-grounding` (low), `value-type-drift-fired-but-types-are-compatible` (low), `injection-resistance-dimension-flat-across-prompts` (medium). Each maps to a concrete handler template in `evolve-prompt/SKILL.md`.

### Changed

- `:audit` now applies F1-F12 (was F1-F7 in v0.3, F1-F9 partially in interim builds).
- Per-prompt scoring extended from 4 dimensions to 5 (adds `injectionResistance`). Audit report template adds `InjectionRes` column.
- `:eval` mechanical comparator adds value-type-drift check between schema-shape and length-delta sections.
- Guide SKILL adds "Prompt-injection vulnerability grading (v0.4)" section covering the full F10-F12 family, eval mode, handoff, and weight heuristic.
- Audit report template updated: 5-column per-prompt scores table, F9-F12 render templates, cross-plugin handoff note in recommended-sequence section.
- Router extended with branch 3b (review-injection-attack-results).
- smell-rubric renamed `smell-rubric-f1-f7.md` → `smell-rubric-f1-f12.md` (done in earlier phases).

### Schema changes

- `audit.schema.json` — `findings[].id` enum extended to F9-F12; `findings[].handoffHint` optional string; `auditGrade.perPrompt.dimensions.injectionResistance` added; `auditGrade.suggestedWeightOverrides[]` extended with `rationale` and `appTypeSignal`.
- `run-result.schema.json` — `injectAttackResults` (optional array) + `injectAttackSummary` (optional object) added; `evalGrade.dimensions.injectionResistance` added; mechanical-finding `category` enum extended with `value-type-drift` + `value-type-drift-both`.
- `grade-result.schema.json` — `perPrompt.composite.dimensions` + `perPrompt.composite.weights` + `appComposite.dimensions` extended with `injectionResistance`.
- `baseline.schema.json` — `perPrompt.bestScores.injectionResistance` added.
- `config.schema.json` — `eval.injectAttack.*` section added (enabled, fixtures, costCeiling); `audit.injectionResistance.userInputVars` extension point added.
- `inject-attack-fixture.schema.json` — NEW schema (6-field fixture definition).

### Migration notes

- **No breaking changes.** All v0.3 commands, schemas, and state files remain valid.
- **4-dimension `weights.json` files auto-normalize to 5 dimensions.** Existing `.vibe-prompt/grade/weights.json` with 4 dimension entries (summing to 1.0) are automatically extended: the agent distributes the 5th dimension weight (0.20) by proportionally reducing the other four. No manual update needed. The first `:grade` run after upgrade writes the normalized 5-dim weights.
- **`injectionResistance` column is omitted for pre-v0.4 state files.** If `audit.json` has no `injectionResistance` in `auditGrade.perPrompt.dimensions`, the audit report renders `—` in that column. No error.
- **`--inject-attacks` is opt-in.** Existing `:eval` invocations without the flag are unchanged.

---

## v0.3.0 — 2026-05-29

Per-dimension scoring, composite grades, monotonic baseline regression tracking, and creative prompt discovery.

**New commands:**
- `/vibe-prompt:grade` — synthesizes audit + latest eval scores into per-prompt + app composite grades via weighted average across 4 dimensions. Tracks each prompt's best-ever score as the monotonic baseline: improvements advance it, regressions flag with ⚠ without resetting the bar. Accepts `--accept-regression` to advance baseline manually when a score drop is intentional.
- `/vibe-prompt:iterate` — creative discovery of new prompts your app could add. Reads inventory + audit findings + app domain (detected via CLAUDE.md → vibe-tool artifacts → package metadata → brief interview as last resort), dispatches one creative-divergent LLM call (~$0.02, Haiku at temperature 0.9), returns 3-5 suggestions with purpose, target persona, example output shape, and handoff hints to `/vibe-cartographer:scope` or `/vibe-iterate:feature-add`.

**Scoring extensions:**
- `:audit` and `:eval` now produce per-prompt scores on 4 dimensions: schema tightness, persona consistency, instruction clarity, token efficiency. Each 1-10.
- Composite per-prompt = weighted average of 4 dimension scores (default equal weights; user-overridable at `.vibe-prompt/grade/weights.json`).
- App composite = average of per-prompt composites across the full inventory.
- Agent proactively suggests weight overrides when a dimension is brand-load-bearing (e.g., 4+ F2 findings → suggest persona-consistency 2× weight).

**LLM-judge calibration patterns (all applied together on `:eval`'s judge layer):**
- SWRS structure: judge emits Strengths, Weaknesses, Reasoning before Score — reduces middling-score bias.
- Long CoT: judge walks analysis step-by-step per dimension before committing to scores — reduces self-preference bias.
- Swap-and-Discard: each prod-vs-baseline comparison runs twice (swapped order); position-bias ties are discarded. Tie rate > 30% friction-logged as `swap-and-discard-tie-rate-over-30pct`.
- Verbosity penalty: judge explicitly instructed to penalize unnecessary elaboration — "quality is not length."

**Monotonic baseline discipline:**
- `:grade` tracks "best score so far" per prompt — never the most recent run.
- Improvements advance the baseline; regressions flag without advancing backward.
- Designed to surface drift without letting it become normal. The bar only moves up.

**Cross-plugin architecture note:**
- `:iterate`'s "creative discovery from inventory + domain signals" pattern is reusable architecture. The domain-detection cascade (CLAUDE.md → vibe-tool artifacts → package metadata → interview) and the creative-divergent dispatch pattern are documented in `skills/iterate/references/` for vibe-iterate v.NEXT to lift as `:feature-add-ai` (working name). Cross-plugin reuse is the intent, not a fork concern.

**6 new friction triggers:**
- Grade: `weight-override-suggested-and-rejected` (low), `regression-flagged` (high), `regression-flagged-and-accepted-as-baseline` (medium), `composite-score-flat-after-fix` (medium), `swap-and-discard-tie-rate-over-30pct` (medium).
- Iterate: `iterate-suggestion-implemented` (high), `iterate-suggestion-dismissed-as-off-domain` (medium).

**Validation (Celestia3 round-trip — design-time):**
- Round-tripped on Celestia3 `natal_interpretation` namespace. Persona-consistency on `natal_interpretation` expected to drag app composite into the 60-75 range due to the Pilgrim contradiction (the F2 finding from v0.1 now scores numerically — validates that scoring catches what the rubric flags qualitatively).
- `:iterate` expected to propose 3+ from ground-truth list: horary, progressed chart, solar return, composite chart, tarot spreads, remediation rituals.

**v0.4+ candidates queued:**
- Prompt-injection vulnerability grading: vibe-sec audits app-level injection surface; vibe-prompt should cover prompt-content-level security (new family composition gap, not yet addressed by either plugin).
- Auto-handoff from `:iterate` suggestions directly into `/vibe-cartographer:scope` (currently requires manual copy-paste).
- App-callable eval endpoint pattern: expose `:eval` as a callable from CI rather than a pure conversational command.
- Value-type-drift mechanical check: catch when a prompt's output schema declares `string` but the actual output is consistently returning `array` (static type-drift, detectable without LLM-judge).

---

## v0.2.0 — 2026-05-29

Behavioral testing and model-news radar, re-homed from the brief standalone Vibe-Eval design into vibe-prompt step-commands.

**New commands:**
- `/vibe-prompt:eval` — runs prompts against the prod model + in-session Claude baseline (drift mode) or a candidate model (upgrade-test mode). Surfaces semantic drift via mechanical comparator + LLM-judge. Every judge finding ships with an evaluator-drift footer. Cost-gated with pre-run estimate + confirm.
- `/vibe-prompt:radar` — checks vendor changelogs and model release pages for new models, deprecations, and pricing changes relevant to your stack. Zero LLM cost.

**Behind the scenes:**
- `first-run-setup` SKILL: one-time onboarding for eval — captures composer pattern, detects agent identity, sets cost ceiling, writes `.vibe-prompt/eval/{config,composer,agent}.json`.
- Vendor-clients abstraction: `GeminiClient` via curl + AI Studio API key or OAuth Bearer. `REFERER` header set for AI Studio free-tier compatibility.
- Bare router extended to 5 state branches: scan → audit → eval → radar-refresh → full posture. Each branch hands off to the appropriate command with a cost/impact summary.
- `evolve-prompt` loop extended: reads eval-side and radar-side friction (cost-ceiling hits, evaluator-drift dismissals, stale-radar events) alongside scan/audit friction. Single evolution loop for all four commands.

**Env var naming:**
- `VIBE_PROMPT_GEMINI_API_KEY` — NOT the generic `GEMINI_API_KEY`. Namespaced to prevent pickup by Firebase tooling or other Gemini-stack apps in the same shell.

**Validation (Celestia3 round-trip):**
- Round-tripped on Celestia3 `natal_interpretation` prompt. Real cross-vendor drift detected: Pilgrim character reference leaked in Gemini-2.5-flash output; in-session Claude baseline honored the prohibition. 5 LLM-judge findings produced with cross-vendor evaluator-drift footer. Cost $0.000198. Run aborted cleanly within $2.00 ceiling.

**Architectural note:**
Behavioral capabilities were briefly designed as a standalone plugin (Vibe-Eval solo repo, `C:/Users/estev/Projects/Vibe-Eval`) before being re-homed into vibe-prompt step-commands. The solo repo served as the design surface; the migration (Phases 1–8) moved all content into vibe-prompt with substitutions applied. Vibe-Eval solo repo is now archived.

---

## v0.1.0 — 2026-05-28

Initial release. Static prompt audit for vibe-coded apps.

**Commands:**
- `/vibe-prompt:scan` — inventory every prompt site (registry + inline)
- `/vibe-prompt:audit` — flag the 7 structural smells (F1-F7)
- `/vibe-prompt` — state-aware bare router
- `/vibe-prompt:evolve-prompt` — L3 self-evolution

**Stack coverage:** TypeScript/JavaScript and Python.

**Validation:** round-tripped against Celestia3 (Next.js + Firebase + Gemini). Scan found 14 prompt sites (6 registry-tracked + 8 inline) across 8 distinct personas. Audit fired 6 of 7 smells (F1-F6); F7 correctly did NOT fire because ChatService.ts uses registry-fetched prompts. The plugin caught three findings the manual cowpath audit missed: corrected F6 occurrence count, surfaced a TarotSpread.tsx voice contradiction, and detected a synastry templating mismatch.

**Known v0.1 limitations (queued for v0.2):**
- No dead-code / orphaned-prompt smell.
- F4 doesn't flag call-site `.replace()` vars that drift from the registry entry's `templatedVars`.
- No detection of conditional persona overrides (runtime branches that inject voice changes).
- F2 trace depth is one hop (global directive → task prompt).
