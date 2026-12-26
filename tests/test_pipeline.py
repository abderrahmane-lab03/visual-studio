import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from lxml import etree

SKILL_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = SKILL_ROOT / "scripts"
DEMO_DIR = SKILL_ROOT / "examples" / "nrel-5mw-dfig"


class VisualStudioPipelineTests(unittest.TestCase):
    def test_generate_all_9_engineering_diagrams_valid_svg(self):
        with tempfile.TemporaryDirectory() as tmp:
            res = subprocess.run(
                ["python", str(SCRIPTS / "generate-diagrams.py"), "--outdir", tmp],
                capture_output=True, text=True, check=True
            )
            svgs = sorted(Path(tmp).glob("*.svg"))
            self.assertEqual(len(svgs), 9, f"Expected 9 domain SVGs, got {len(svgs)}")
            for svg in svgs:
                root = etree.fromstring(svg.read_bytes())
                self.assertTrue(root.tag.endswith("svg"))

    def test_verify_science_passes_on_nrel_demo(self):
        res = subprocess.run(
            [
                "python", str(SCRIPTS / "verify-science.py"),
                "--provenance", str(DEMO_DIR / "provenance.json"),
                "--summary", str(DEMO_DIR / "figures" / "verification-summary.json"),
            ],
            capture_output=True, text=True
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("9/9 PASS", res.stdout)

    def test_rehearsal_assistant_generates_20min_guide(self):
        with tempfile.TemporaryDirectory() as tmp:
            out_md = Path(tmp) / "rehearsal-guide.md"
            res = subprocess.run(
                [
                    "python", str(SCRIPTS / "generate-rehearsal.py"),
                    "--deck", str(DEMO_DIR / "deck.json"),
                    "--provenance", str(DEMO_DIR / "provenance.json"),
                    "--out", str(out_md),
                    "--target-min", "20",
                ],
                capture_output=True, text=True, check=True
            )
            txt = out_md.read_text(encoding="utf-8")
            self.assertIn("Diapositive 01", txt)
            self.assertIn("Diapositive 10", txt)
            self.assertIn("Question probable du jury", txt)

    def test_audit_pptx_json_matrix_passes(self):
        res = subprocess.run(
            [
                "python", str(SCRIPTS / "audit-pptx.py"),
                str(DEMO_DIR / "NREL-5MW-DFIG-Demo.pptx"),
                "--spec", str(DEMO_DIR / "deck.json"),
                "--provenance", str(DEMO_DIR / "provenance.json"),
                "--json",
            ],
            capture_output=True, text=True
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        data = json.loads(res.stdout)
        self.assertTrue(data["ok"])
        self.assertEqual(len(data["errors"]), 0)
        statuses = {m["check"]: m["status"] for m in data["matrix"]}
        self.assertEqual(statuses["Visual variety & anti-grid gate"], "PASS")
        self.assertEqual(statuses["Evidence-based slide headlines"], "PASS")

    def test_brief_first_plan_deck_and_compare_dir_audit(self):
        with tempfile.TemporaryDirectory() as tmp:
            brief_out = Path(tmp) / "project-design-brief.json"
            res = subprocess.run(
                [
                    "node", str(SCRIPTS / "plan-deck.mjs"),
                    "--project-id", "hvac-test",
                    "--title", "Audit CVC Industriel",
                    "--domain", "hvac",
                    "--mode", "industrial-energy-audit",
                    "--avoid-theme", "keynote-light",
                    "--out", str(brief_out),
                ],
                capture_output=True, text=True, check=True
            )
            brief = json.loads(brief_out.read_text(encoding="utf-8"))
            self.assertEqual(brief["project_id"], "hvac-test")
            self.assertNotEqual(brief["theme_archetype"], "keynote-light")

        y12_dir = SKILL_ROOT / "examples" / "y12-pumping-audit"
        res2 = subprocess.run(
            [
                "python", str(SCRIPTS / "audit-pptx.py"),
                str(y12_dir / "Y12-Pumping-Audit.pptx"),
                "--spec", str(y12_dir / "deck.json"),
                "--brief", str(y12_dir / "project-design-brief.json"),
                "--provenance", str(y12_dir / "provenance.json"),
                "--compare-dir", str(SKILL_ROOT / "examples"),
                "--json",
            ],
            capture_output=True, text=True
        )
        self.assertEqual(res2.returncode, 0, res2.stdout + res2.stderr)
        data2 = json.loads(res2.stdout)
        statuses2 = {m["check"]: m["status"] for m in data2["matrix"]}
        self.assertEqual(statuses2["Project design brief fidelity"], "PASS")
        self.assertEqual(statuses2["Layout-similarity & anti-clone audit"], "PASS")


if __name__ == "__main__":
    unittest.main()
