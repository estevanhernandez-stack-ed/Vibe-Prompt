"""
Review PP-1: a bare `:remediate` run stages every diff and writes nothing to
source.

Before this fix the gate banner said "Default action: stage and review (no
auto-write)" while the routing table auto-wrote every diff at or above 0.90 on
a bare run, and a bare `y` to "Proceed with the staged plan?" wrote source.
`--auto-apply` was described three ways.

These tests pin the corrected behaviour in every file that states it:

- the SKILL's routing table has no auto-write on a bare run
- the gate banner and the gate question agree with the table
- no category's routing default is auto-write
- every description of `--auto-apply` agrees: it writes diffs at >=0.90
  confidence and nothing below
- the diff itself is shown before any write
- no other statement of threshold routing omits `--auto-apply`
- `--interactive` is the one run where the user's own `y` writes: that one
  diff, shown in full first, backed up first, never together with
  `--auto-apply` (the builder's ruling of 2026-12-02 on this fix)
"""

import pathlib
import re
import unittest

PLUGIN_DIR = pathlib.Path(__file__).parent.parent.parent
REPO_DIR = PLUGIN_DIR.parent.parent
SKILLS_DIR = PLUGIN_DIR / "skills"
COMMANDS_DIR = PLUGIN_DIR / "commands"

REMEDIATE_SKILL = SKILLS_DIR / "remediate" / "SKILL.md"
REFERENCES_DIR = SKILLS_DIR / "remediate" / "references"
FIX_CATEGORIES = REFERENCES_DIR / "fix-categories.md"
MIGRATION_TEMPLATES = REFERENCES_DIR / "migration-templates.md"
CONFIDENCE_RUBRIC = REFERENCES_DIR / "confidence-rubric.md"
REMEDIATE_COMMAND = COMMANDS_DIR / "remediate.md"
GUIDE_SKILL = SKILLS_DIR / "guide" / "SKILL.md"
README = REPO_DIR / "README.md"

# The one description of --auto-apply. Every site that says what the flag does
# carries both halves.
AUTO_APPLY_THRESHOLD = re.compile(r"≥ ?0\.90")
AUTO_APPLY_NOTHING_BELOW = "nothing below"


def _read(path):
    return path.read_text(encoding="utf-8")


def _between(text, start, end):
    """Slice text from the first `start` up to the next `end` after it."""
    i = text.find(start)
    if i < 0:
        raise AssertionError(f"marker not found: {start!r}")
    j = text.find(end, i + len(start))
    if j < 0:
        raise AssertionError(f"end marker not found after {start!r}: {end!r}")
    return text[i:j]


def _table_rows(section):
    """Rows of the first Markdown table in section, as lists of cell strings."""
    rows = []
    started = False
    for line in section.splitlines():
        if line.startswith("|"):
            started = True
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if all(set(c) <= set("-: ") for c in cells):
                continue  # the |---|---| separator
            rows.append(cells)
        elif started:
            break
    return rows


def _fenced_blocks(section):
    return re.findall(r"```[^\n]*\n(.*?)```", section, flags=re.S)


def _markdown_files():
    files = sorted(SKILLS_DIR.rglob("*.md")) + sorted(COMMANDS_DIR.glob("*.md"))
    assert files, "no Markdown files found under skills/ and commands/"
    return files


def _blocks(text):
    """Paragraph-sized units: a table row or list item is its own unit, other
    lines join the unit above them until a blank line."""
    blocks = []
    current = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            if current:
                blocks.append(" ".join(current))
                current = []
            continue
        starts_unit = stripped.startswith("|") or re.match(r"^([-*]|\d+\.)\s", stripped)
        if starts_unit and current:
            blocks.append(" ".join(current))
            current = []
        current.append(stripped)
    if current:
        blocks.append(" ".join(current))
    return blocks


class TestRoutingTableHasNoBareRunAutoWrite(unittest.TestCase):

    def setUp(self):
        self.section = _between(
            _read(REMEDIATE_SKILL), "### 4. Route by confidence", "### 5."
        )
        self.rows = _table_rows(self.section)

    def test_table_has_bare_run_and_auto_apply_columns(self):
        header = self.rows[0]
        self.assertEqual(len(header), 3, f"routing table needs three columns: {header}")
        self.assertIn("Bare run", header[1])
        self.assertIn("--auto-apply", header[2])

    def test_no_bare_run_cell_auto_writes(self):
        for row in self.rows[1:]:
            self.assertNotIn(
                "auto-write",
                row[1].lower(),
                f"bare-run cell must not auto-write: {row}",
            )

    def test_top_band_stages_on_a_bare_run_and_writes_under_auto_apply(self):
        top = [r for r in self.rows[1:] if r[0].replace(" ", "").startswith("≥0.90")]
        self.assertEqual(len(top), 1, f"expected one ≥ 0.90 row, got {top}")
        self.assertIn("stage", top[0][1].lower())
        self.assertIn("auto-write", top[0][2].lower())

    def test_only_the_top_band_writes_under_auto_apply(self):
        for row in self.rows[1:]:
            if row[0].replace(" ", "").startswith("≥0.90"):
                continue
            self.assertNotIn(
                "auto-write",
                row[2].lower(),
                f"--auto-apply must write nothing below 0.90: {row}",
            )

    def test_section_says_a_bare_run_writes_nothing(self):
        self.assertIn("A bare run writes nothing to source, at any confidence.", self.section)

    def test_section_names_the_three_write_paths(self):
        para = _between(self.section, "**A bare run writes nothing to source", "\n\n")
        para = " ".join(para.split())
        self.assertIn("three paths only", para)
        self.assertIn("`--auto-apply`", para)
        self.assertIn("`y` to that one diff on an `--interactive` run", para)
        self.assertIn("--apply-pending <findingId>", para)
        self.assertIn("On every path the diff's full body is shown before the write", para)

    def test_category_flags_do_not_write_on_their_own(self):
        self.assertIn("No category flag writes anything on its own", self.section)


class TestGateBannerAndQuestionAgree(unittest.TestCase):

    def setUp(self):
        self.section = _between(
            _read(REMEDIATE_SKILL), "### 5. Present plan + user gate", "### 6."
        )
        self.bare_banner = _fenced_blocks(self.section)[0]

    def test_banner_still_states_the_default(self):
        self.assertIn("Default action: stage and review (no auto-write).", self.bare_banner)

    def test_bare_banner_routing_has_no_auto_write_line(self):
        routing = self.bare_banner[self.bare_banner.find("Routing"):]
        routing = routing[: routing.find("F12 handoffs")]
        self.assertNotIn("Auto-write", routing)
        self.assertIn("writes nothing to source", routing)
        self.assertIn("Stage", routing)

    def test_bare_question_is_a_confirmation_to_stage(self):
        self.assertIn("Stage these", self.section)
        self.assertIn("Nothing is written to source", self.section)

    def test_old_question_is_gone(self):
        text = _read(REMEDIATE_SKILL)
        self.assertNotIn("Proceed with the staged plan", text)
        self.assertNotIn("applies the routing as-is", text)

    def test_interactive_shows_the_diff_and_y_writes_that_one_diff(self):
        line = [
            l for l in self.section.splitlines() if l.startswith("- `--interactive` run")
        ]
        self.assertEqual(len(line), 1, "one --interactive bullet expected in the gate step")
        bullet = line[0]
        show = bullet.find("full unified-diff body")
        write = bullet.find("`y` writes that one diff to source, after backup")
        self.assertGreater(show, -1, "the diff is shown in full")
        self.assertGreater(write, -1, "`y` writes that one diff, after backup")
        self.assertLess(show, write, "the diff is shown before the question that writes it")
        self.assertIn("`skip` stages it", bullet)
        self.assertIn("`n` drops it", bullet)
        self.assertIn("covers the diff just shown and no other", bullet)
        self.assertIn("Never answer for the user", bullet)
        self.assertNotIn("`y` stages", bullet)

    def test_interactive_banner_does_not_claim_nothing_is_written(self):
        blocks = _fenced_blocks(self.section)
        interactive = [b for b in blocks if "--interactive" in b]
        self.assertEqual(len(interactive), 1, "one --interactive Routing block expected")
        self.assertIn("writes only the diffs you answer y to", interactive[0])
        self.assertNotIn("writes nothing to source", interactive[0])
        self.assertIn("Stage (Category B + D)", interactive[0])


class TestNoCategoryDefaultsToAutoWrite(unittest.TestCase):

    def test_category_a_routing_default_is_stage(self):
        section = _between(_read(FIX_CATEGORIES), "## Category A", "## Category B")
        self.assertIn("**Routing default:** stage", section)

    def test_no_reference_says_routing_default_auto_write(self):
        pattern = re.compile(r"\*\*Routing default:\*\*\s*\**auto-write", re.I)
        for path in sorted(REFERENCES_DIR.glob("*.md")):
            self.assertIsNone(
                pattern.search(_read(path)),
                f"{path.name} still says a routing default is auto-write",
            )

    def test_d3_routing_default_is_stage_in_migration_templates(self):
        text = _read(MIGRATION_TEMPLATES)
        section = text[text.find("## D-3 model-consolidation"):]
        self.assertIn("**Routing default:** **stage**", section)

    def test_rubric_routing_table_matches_the_skill(self):
        section = _between(_read(CONFIDENCE_RUBRIC), "## Routing thresholds", "## Worked example")
        rows = _table_rows(section)
        self.assertIn("Bare run", rows[0][1])
        self.assertIn("--auto-apply", rows[0][2])
        for row in rows[1:]:
            self.assertNotIn("auto-write", row[1].lower(), f"bare-run cell: {row}")


class TestAutoApplyDescriptionsAgree(unittest.TestCase):

    def assertCanonical(self, text, where):
        self.assertRegex(text, AUTO_APPLY_THRESHOLD, f"{where}: must name the ≥0.90 threshold")
        self.assertIn(AUTO_APPLY_NOTHING_BELOW, text, f"{where}: must say nothing below is written")
        self.assertNotIn("any confidence", text.replace("at any confidence", ""), where)

    def _line(self, text, prefix, where):
        lines = [l for l in text.splitlines() if l.startswith(prefix)]
        self.assertEqual(len(lines), 1, f"{where}: expected one line starting {prefix!r}")
        return lines[0]

    def test_skill_frontmatter_description(self):
        line = self._line(_read(REMEDIATE_SKILL), "description:", "SKILL frontmatter")
        self.assertIn("--auto-apply", line)
        self.assertCanonical(line, "SKILL frontmatter")
        self.assertIn("writes nothing to source", line)

    def test_skill_inputs_row(self):
        line = self._line(_read(REMEDIATE_SKILL), "| `--auto-apply` |", "SKILL inputs table")
        self.assertCanonical(line, "SKILL inputs table")

    def test_skill_semantics_paragraph(self):
        text = _read(REMEDIATE_SKILL)
        para = _between(text, "**`--auto-apply` semantics:**", "\n\n")
        self.assertCanonical(para, "SKILL --auto-apply semantics")

    def test_skill_banner_line(self):
        line = self._line(_read(REMEDIATE_SKILL), "Pass --auto-apply", "SKILL gate banner")
        self.assertCanonical(line, "SKILL gate banner")

    def test_skill_never_list(self):
        text = _read(REMEDIATE_SKILL)
        never = text[text.find("## Never"):]
        self.assertIn("Write to source on a bare run", never)
        self.assertCanonical(never, "SKILL Never list")
        self.assertNotIn("without explicit user\n  approval or `--auto-apply`", never)

    def test_command_description(self):
        line = self._line(_read(REMEDIATE_COMMAND), "description:", "command frontmatter")
        self.assertCanonical(line, "command frontmatter")
        self.assertIn("writes nothing to source", line)

    def test_command_body(self):
        body = _read(REMEDIATE_COMMAND).split("---", 2)[2]
        para = [b for b in _blocks(body) if b.startswith("**Default:**")]
        self.assertEqual(len(para), 1, "command body needs one **Default:** paragraph")
        self.assertCanonical(para[0], "command body")
        self.assertIn("writes nothing to source", para[0])

    def test_guide_confidence_routing(self):
        text = _read(GUIDE_SKILL)
        section = _between(text, "**Confidence routing.**", "**Backup + rollback.**")
        self.assertCanonical(section, "guide confidence routing")
        self.assertNotIn("≥ 0.90 → auto-write", section)
        self.assertNotIn("still to ASK before writing", section)

    def test_readme_routing(self):
        line = self._line(_read(README), "Routing:", "README routing line")
        self.assertCanonical(line, "README routing line")
        self.assertNotIn("≥0.90 auto-writes", line)

    def test_no_file_says_any_confidence(self):
        for path in _markdown_files() + [README]:
            for line in _read(path).splitlines():
                if "--auto-apply" in line:
                    self.assertNotIn(
                        "for any confidence",
                        line,
                        f"{path.name}: --auto-apply never writes below 0.90",
                    )


class TestDiffIsShownBeforeAnyWrite(unittest.TestCase):

    def setUp(self):
        self.text = _read(REMEDIATE_SKILL)

    def test_auto_apply_prints_the_diff_before_writing(self):
        section = _between(self.text, "### 6. Apply or stage", "### 7.")
        show = section.find("Print the diff's full unified-diff body")
        backup = section.find("Copy target file")
        apply_ = section.find("Apply diff via line-context match")
        self.assertGreater(show, -1, "the apply step must print the full diff")
        self.assertLess(show, backup, "the diff is printed before the backup copy")
        self.assertLess(backup, apply_, "backup still precedes apply")

    def test_bare_run_has_no_auto_write_diffs(self):
        section = _between(self.text, "### 6. Apply or stage", "### 7.")
        self.assertIn("there are no auto-write diffs", section)

    def test_apply_pending_shows_the_diff(self):
        line = [l for l in self.text.splitlines() if l.startswith("`--apply-pending <findingId>` reads")]
        self.assertEqual(len(line), 1)
        para = self.text[self.text.find(line[0]):]
        para = " ".join(para[: para.find("\n\n")].split())
        self.assertIn("shows the diff's full body", para)
        self.assertLess(para.find("shows the diff's full body"), para.find("applies the diff"))

    def test_never_write_before_the_diff_is_shown(self):
        never = self.text[self.text.find("## Never"):]
        self.assertIn("Write to source before the diff's full body has been shown", never)


class TestInteractiveWritesOnlyWhatTheUserApproves(unittest.TestCase):
    """`--interactive` is the one run where a person's `y` writes source. Every
    file that lists the ways a fix reaches source names it, and the rails
    around it are stated where the agent reads them."""

    def setUp(self):
        self.text = _read(REMEDIATE_SKILL)
        self.semantics = " ".join(
            _between(self.text, "**`--interactive` semantics:**", "\n\n").split()
        )

    def test_inputs_row_says_what_each_answer_does(self):
        rows = [l for l in self.text.splitlines() if l.startswith("| `--interactive` |")]
        self.assertEqual(len(rows), 1)
        self.assertIn("`y` writes that one diff to source, with backup", rows[0])
        self.assertIn("`skip` stages it", rows[0])
        self.assertIn("`n` drops it", rows[0])
        self.assertIn("Cannot be combined with `--auto-apply`", rows[0])

    def test_auto_apply_row_no_longer_claims_to_be_the_only_writer(self):
        rows = [l for l in self.text.splitlines() if l.startswith("| `--auto-apply` |")]
        self.assertNotIn("Without this flag a run writes nothing to source. |", rows[0])
        self.assertIn("except a diff the user answers `y` to under `--interactive`", rows[0])

    def test_one_y_covers_one_diff(self):
        self.assertIn("A `y` covers the diff just shown and no other", self.semantics)

    def test_only_category_a_and_c_are_asked_about(self):
        self.assertIn("Category A + C diff", self.semantics)
        self.assertIn(
            "Category B and Category D diffs are not asked about and stage", self.semantics
        )
        self.assertIn("whatever category flags were passed", self.semantics)

    def test_nobody_to_answer_means_nothing_is_written(self):
        self.assertIn(
            "with nobody there to answer, stage every diff and write nothing", self.semantics
        )

    def test_interactive_and_auto_apply_together_stop(self):
        self.assertIn("`--interactive` and `--auto-apply` contradict each other", self.semantics)
        self.assertIn("say so and stop before generating anything", self.semantics)

    def test_backup_precedes_an_interactive_write(self):
        section = _between(self.text, "### 6. Apply or stage", "### 7.")
        flat = " ".join(section.split())
        self.assertIn("at the first `y` of an `--interactive` run, create the backup batch dir", flat)
        self.assertIn("for each diff the user answers `y` to under `--interactive`", flat)
        batch = section.find("create the backup batch dir")
        backup = section.find("Copy target file")
        apply_ = section.find("Apply diff via line-context match")
        self.assertLess(batch, backup)
        self.assertLess(backup, apply_, "backup still precedes apply")

    def test_a_no_is_logged_and_touches_no_file(self):
        section = _between(self.text, "### 6. Apply or stage", "### 7.")
        flat = " ".join(section.split())
        self.assertIn(
            "For each diff answered `n` under `--interactive`: no file action; "
            "log to `runs.jsonl` with action `rejected`.",
            flat,
        )

    def test_never_list_names_the_interactive_rails(self):
        never = " ".join(self.text[self.text.find("## Never"):].split())
        self.assertIn("by the user's `y` to that one diff on an `--interactive` run", never)
        self.assertIn("Answer an `--interactive` question on the user's behalf", never)
        self.assertIn("Run with both `--interactive` and `--auto-apply`", never)

    def test_every_list_of_write_paths_names_interactive(self):
        # Each of these says how a fix reaches source; none may leave out the
        # one path where a person's `y` writes.
        command_body = " ".join(_read(REMEDIATE_COMMAND).split("---", 2)[2].split())
        default = _between(command_body, "**Default:**", "The opt-in flags below")
        guide = " ".join(
            _between(_read(GUIDE_SKILL), "**Confidence routing.**", "**F12 handoff.**").split()
        )
        rubric = " ".join(
            _between(_read(CONFIDENCE_RUBRIC), "## Routing thresholds", "## Worked example").split()
        )
        readme = _read(README)
        routing_line = [l for l in readme.splitlines() if l.startswith("Routing:")][0]
        loop_line = [l for l in readme.splitlines() if l.startswith("5. `/vibe-prompt:remediate`")][0]
        for where, text in (
            ("command body", default),
            ("guide", guide),
            ("confidence rubric", rubric),
            ("README routing line", routing_line),
            ("README loop step", loop_line),
        ):
            self.assertIn("--interactive", text, f"{where}: must name --interactive")
            self.assertRegex(text, r"`y`[^.]{0,40}writes|by a `y` under", f"{where}: must say a y writes")

    def test_no_file_still_says_interactive_only_stages(self):
        for path in _markdown_files() + [README]:
            text = _read(path)
            self.assertNotIn("`y` stages that diff", text, path.name)
            self.assertNotIn("two paths only", text, path.name)
            self.assertNotIn(
                "written only under `--auto-apply` or `--apply-pending`", text, path.name
            )


class TestNoStatementOfThresholdRoutingOmitsAutoApply(unittest.TestCase):
    """Sweep: any sentence-sized unit that says diffs auto-write at a threshold
    must also name `--auto-apply`, the only flag that makes a run write."""

    THRESHOLD_WRITE = re.compile(
        r"auto-writ\w*\**[^.;|]{0,60}?(≥|>=) ?0\.(90|88)"
        r"|(≥|>=) ?0\.(90|88)\**[^.;|]{0,30}?auto-writ"
        r"|auto-write applies",
        re.I,
    )
    # Statements that a diff does NOT auto-write need no flag named.
    NEGATED = re.compile(
        r"auto-write (disabled|threshold)|below (the )?(0\.90 )?auto-write|don't auto-write|no auto-write",
        re.I,
    )

    def test_every_threshold_write_statement_names_auto_apply(self):
        offenders = []
        for path in _markdown_files() + [README]:
            for block in _blocks(_read(path)):
                if not self.THRESHOLD_WRITE.search(block):
                    continue
                if "--auto-apply" in block:
                    continue
                if self.NEGATED.search(block) and not re.search(
                    r"(enables|unlocks?|opts? in to|opt-in to|flips? to|lifts?)[^.]{0,80}auto-writ", block, re.I
                ):
                    continue
                offenders.append(f"{path.relative_to(REPO_DIR)}: {block[:160]}")
        self.assertEqual(offenders, [], "threshold routing stated without --auto-apply:\n" + "\n".join(offenders))


if __name__ == "__main__":
    unittest.main()
