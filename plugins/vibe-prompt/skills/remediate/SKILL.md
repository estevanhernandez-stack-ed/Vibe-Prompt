---
name: vibe-prompt:remediate
description: This skill should be used when the user says "/vibe-prompt:remediate", "fix my prompts", "apply the audit recommendations", "remediate findings", or wants to close the audit → fix loop. Reads `.vibe-prompt/state/audit.json` + (optional) latest `run-result.json` + `inventory.json` + `composer.json`; generates per-finding diffs via category-mapped templates (A/B/C); routes by confidence (≥0.70 stage in `.vibe-prompt/remediate/pending/`, <0.70 inline-only); a bare run stages and writes nothing to source; `--auto-apply` writes diffs at ≥0.90 confidence and nothing below, with backup; supports backup + rollback, F12 handoff banner, per-finding interactive review.
---

# vibe-prompt:remediate

Load `vibe-prompt:guide` first. Then load `references/fix-categories.md`,
`references/confidence-rubric.md`, `references/delimiter-naming.md`,
`references/diff-patch-helpers.md`, `references/rollback-workflow.md`,
(v0.6+) `references/voice-frame-detection.md`, and (v0.7+)
`references/migration-templates.md` + `references/consolidation-rules.md`.

This is the sixth step-command in the vibe-prompt pipeline — it closes the gap between
"the audit told us what's wrong" and "the prompts are actually fixed." Confidence-routed
like `/vibe-sec:fix`, with structural-edit-aware staging.

## Inputs

| Input | Required | Notes |
|---|---|---|
| `.vibe-prompt/state/audit.json` | REQUIRED | Produced by `/vibe-prompt:audit`. Validated against `audit.schema.json`. |
| `.vibe-prompt/state/inventory.json` | REQUIRED | Produced by `/vibe-prompt:scan`. Source of truth for prompt locations + var origin. |
| `.vibe-prompt/eval/composer.json` | OPTIONAL | When present, Category A confidence floors at 0.92; absent floors at 0.80. |
| `.vibe-prompt/eval/state/run-*.json` (latest) | OPTIONAL | Eval signal informs which findings already correlate with regression. |
| `.vibe-prompt/config/remediate-thresholds.json` | OPTIONAL | User overrides for auto-write + stage thresholds. |
| `--apply-pending <findingId>` | OPTIONAL | Apply a previously-staged diff after review. |
| `--reject-pending <findingId>` | OPTIONAL | Delete a staged diff; friction-log `staged-fix-rejected`. |
| `--rollback <ISO-timestamp>` | OPTIONAL | Restore files from a backup batch. |
| `--interactive` | OPTIONAL | Per-finding `y/n/skip` review of each Category A + C diff. Each diff is shown in full before its question. `y` writes that one diff to source, with backup; `skip` stages it; `n` drops it. Cannot be combined with `--auto-apply`. |
| `--auto-apply` | OPTIONAL | CI mode — bypasses the user gate and writes diffs at ≥0.90 confidence and nothing below. Each diff is printed in full before it is written. Without this flag a run writes nothing to source, except a diff the user answers `y` to under `--interactive`. |
| `--skip-f12` | OPTIONAL | Suppress the F12 handoff banner for this run. |
| `--apply-contradictions` | OPTIONAL | Opt-in to auto-write Category B diffs (voice contradictions). Takes effect only together with `--auto-apply`; on its own these diffs still stage. |
| `--apply-voice-frame-fixes` | OPTIONAL | v0.6+. Opt-in to auto-write Category B `voice-frame-rewrite` sub-category diffs. Without this flag, voice-frame diffs always stage even at ≥0.90 confidence. Independent of `--apply-contradictions`. Takes effect only together with `--auto-apply`. |
| `--auto-handoff-vibe-sec` | OPTIONAL | v0.6+. When F12 critical fires, invoke `/vibe-sec:audit` automatically via the Skill tool (scope: `user-input-boundary`). Default is the v0.5 banner-only behavior. Falls back to banner if vibe-sec is not installed. |
| `--apply-inline-to-registry` | OPTIONAL | v0.7+. Opt-in to Category D-1 (F1 inline-to-registry migration). D-1 is per-call-site independent — each inline bypass site migrates independently. Without flag, D-1 diffs stage regardless of confidence. With flag, normal confidence routing applies (auto-write at ≥0.90, and only under `--auto-apply`). |
| `--apply-typed-renderer` | OPTIONAL | v0.7+. Opt-in to Category D-2 (F4 typed-renderer migration). D-2 touches the registry interface + every interpolation call site. Without flag, D-2 diffs stage regardless of confidence. |
| `--apply-model-consolidation` | OPTIONAL | v0.7+. Opt-in to Category D-3 (F6 model-consolidation migration). D-3 only fires when N ≥ 3 occurrences of the same hardcoded model id; for monorepo apps, emits per-workspace config files when models differ across workspaces. Without flag, D-3 diffs stage regardless of confidence. With flag and `--auto-apply`, auto-write applies at ≥0.88 (D-3's confidence floor). |

## Workflow

### 1. Read state

Start `session-logger`. Read and validate `.vibe-prompt/state/audit.json` against
`audit.schema.json`. Read `.vibe-prompt/state/inventory.json` and validate against
`inventory.schema.json`. Read `.vibe-prompt/eval/composer.json` if present (validates
against `composer.schema.json`). Read latest `.vibe-prompt/eval/state/run-*.json` if
present.

If `audit.json` missing, instruct user to run `/vibe-prompt:audit` first and exit.

Read `.vibe-prompt/config/remediate-thresholds.json` if present; otherwise use defaults
(autoApplyThreshold 0.90, stageThreshold 0.70, backupRetentionDays 30).

### 2. Group findings by fix category

Walk `audit.json.findings`. Map each finding to a fix category per
`references/fix-categories.md`:

- **Category A — Composer-level additions** → F9 findings
- **Category B — Contradiction removal** → F2 findings
- **Category C — Defense addition** → F10 and F11 findings; F12 high-severity (confidence-degraded) fallback
- **Category D — Migration templates (v0.7)** → F1 (D-1 inline-to-registry), F4 (D-2 typed-renderer), F6 (D-3 model-consolidation). See `references/migration-templates.md` for diff templates + per-sub-category confidence and routing.
- **F12 critical** → handoff banner only, NOT proposed (see §F12 handoff below)
- **Other findings (F1b, F3, F5, F7)** → inline recommendation only (deferred to future versions)

Skip findings already flagged `originFilteredOut: true` in the audit (system-injected
vars; not user-controlled — no Category C target).

### 3. Generate proposed diff + score confidence

**v0.6 voice-rule extraction (Category B prerequisite).** Before generating
Category B diffs, run a voice-rule extraction pass against the global-directive
layer (per `composer.json.layers[]` where `type === "global-directive"`). The
extraction reads the directive content and returns:

- `bans` — explicit bans pulled by regex (`(?i)never (use|say|call|address)`,
  `(?i)not (a|the) X`, `(?i)avoid X`, `(?i)don'?t (use|say|address)`) plus
  implied bans projected by persona-affirmation patterns
- `positive guidance` — persona affirmations (`(?i)plain (modern|simple) language`,
  `(?i)contractions`, `(?i)warm.{1,30}friend`, `(?i)second person`,
  `(?i)conversational`, `(?i)direct`) — each affirmation projects an implied ban
  for the contradicting voice frame (e.g. plain modern language bans archaic)
- `globalConfidence` — mean of per-rule confidences (0-1)

Each extracted rule carries a `confidence` value derived from the matching pattern's
table in `references/voice-frame-detection.md` § "Voice-rule extraction from
global directive". Confidence per rule informs which voice-frame contradictions
are actionable in step 3b.

When `globalConfidence < 0.6`, friction-log
`category-b-voice-frame-detection-confidence-low` (medium) and SKIP the
voice-frame sub-category for this run — too noisy to act on. Banned-phrase
Category B (v0.5 behavior) continues unaffected.

When the global-directive layer is absent or empty, voice-rule extraction
returns zero rules; the voice-frame sub-category silently skips.

**v0.6 voice-frame phrase detection (Category B sub-category split).** After
voice-rule extraction, scan task prompt content for voice-frame phrase clusters
using the three pattern families documented in `references/voice-frame-detection.md`:

1. **Archaic vocabulary** — regex on known archaic patterns ("thou", "verily",
   "ancient", "veil", "mercury", "prophetic", "quatrain", "Fellow").
2. **Ritualistic framing** — phrases that frame the LLM as a sacred act
   ("the cosmos", "the divine", "the source", "sacred reading", "revealed unto").
3. **Capitalized abstract nouns** — `the Pilgrim`, `the Way`, `the Source`,
   `the Path`, `the Seeker`, `the Truth of ...`.

Each match emits a `{phrase, location, banSource}` triple. `phrase` is the
literal text matched; `location` is `{file, line, columnStart, columnEnd}` from
the inventory/registry locator; `banSource` is the extracted voice rule whose
ban (explicit or implied) the phrase contradicts.

Aggregate the triples into a `voiceFrameContradictions` array on the audit
finding (per `audit.schema.json` v0.6 extension). The audit emits the array;
:remediate consumes it to drive Category B sub-category routing in step 3a.

**Fixture coverage anchor.** The Celestia3 natal_interpretation prompt is the
canonical fixture: "quatrain-style narrative", "shattering of the veil", "ancient
dust", "mirrors of mercury", "prophetic shadows" all match the archaic-vocabulary
patterns above, each mapping its `banSource` to either an explicit ban or the
"plain modern language" persona-affirmation implied ban.

Voice-frame findings inside code fences, `[BRACKETS]` blocks, or templated vars
are suppressed (those are structural markup, not voice). The locator step
consults `inventory.json` to identify these structural zones.

**v0.6 Category B sub-category routing.** Each Category B diff emits a
`subCategory` field per `remediate-result.schema.json` v0.6 extension:

- F2 evidence with a direct banned-phrase match → `subCategory: "banned-phrase-removal"`,
  confidence 0.75 (v0.5 default). Routes per v0.5: stages by default; auto-write
  requires `--auto-apply` + `--apply-contradictions` opt-in + confidence ≥0.90.
- `voiceFrameContradictions` triples in the finding → one
  `subCategory: "voice-frame-rewrite"` diff per triple. Confidence 0.65 — ALWAYS
  stages by default, even at confidence ≥0.90. Auto-write requires the
  `--apply-voice-frame-fixes` opt-in flag (independent of `--apply-contradictions`).

Both sub-categories can produce separate diffs on the same prompt in the same
:remediate run. Their pending files use distinct findingIds and stage
independently. See `references/fix-categories.md` § "v0.6 — Category B
sub-categories" for the full routing table.

For each grouped finding:

1. Locate the target file + range using:
   - Category A: `composer.json.layers[]` → identify master-directive composer file + line
     where `masterSystemInstruction` is assembled
   - Category B: `audit.findings[].evidence.promptLocation` → registry entry or inline
     prompt file:line
   - Category C: `audit.findings[].evidence.promptLocation` plus
     `inventory.inlinePrompts[].templatedVars[]` to know which user-var to wrap

2. Generate the diff body using the category-specific template from
   `references/fix-categories.md`. Substitute concrete values:
   - Category A: detect `currentDateExpr` from existing patterns in the composer file
     (`new Date().toISOString().split('T')[0]`, `dayjs().format('YYYY-MM-DD')`); fall
     back to vanilla `new Date().toISOString().split('T')[0]`
   - Category B: pull banned phrases from F2 evidence; apply find-and-rephrase rules
   - Category C: pull user-var name from F10 evidence; derive delimiter name per
     `references/delimiter-naming.md`

3. Score confidence per the 5-dimension rubric in `references/confidence-rubric.md`:
   locate-confidence (0.30) + diff-shape (0.25) + voice-risk (0.20) + schema-impact (0.15)
   + version-bump (0.10). Weighted-average to a single 0-1 confidence.

**v0.7 Category D generation.** For F1 / F4 / F6 findings, generate a migration
diff per `references/migration-templates.md`:

- **D-1 inline-to-registry (F1).** Locate every inline systemInstruction literal
  at call sites via `audit.findings[].evidence.callSiteLocations`. For each call
  site, generate a two-file diff: (1) registry entry append with auto-derived
  id, (2) call-site replacement with `getPrompt(id)` invocation + import
  injection if absent. Each call site emits its OWN D-1 diff — per-call-site
  independent. Multiple D-1 diffs may exist for the same finding-id list.
  Confidence default 0.85; floors at 0.70 when registry file isn't detected.
  Emits `migrationKind: "D-1-inline-to-registry"` and `findingCategory: "D-1"`.

- **D-2 typed-renderer (F4).** Locate the registry file via inventory.json.
  Generate a three-file diff: (1) extend each registry entry with
  `requiredVars: string[]` derived from `{{var}}` markers in content, (2) emit
  `renderPrompt(id, vars)` helper at `src/lib/prompts/render.ts` (or
  app-conventional fallback path) that throws on missing var, (3) update every
  interpolation call site to use the renderer. Confidence default 0.75. Emits
  `migrationKind: "D-2-typed-renderer"` and `findingCategory: "D-2"`.

- **D-3 model-consolidation (F6).** Locate every occurrence of the duplicated
  model id via `audit.findings[].evidence.occurrences`. Below threshold N=3,
  D-3 does NOT fire (stays inline-only). At N≥3, generate an (N+1)-file diff:
  (1) new `src/config/ai.ts` exporting `DEFAULT_MODEL = "<model-id>"`, (2) each
  occurrence replaced with `DEFAULT_MODEL` import. For monorepo apps
  (workspaceKind `npm-workspaces` / `nested-projects`): emit per-workspace
  config files when models differ across workspaces; emit a single shared
  config at `packages/config/ai.ts` when models match across workspaces.
  Confidence default 0.88; voice-risk 1.0. Emits
  `migrationKind: "D-3-model-consolidation"` and `findingCategory: "D-3"`.

Category D diffs do NOT consolidate — each finding emits its own diff even when
multiple findings target the same file. (F10+F11(+F12-high) consolidation in
`references/consolidation-rules.md` is the only consolidation path.)

### 3.5. Consolidation step (v0.7)

This consolidation step runs AFTER per-finding diff generation (§3) and BEFORE
routing by confidence (§4). The consolidation step folds clusters of findings
that share the same call site into ONE consolidated Category C diff per
`references/consolidation-rules.md`.

**Trigger.** Two or more of {F10, F11, F12-high} fire on the **same prompt +
same call site** (matched via `evidence.promptLocation`). Multi-composer apps
also require matching `composerIdentifier` (different composers do NOT
consolidate even when promptLocation strings collide).

**Consolidation shape.**

- F10 + F11 on same call site → ONE consolidated Category C diff. The diff
  carries the F10 defense block (closes F10) + defense-in-depth phrases inside
  the same paragraph (closes F11). The pending file's front-matter carries
  `consolidatedFindingIds: ["F10-...", "F11-..."]`.
- F10 + F11 + F12-high on same call site → ONE consolidated diff. Same shape
  as F10+F11 PLUS a commented note inside the diff body explaining that the
  F12-high composition restructure was deferred. `consolidatedFindingIds`
  lists all three.
- F10 on call site A + F11 on call site B → NO consolidation (different call sites). Two separate diffs emit, each tracking its own finding.
- F10 + F11 + F12-critical → consolidation does NOT apply. F12-critical takes
  the auto-handoff path (`--auto-handoff-vibe-sec` flag invokes vibe-sec) and
  the Category C defense is NOT the right fix for F12-critical. F10/F11 may
  still consolidate with each other; F12-critical handoff emits separately on
  the same run-result.

**Result file shape.** `remediate-result.json` populates a top-level
`consolidatedDiffs[]` array. Each entry references the pending diff path,
the cluster's `findingIds`, and a one-line rationale. See
`remediate-result.schema.json` v0.7 extension for the field definition.

**Friction trigger.** Each successful consolidation logs
`consolidated-diff-closes-multiple-findings` (positive) per the friction
catalog.

The consolidation step ordering matters: consolidation runs BEFORE routing so
the single consolidated diff carries the cluster's weighted confidence (the
mean of the cluster's per-finding confidences, weighted by diff-impact). The
routing decision then applies to ONE diff instead of multiple.

### 4. Route by confidence

Apply the routing thresholds (override-aware):

| Confidence | Bare run (default) | With `--auto-apply` |
|---|---|---|
| ≥ 0.90 | **stage** to `.vibe-prompt/remediate/pending/<finding-id>.diff` | **auto-write** to source file with backup |
| 0.70 – 0.89 | **stage** to `.vibe-prompt/remediate/pending/<finding-id>.diff` | **stage** to `.vibe-prompt/remediate/pending/<finding-id>.diff` |
| < 0.70 | **inline-only** — emit recommendation text only, no file action | **inline-only** — emit recommendation text only, no file action |

**A bare run writes nothing to source, at any confidence.** A fix reaches a source
file on three paths only: `--auto-apply`; the user's `y` to that one diff on an
`--interactive` run; or `--apply-pending <findingId>` on a diff that was staged
earlier. On every path the diff's full body is shown before the write (§6).

**Category B override:** Category B always stages by default regardless of confidence.
Auto-write requires `--apply-contradictions` opt-in on top of `--auto-apply`
(voice-drift risk is non-trivial).

**Category D override (v0.7):** Category D-1, D-2, D-3 ALWAYS stage by default
regardless of confidence — even at ≥0.90 — because the diffs touch architecture
surfaces (registry shape, helper signatures, shared config). Auto-write requires
`--auto-apply` plus the corresponding opt-in flag:

| Sub-category | Flag | Threshold once flagged |
|---|---|---|
| D-1 inline-to-registry | `--apply-inline-to-registry` | ≥0.90 (normal) |
| D-2 typed-renderer | `--apply-typed-renderer` | ≥0.90 (normal) |
| D-3 model-consolidation | `--apply-model-consolidation` | ≥0.88 (D-3's confidence floor) |

The three Category D flags are independent — passing one does NOT enable
another.

**`--auto-apply` semantics:** CI mode. `--auto-apply` writes diffs at ≥0.90
confidence and nothing below, without the user gate: every Category A + C diff at
≥0.90 writes. Category B still stages unless `--apply-contradictions` is ALSO
passed. Category D still stages unless the corresponding `--apply-*` flag is
ALSO passed. The one category-specific threshold is D-3's, declared by its own
flag: with `--apply-model-consolidation` ALSO passed, D-3 diffs write at ≥0.88.
No category flag writes anything on its own: without `--auto-apply` its diffs
stage like every other diff.

**`--interactive` semantics:** the user decides, one diff at a time. Each
Category A + C diff at or above the stage threshold (0.70) is shown in full and
asked about on its own. `y` writes that one diff to source, after backup; `skip`
stages it; `n` drops it. A `y` covers the diff just shown and no other, and the
confidence band does not gate it: the user has read the change they are
approving. Category B and Category D diffs are not asked about and stage, as on
a bare run, whatever category flags were passed. The answer has to come from the
user: with nobody there to answer, stage every diff and write nothing.
`--interactive` and `--auto-apply` contradict each other (one asks before every
write, the other never asks): when both are passed, say so and stop before
generating anything.

### 5. Present plan + user gate

Render the summary banner:

```
═══ Vibe-Prompt remediate ═══
Total findings: N
  Category A (composer):       <a> diffs (avg conf <ac>)
  Category B (contradiction):  <b> diffs (avg conf <bc>)
  Category C (defense):        <c> diffs (avg conf <cc>)

Routing (this run writes nothing to source):
  Stage (≥0.70):       <st> diffs, <aw> of them at ≥0.90
  Inline-only (<0.70): <il> diffs

F12 handoffs emitted: <f12>

Default action: stage and review (no auto-write).
Pass --auto-apply to write diffs at ≥0.90 confidence and nothing below.
```

On an `--auto-apply` run the Routing block reads as below, and the two
`Default action` / `Pass --auto-apply` lines are dropped:

```
Routing (--auto-apply writes diffs at ≥0.90 confidence and nothing below):
  Auto-write (≥0.90):  <aw> diffs, each printed in full before it is written
  Stage:               <st> diffs
  Inline-only (<0.70): <il> diffs
```

On an `--interactive` run the Routing block reads as below, and the two
`Default action` / `Pass --auto-apply` lines are dropped:

```
Routing (--interactive writes only the diffs you answer y to, one at a time):
  Ask (Category A + C, ≥0.70): <ask> diffs, each shown in full before its question
  Stage (Category B + D):      <st> diffs
  Inline-only (<0.70):         <il> diffs
```

Then ask the user:
- Bare run: `Stage these <st> diffs for review? Nothing is written to source. (y/n)` — a confirmation to stage, not to write. `y` stages them (§6); `n` stages nothing. Writing a staged diff is a separate, later step: review it, then `--apply-pending <findingId>`.
- `--interactive` run: per-finding `y/n/skip` for each Category A + C diff. Show that diff's full unified-diff body before asking. `y` writes that one diff to source, after backup (§6), before the next question; `skip` stages it; `n` drops it, neither written nor staged. A `y` covers the diff just shown and no other. Never answer for the user.
- `--auto-apply` run: no question; the gate is bypassed.

### 6. Apply or stage

On a bare run there are no auto-write diffs: go straight to the staged diffs
below. On an `--auto-apply` run, or at the first `y` of an `--interactive` run,
create the backup batch dir: `.vibe-prompt/remediate/backup/<ISO-timestamp>/` (one
batch per run). For each auto-write diff, and for each diff the user answers `y`
to under `--interactive`:
1. Print the diff's full unified-diff body. No source write happens before the diff
   itself has been shown; counts and average confidence are not enough. Under
   `--interactive` the diff was shown with its question, so this step is already
   done.
2. Copy target file → `<backup-batch>/<relative-source-path>.bak` (preserves
   directory structure).
3. Apply diff via line-context match (see `references/diff-patch-helpers.md`). On
   conflict, skip + friction-log `auto-write-conflict`. Under `--interactive`,
   tell the user the diff did not apply and stage it instead.
4. Log the apply event to `.vibe-prompt/remediate/state/runs.jsonl` (see §State files
   below).

For each staged diff (under `--interactive`: each `skip`, plus every Category B
and D diff):
1. Write to `.vibe-prompt/remediate/pending/<finding-id>.diff` as YAML front-matter +
   unified-diff body. Front-matter validates against `pending-fix.schema.json`.
2. Log the stage event to `runs.jsonl`.

For inline-only diffs: emit the recommendation text in the banner; log to `runs.jsonl`
with action `inline-only`.

For each diff answered `n` under `--interactive`: no file action; log to
`runs.jsonl` with action `rejected`.

### 7. Post-apply guidance

For each applied diff (auto-write, or an `--interactive` `y`), append `postApplyRecommendation` to the dashboard:

> Re-run `/vibe-prompt:eval --prompts <promptId>` to confirm the fix moved the
> composite forward. Then `/vibe-prompt:grade` to update the monotonic baseline.

For staged diffs, the same recommendation lands in the pending file's
`postApplyRecommendation` front-matter field.

For Category A composer-level fixes: ALSO recommend a fresh `/vibe-prompt:audit` since
the global directive layer changed.

### 8. Friction-log

For each event below, append to `.vibe-prompt/state/friction.jsonl` via the friction
trigger catalog (see `friction-logger/references/friction-triggers.md`):

- User rejected an auto-write proposal, or answered `n` to a diff under `--interactive` → `staged-fix-rejected` (medium) → tune confidence rubric
- User rolled back an auto-applied diff → `auto-write-rolled-back` (high) → lower threshold OR tune category routing
- Composer.json absent and Category A fell back to 0.80 floor → `composer-auto-generation-confidence-low` (medium)
- After apply + re-eval, baseline advanced → `staged-fix-applied-and-eval-confirms-improvement` (positive)

End with `session-logger` terminal entry.

## F12 handoff banner

F12 critical findings: `:remediate` does NOT propose a fix. The decision is intentional
— composition-order is an architecture-level concern (which layer receives the user var,
relative to the system instruction layer), not a prompt-level edit. Proposing a diff
inside the prompt would mask the real issue. Instead, emit the handoff banner:

> F12 fired critical on `<promptId>`. Composition-order fixes belong upstream in your
> composer architecture (`<composerPath>`), not in this prompt. Run `/vibe-sec:audit`
> for app-level user-input boundary review, then decide whether to restructure the
> composer or scope the user var into a [DATA] block.

The `<composerPath>` placeholder is filled from `composer.json.layers[]`'s source-file
reference (or the audit finding's `evidence.compositionStackLocation` when composer.json
is absent). The `<promptId>` placeholder comes from `audit.findings[].evidence.promptId`.

The banner records to `runs.jsonl` with action `inline-only` and findingCategory `F12-handoff`
so the dashboard can surface the handoff even though no file was touched.

`--skip-f12` flag suppresses the handoff banner when the user is intentionally not
fixing F12 in this pass — useful when the user is iterating on Category A/C fixes and
wants to defer the composer restructure until later.

**F12 high-severity Category C fallback:** when F12 fires at `high` severity
(confidence-degraded due to missing or low-confidence composer.json — see audit step 4e),
Category C still proposes a defense block. Because severity is non-critical, the additive
defense is a reasonable intermediate fix: it hardens the prompt now without committing
to the composer restructure. The banner labels these proposals with
`note: "F12 high — intermediate Category C fix; composer restructure deferred"` so the
user knows the fix is provisional.

**Cross-plugin coordination.** The F10/F11 `handoffHint: "vibe-sec:audit"` annotations
(emitted by the audit) remain advisory after `:remediate` applies a Category C fix —
vibe-sec still cares about app-level boundary review even after the prompt-level defense
is added. `:remediate` does NOT auto-invoke vibe-sec by default (boundary respected); the
user chooses when to dispatch the handoff via the v0.6 `--auto-handoff-vibe-sec` opt-in
flag.

## v0.6 auto-handoff workflow (`--auto-handoff-vibe-sec`)

Default behavior (no flag): v0.5 banner-only handoff. The banner above emits and
:remediate does not invoke any other tool.

When `--auto-handoff-vibe-sec` is passed AND an F12 critical finding fires, the
workflow extends into an explicit auto-handoff branch:

### Step 1 — Availability check (Skill tool)

Before invoking, check whether the `vibe-sec:audit` Skill is available via the
Skill tool registry. The check uses the Skill tool's availability lookup — not
shell exec, not a plugin-config probe.

- **Available** → continue to step 2.
- **Not installed** → fall back to v0.5 banner-only behavior. Friction-log
  `auto-handoff-vibe-sec-unavailable` (medium). Do NOT block the rest of
  :remediate. Emit a one-line notice on the banner explaining the fallback.

### Step 2 — Invoke vibe-sec:audit via the Skill tool

Dispatch the `vibe-sec:audit` Skill with `--scope user-input-boundary` as the
argument. The Skill tool is the invocation channel — NOT direct shell exec, NOT
a curl/HTTP call, NOT a separate process. The Skill tool inherits Skill-tool
context (working directory, environment, permissions); no env vars are passed
explicitly.

If vibe-sec rejects the `--scope user-input-boundary` argument (older vibe-sec
versions, scope flag not yet supported), fall back to a full audit invocation
(no scope argument). Capture which path was taken into the handoff result file's
`scope` field (`"user-input-boundary"` or omitted on fallback).

### Step 3 — Capture vibe-sec exit code + findings

Read the Skill invocation's return value. Required captures:

- `exitCode` — vibe-sec's exit code: 0 = clean, 1 = findings present, 2 = tool
  error.
- `findings` — vibe-sec's findings array. Shape is owned by vibe-sec; vibe-prompt
  passes it through without merging into its own audit.json (boundary preserved).
- `version` — vibe-sec's reported version (semver string).

If the Skill invocation itself throws (Skill error, not tool error), friction-log
`auto-handoff-vibe-sec-unavailable` (medium) and fall back to banner.

### Step 4 — Write handoff result file

On successful invocation (exit code 0/1/2 all count as success of the
invocation — the EXIT CODE is what was captured, not whether vibe-sec found
issues), write the result file to
`.vibe-prompt/remediate/state/handoff-vibe-sec-<timestamp>.json`. The file
validates against `handoff-vibe-sec.schema.json` (v0.6 NEW schema). Required
fields:

```json
{
  "runId": "handoff-2026-06-15-1430",
  "timestamp": "2026-06-15T14:30:00Z",
  "triggeringFinding": "F12-oneirocriton-2026-06-15",
  "vibeSecVersion": "0.6.0",
  "vibeSecFindings": [],
  "exitCode": 0,
  "scope": "user-input-boundary"
}
```

`scope` is omitted when the fallback-to-full-audit path was taken.

### Step 5 — Update f12HandoffsEmitted on the run result

On the f12 handoff record inside `remediate-result.json`, populate:

- `autoHandoffInvoked: true`
- `vibeSecResultPath: ".vibe-prompt/remediate/state/handoff-vibe-sec-<timestamp>.json"`

These fields are optional per `remediate-result.schema.json`. When the flag is
absent (default), they stay absent — preserving v0.5 surface area for any
v0.5-era consumer.

### Step 6 — Friction-log

- `auto-handoff-vibe-sec-completed` (positive) on successful invocation,
  regardless of exit code (the handoff itself succeeded; findings or not is a
  separate question).
- `auto-handoff-vibe-sec-unavailable` (medium) on Skill-tool unavailability OR
  invocation throw.

vibe-sec's findings do NOT merge into vibe-prompt's audit.json or
remediate-result.json. The handoff file is the cross-reference artifact only.
This preserves the concern boundary (vibe-prompt owns prompt-content findings;
vibe-sec owns app-level boundary findings) while making the cross-reference
discoverable via the dashboard.

## State files

The `.vibe-prompt/remediate/` directory holds three persistent surfaces. All paths are
relative to the target app root.

### `.vibe-prompt/remediate/state/runs.jsonl` — append-only ledger

Every apply / stage / reject / rollback / inline-only event appends one JSON line.
Schema per entry:

```json
{
  "timestamp": "2026-05-30T09:00:00Z",
  "runId": "remediate-2026-05-30-0900",
  "action": "applied" | "staged" | "rejected" | "rolled-back" | "inline-only",
  "findingIds": ["F9-arithmancy_natal-2026-05-29"],
  "confidence": 0.94,
  "fileTouched": "src/lib/gemini.ts",
  "backupPath": ".vibe-prompt/remediate/backup/2026-05-30-0900/src/lib/gemini.ts.bak"
}
```

Append-only — never rewrite. The dashboard reads this to surface remediate history.

### `.vibe-prompt/remediate/backup/<ISO-timestamp>/` — per-batch backup dir

One subdirectory per remediate run that wrote at least one file. ISO timestamp matches
the `runId` minute precision (`YYYY-MM-DD-HHMM`). Mirrors the source tree:

```
.vibe-prompt/remediate/backup/2026-05-30-0900/
  src/
    lib/
      gemini.ts.bak
      ConfigService.ts.bak
```

`.bak` files are byte-for-byte copies of the pre-application source. Rollback restores
from these (see `references/rollback-workflow.md`).

Backups older than `remediate.backupRetentionDays` (config schema; default 30) MAY be
pruned by a future maintenance command; v0.5 does not prune automatically.

### `.vibe-prompt/remediate/pending/<finding-id>.diff` — staged fix file

YAML front-matter (validated against `pending-fix.schema.json`) + unified-diff body.
Front-matter fields:

```yaml
---
findingId: F2-natal_interpretation-2026-05-29
findingCategory: B
confidence: 0.75
targetFile: src/lib/ConfigService.ts
targetRange: L67-L102
backupPath: .vibe-prompt/remediate/backup/2026-05-30-0900/ConfigService.ts.bak
recommendationSource: audit-2026-05-29-1830
postApplyRecommendation: "Re-run /vibe-prompt:eval --prompts natal_interpretation to confirm Pilgrim leak no longer fires."
versionBumpRequired: true
suggestedVersion: "3.6.0"
stagedAt: "2026-05-30T09:00:00Z"
---
@@ -76,1 +76,1 @@
- 1. **THE REVELATION (The Prophecy):** A cryptic, poetic quatrain-style narrative that welcomes the Fellow Pilgrim to their path.
+ 1. **THE REVELATION (The Prophecy):** A cryptic, poetic quatrain-style narrative that welcomes {{name}} to their path. Address them in second person, per the global voice rule.
```

`--apply-pending <findingId>` reads this file, shows the diff's full body, applies the
diff, logs to `runs.jsonl`, and deletes the pending entry. `--reject-pending <findingId>` deletes the pending entry
and friction-logs `staged-fix-rejected`.

## Banner template

```
═══ Vibe-Prompt remediate ═══
Findings remediated:   <N>
  Applied (written):    <a>
  Staged:               <s>
  Inline-only:          <i>
  F12 handoffs:         <f>

Backup batch:   .vibe-prompt/remediate/backup/<timestamp>/
Pending dir:    .vibe-prompt/remediate/pending/
Ledger:         .vibe-prompt/remediate/state/runs.jsonl

Suggested next step: /vibe-prompt:eval --prompts <impactedPromptIds>
```

## Never

- Write to source on a bare run, at any confidence. A bare run stages. A fix reaches
  source only under `--auto-apply`, which writes diffs at ≥0.90 confidence and
  nothing below, by the user's `y` to that one diff on an `--interactive` run, or
  by `--apply-pending <findingId>` on a staged diff.
- Answer an `--interactive` question on the user's behalf, or treat one `y` as
  covering any diff other than the one just shown.
- Run with both `--interactive` and `--auto-apply`.
- Write to source before the diff's full body has been shown.
- Auto-write a Category B (contradiction-removal) diff without `--apply-contradictions`.
- Propose a Category C fix for a `system-injected` var (would be a non-bug fix).
- Propose ANY fix for an F12 critical finding — emit the handoff banner instead.
- Prune backup batches automatically in v0.5. Retention is policy-only for now.
- Mutate source files without writing the backup first. Order is: backup → apply →
  ledger entry.
