import io
import sys
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest import mock
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import doctor  # noqa: E402

ALL_OK = {name: True for name in doctor.CHECK_NAMES}


def run_main(probes):
    out = io.StringIO()
    with redirect_stdout(out), mock.patch.dict(os.environ, {"HF_VERSION": "0.0.0-test"}):
        code = doctor.main([], probes=probes)
    return code, out.getvalue()


def page(*bodies):
    text = "# Methodology\n\nIntro.\n\n"
    for i, body in enumerate(bodies):
        text += f"## H{i}\n\n<!-- prompt -->\n{body}\n\n"
    return text


def filled(text):
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "methodology.md"
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(text)
        return doctor.methodology_filled(path)


class DoctorTests(unittest.TestCase):
    def test_check_returns_all_checks(self):
        results = doctor.check(probes=ALL_OK)
        self.assertEqual([c.name for c in results], list(doctor.CHECK_NAMES))
        self.assertTrue(all(c.ok for c in results))

    def test_doctor_reports_missing_required_and_exits_nonzero(self):
        code, out = run_main({**ALL_OK, "mkdocs": False, "node": False})
        self.assertNotEqual(code, 0)
        self.assertIn("mkdocs", out)
        self.assertIn("make install", out)

    def test_doctor_optional_missing_does_not_fail(self):
        code, out = run_main({**ALL_OK, "ffmpeg": False, "espeak-ng": False, "chrome-libs": False})
        self.assertEqual(code, 0)
        self.assertIn("ffmpeg", out)
        self.assertIn("make slides-deps", out)

    def test_missing_hyperframes_fails_with_fix(self):
        code, out = run_main({**ALL_OK, "hyperframes": False})
        self.assertNotEqual(code, 0)
        self.assertIn("hyperframes", out)
        self.assertIn("make slides-install", out)

    def test_hyperframes_ok_passes(self):
        code, out = run_main(ALL_OK)
        self.assertEqual(code, 0)
        self.assertIn("[ok]      hyperframes (required)", out)

    def test_hyperframes_unset_version_is_clear(self):
        results = doctor.check(env={}, probes={**ALL_OK, "hyperframes": False})
        hf = next(c for c in results if c.name == "hyperframes")
        self.assertFalse(hf.ok)
        self.assertIn("HF_VERSION", hf.fix)

    def test_git_hooks_check_is_optional(self):
        results = doctor.check(probes={**ALL_OK, "git-hooks": False})
        hooks = next(c for c in results if c.name == "git-hooks")
        self.assertFalse(hooks.ok)
        self.assertFalse(hooks.required)
        self.assertEqual(hooks.fix, "make hooks")
        code, out = run_main({**ALL_OK, "git-hooks": False})
        self.assertEqual(code, 0)
        self.assertIn("make hooks", out)

    def test_required_flags(self):
        required = {c.name for c in doctor.check(probes=ALL_OK) if c.required}
        self.assertEqual(required, {"node", "python", "mkdocs", "npx", "hyperframes"})

    def test_methodology_template_is_not_filled(self):
        self.assertFalse(doctor.methodology_filled(ROOT / "docs" / "methodology.md"))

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

    def test_methodology_unreadable_file_is_not_filled(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "methodology.md"
            path.write_bytes(b"## A\n\ncaf\xe9\n")
            self.assertFalse(doctor.methodology_filled(path))

    def test_methodology_check_is_optional(self):
        results = doctor.check(probes={**ALL_OK, "methodology": False})
        m = next(c for c in results if c.name == "methodology")
        self.assertFalse(m.required)
        self.assertIn("docs/methodology.md", m.fix)
        code, out = run_main({**ALL_OK, "methodology": False})
        self.assertEqual(code, 0)
        self.assertIn("docs/methodology.md", out)


if __name__ == "__main__":
    unittest.main()
