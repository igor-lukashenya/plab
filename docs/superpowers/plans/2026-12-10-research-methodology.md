# Research Methodology Page Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a per-research `docs/methodology.md` page and push users and agents to fill it in and follow it.

**Architecture:** A new MkDocs page with placeholder sections; an optional `make doctor` check that detects whether every section is still a placeholder; a reminder printed by `make init`; nudges in `CLAUDE.md`, the `new-case` skill, the README and the research playbook.

**Tech Stack:** Python 3 (stdlib, `unittest`), MkDocs, Markdown.

**Spec:** `docs/superpowers/specs/2026-12-10-research-methodology-design.md`

## Global Constraints

- Work on branch `feat/research-methodology`; commits follow Conventional Commits (`type(scope): subject`, ≤72 chars, no trailing period). Never `--no-verify`.
- The methodology check in `doctor.py` is **optional** (`required=False`): it must never make `make doctor` exit non-zero.
- `make new-case` must keep working with an empty methodology (no hard gate anywhere).
- The methodology content lives only in `docs/methodology.md`; other files link to it, never copy it.
- Headings, in order: `## Approach`, `## Case selection`, `## Procedure`, `## Evaluation`, `## Limits`.
- `make test` and `make build` (strict) must pass at the end of every task.

## Review Focus

1. `docs/methodology.md` missing (deleted or renamed by the user) → doctor reports `methodology` as missing with the fix text, does not crash. Test in Task 2.
2. A user fills some sections but leaves one as `-` → still reported as not filled. Test in Task 2.
3. A section containing only the prompt comment (the user deleted the `-` but wrote nothing) → not filled. Test in Task 2.
4. A filled section using `###` subheadings or bullet lists → counts as filled (only `## ` starts a new section). Test in Task 2.
5. File saved with CRLF line endings → same verdict as LF. Test in Task 2.

---

### Task 1: Methodology page, nav entry and definition link

**Files:**
- Create: `docs/methodology.md`
- Modify: `mkdocs.yml` (nav, after `Definition: research-definition.md`)
- Modify: `docs/research-definition.md` (intro line)
- Test: `tests/test_research_guide.py`

**Interfaces:**
- Produces: `docs/methodology.md` whose untouched template has, under each of the five `## ` headings, one single-line HTML comment prompt `<!-- ... -->` followed by a line containing only `-`. Task 2's placeholder detection relies on exactly this shape.

- [ ] **Step 1: Write the failing tests** in `tests/test_research_guide.py` (module-level `METHODOLOGY_SECTIONS = ["## Approach", "## Case selection", "## Procedure", "## Evaluation", "## Limits"]`):

```python
    def test_methodology_has_all_sections_in_order(self):
        text = read("docs/methodology.md")
        positions = [text.index(h + "\n") for h in METHODOLOGY_SECTIONS]
        self.assertEqual(positions, sorted(positions))

    def test_methodology_in_nav_after_definition(self):
        nav = read("mkdocs.yml")
        self.assertIn("Methodology: methodology.md", nav)
        self.assertLess(nav.index("research-definition.md"), nav.index("methodology.md"))

    def test_definition_points_to_methodology(self):
        self.assertIn("methodology.md", read("docs/research-definition.md"))
```

- [ ] **Step 2: Run to verify they fail**

Run: `python -m pytest tests/test_research_guide.py -v` (or `make test`)
Expected: the three new tests FAIL (file not found / assertion).

- [ ] **Step 3: Create `docs/methodology.md`**

`# Methodology`, then one intro paragraph: this page states *how* this research investigates, read by readers checking the findings and by agents before each case; fill it in before the first case alongside [Research Definition](research-definition.md); when the method changes, update this page and record the change as a `decision` note. Then each of the five headings with a one-line `<!-- ... -->` prompt and a `-` line. Prompt content per heading:
- Approach: the kind of study (case studies, comparative experiments, ...) and why it fits the question.
- Case selection: how cases are chosen, and what keeps the selection from favoring one outcome.
- Procedure: the steps to run one case, the tools and models used, and what the human and the agent each do.
- Evaluation: how results are judged against the success criteria and baseline, and who judges.
- Limits: known threats to validity (few cases, one environment, one person's judgment, ...).

- [ ] **Step 4: Add the nav entry and the definition link**

`mkdocs.yml`: `      - Methodology: methodology.md` on the line after `Definition: research-definition.md`.
`docs/research-definition.md`: extend the intro so it says the *how* goes in [Methodology](methodology.md); keep the existing `how-to-research.md` link.

- [ ] **Step 5: Verify**

Run: `make test && make build`
Expected: all tests pass; strict build succeeds.

- [ ] **Step 6: Commit**

```bash
git add docs/methodology.md docs/research-definition.md mkdocs.yml tests/test_research_guide.py
git commit -m "docs: add research methodology page"
```

---

### Task 2: Optional `methodology` check in `make doctor`

**Files:**
- Modify: `scripts/doctor.py`
- Test: `tests/test_doctor.py`

**Interfaces:**
- Consumes: the template shape from Task 1.
- Produces: `doctor.methodology_filled(path: Path) -> bool`; check name `"methodology"` appended to `CHECK_NAMES` and `SPECS` as `("methodology", False, "describe your method in docs/methodology.md")`; `default_probes` sets `"methodology": methodology_filled(ROOT / "docs" / "methodology.md")`.

- [ ] **Step 1: Write the failing tests** in `tests/test_doctor.py`, writing files into a `tempfile.TemporaryDirectory()`. Use a helper `page(*bodies)` that builds `"# Methodology\n\nIntro.\n\n"` plus `"## H{i}\n\n<!-- prompt -->\n{body}\n\n"` per body.

```python
    def test_methodology_template_is_not_filled(self):
        self.assertFalse(doctor.methodology_filled(ROOT / "docs" / "methodology.md"))  # shipped template

    def test_methodology_all_sections_written_is_filled(self):
        self.assertTrue(filled(page("Case studies.", "### Picks\n- three apps", "Steps.")))

    def test_methodology_one_placeholder_left_is_not_filled(self):
        self.assertFalse(filled(page("Case studies.", "-", "Steps.")))

    def test_methodology_prompt_only_is_not_filled(self):
        self.assertFalse(filled(page("Case studies.", "", "Steps.")))

    def test_methodology_crlf_same_verdict(self):
        self.assertTrue(filled(page("A.", "B.").replace("\n", "\r\n")))
        self.assertFalse(filled(page("A.", "-").replace("\n", "\r\n")))

    def test_methodology_missing_file_or_no_sections_is_not_filled(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertFalse(doctor.methodology_filled(Path(d) / "absent.md"))
        self.assertFalse(filled("# Methodology\n\nText.\n"))

    def test_methodology_check_is_optional(self):
        results = doctor.check(probes={**ALL_OK, "methodology": False})
        m = next(c for c in results if c.name == "methodology")
        self.assertFalse(m.required)
        self.assertIn("docs/methodology.md", m.fix)
        code, out = run_main({**ALL_OK, "methodology": False})
        self.assertEqual(code, 0)
        self.assertIn("docs/methodology.md", out)
```

(`filled(text)` writes `text` to a temp `methodology.md` with `newline=""` and returns `doctor.methodology_filled(path)`.) Leave `test_required_flags` unchanged; it must still pass.

- [ ] **Step 2: Run to verify they fail**

Run: `python -m pytest tests/test_doctor.py -v`
Expected: new tests FAIL with `AttributeError: ... 'methodology_filled'`.

- [ ] **Step 3: Implement**

`methodology_filled(path)`: return False if the file is missing; normalise `\r\n` to `\n`; split on lines matching `^## ` (multiline; `###` does not split); ignore text before the first `## `; return False if there are no sections; a section's body is filled when, after removing `<!-- ... -->` comments (non-greedy, DOTALL), it has at least one non-blank line whose stripped text is not `-`. Filled overall only if every section is filled. Then add the name to `CHECK_NAMES`, the spec row to `SPECS` (after `git-hooks`) and the probe to `default_probes`.

- [ ] **Step 4: Verify**

Run: `make test && make doctor`
Expected: tests pass; `make doctor` prints `[missing] methodology (optional): describe your method in docs/methodology.md` and its exit code is unaffected by that line.

- [ ] **Step 5: Commit**

```bash
git add scripts/doctor.py tests/test_doctor.py
git commit -m "feat(doctor): warn while the methodology page is empty"
```

---

### Task 3: `make init` reminder

**Files:**
- Modify: `scripts/init.py`
- Test: `tests/test_init.py`

**Interfaces:**
- Produces: `init.next_steps() -> list[str]`, printed by `main()` after the `updated ...` lines.

- [ ] **Step 1: Write the failing test**

```python
    def test_next_steps_point_to_definition_and_methodology(self):
        text = "\n".join(init.next_steps())
        self.assertIn("docs/research-definition.md", text)
        self.assertIn("docs/methodology.md", text)
```

- [ ] **Step 2: Run to verify it fails**

Run: `python -m pytest tests/test_init.py -v`
Expected: FAIL with `AttributeError: ... 'next_steps'`.

- [ ] **Step 3: Implement `next_steps()`** returning a blank line, `Next: describe your research before the first case:`, and one line each for `docs/research-definition.md` (question, scope, success criteria, baseline) and `docs/methodology.md` (how you investigate). Print them at the end of `main()`.

- [ ] **Step 4: Verify**

Run: `make test`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add scripts/init.py tests/test_init.py
git commit -m "feat(init): remind to fill in definition and methodology"
```

---

### Task 4: Agent rule and documentation nudges

**Files:**
- Modify: `CLAUDE.md` (section `## Research practice`; `AGENTS.md` is a symlink, do not touch it)
- Modify: `skills/new-case/SKILL.md` (step 2)
- Modify: `README.md` (next to the existing playbook link, line ~35)
- Modify: `docs/how-to-research.md` (Quick checklist first item and section `## 1. Frame first`)
- Test: `tests/test_research_guide.py`

**Interfaces:**
- Consumes: `docs/methodology.md` (Task 1), the doctor check name `methodology` (Task 2).

- [ ] **Step 1: Write the failing tests**

```python
    def test_claude_md_requires_reading_methodology(self):
        practice = read("CLAUDE.md").split("## Research practice", 1)[1].split("\n## ", 1)[0]
        self.assertIn("docs/methodology.md", practice)

    def test_readme_links_methodology(self):
        self.assertIn("docs/methodology.md", read("README.md"))

    def test_guide_frame_first_mentions_methodology(self):
        frame = read("docs/how-to-research.md").split("## 1. Frame first", 1)[1].split("\n## ", 1)[0]
        self.assertIn("methodology.md", frame)
```

and extend `test_skills_carry_nudges` with a second check that `skills/new-case/SKILL.md` contains `methodology.md`.

- [ ] **Step 2: Run to verify they fail**

Run: `python -m pytest tests/test_research_guide.py -v`
Expected: the new assertions FAIL.

- [ ] **Step 3: Edit the files**

- `CLAUDE.md`, Research practice, new first bullet: before working on a case, read `docs/methodology.md` and follow it; if it is still a placeholder, stop and ask the user to describe their method (offer to draft the page from their answers) before starting the case; never fill it in silently.
- `skills/new-case/SKILL.md` step 2: also check `docs/methodology.md`; if it is a placeholder, suggest filling it in first; do not block the case.
- `README.md`: one sentence after the playbook link: before the first case, describe the research in `docs/research-definition.md` (what) and `docs/methodology.md` (how).
- `docs/how-to-research.md`: checklist item 1 also names the methodology; "Frame first" gets a short paragraph saying to describe the method in [Methodology](methodology.md) (approach, case selection, procedure, evaluation, limits), and that `make doctor` warns while it is empty.

- [ ] **Step 4: Verify**

Run: `make test && make build`
Expected: all pass (including `test_make_targets_named_in_docs_exist`; name only existing targets like `make doctor`).

- [ ] **Step 5: Commit**

```bash
git add CLAUDE.md skills/new-case/SKILL.md README.md docs/how-to-research.md tests/test_research_guide.py
git commit -m "docs: push users and agents to describe the methodology"
```
