# Research Methodology Page: Design

Date: 2026-12-10. Size: small change.

## Intent

The template frames *what* a research investigates (`docs/research-definition.md`: question, scope, success criteria, baseline) but not *how* it investigates. Each research should state its methodology: how it investigates and which approach it follows. Two audiences:

- **Readers** of the published research, who check how the findings were produced.
- **Agents** working in the repo, who follow the stated method instead of improvising one.

## Goals

- A per-research methodology page, published with the docs.
- Users are pushed to fill it in from the start (`make init`, `make doctor`, the `new-case` skill).
- Agents read it before working on a case and stop to ask when it is empty.

## Non-goals

- Changing `docs/how-to-research.md` into project-specific content: it stays the generic playbook.
- Validating the quality of what is written; only "still a placeholder" vs "filled" is detected.

## Anti-goals

- A hard gate: `make new-case` must keep working with an empty methodology, so exploratory cases are never blocked.
- Duplicating the methodology in several places (it would drift).

## Approaches

- **A. Section inside `research-definition.md`.** One framing page, but long, and mixes the stable *what* with the evolving *how*.
- **B. Separate `docs/methodology.md`, linked from the definition.** Chosen: clean what/how split, own nav entry for readers, a single file for agents and `doctor` to check. Cost: one more page to keep current.
- **C. Summary in the definition plus the full page.** Rejected: duplicated content drifts.

Push strength was also chosen: reminders plus an agent rule (not reminders only, not a hard gate).

## Design (as decided)

1. **`docs/methodology.md`**: new page, same style as `research-definition.md` (one intro line, `-` placeholder under each heading, short prompt per heading). Headings: Approach, Case selection, Procedure, Evaluation, Limits. Intro says to record method changes as `decision` notes.
2. **`mkdocs.yml`**: add `Methodology: methodology.md` under Research, right after Definition.
3. **`docs/research-definition.md`**: one line linking to the methodology page for the *how*.
4. **`scripts/init.py`**: after the "updated ..." lines, print a reminder to fill in `docs/research-definition.md` and `docs/methodology.md`.
5. **`scripts/doctor.py`**: an optional `methodology` check, ok when `docs/methodology.md` exists and no heading's body is only the `-` placeholder; fix text points to the file. Optional, so it never fails `make doctor`. Unit tests in `tests/test_doctor.py`.
6. **`skills/new-case/SKILL.md`**: step 2 also checks `docs/methodology.md` and suggests filling it in (no blocking).
7. **`CLAUDE.md`** (Research practice): agents read `docs/methodology.md` before working on a case and follow it; if it is still a placeholder, stop and ask the user to describe the method (offer to draft it from their answers) before starting a case.
8. **`README.md`** and **`docs/how-to-research.md`** ("Frame first"): mention the methodology alongside the definition.

## Left to the builder

- Exact prompt wording under each heading.
- Placeholder-detection details, as long as the untouched template reads as "not filled" and any real text under every heading reads as "filled".
- Whether existing tests that pin nav entries or agent-doc content (`test_agent_docs.py`, `test_research_guide.py`, `test_skeleton.py`) need updating.
