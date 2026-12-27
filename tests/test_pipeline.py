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
        self.assertEqual(statuses2["Zero-repair OOXML integrity (cNvPr/spid/rels)"], "PASS")
        self.assertEqual(statuses2["Hidden Q&A annexes & jump buttons"], "PASS")
        self.assertIn(statuses2["Native Morph (!!name) transitions"], ("PASS", "BLOCKED"))

    def test_zero_repair_detects_dup_cnvpr_and_dangling_spid(self):
        import zipfile
        src = DEMO_DIR / "NREL-5MW-DFIG-Demo.pptx"
        with tempfile.TemporaryDirectory() as tmp:
            mutated = Path(tmp) / "broken.pptx"
            with zipfile.ZipFile(src, "r") as zin, zipfile.ZipFile(mutated, "w", zipfile.ZIP_DEFLATED) as zout:
                for name in zin.namelist():
                    data = zin.read(name)
                    if name == "ppt/slides/slide3.xml":
                        root = etree.fromstring(data)
                        ns = {"p": "http://schemas.openxmlformats.org/presentationml/2006/main"}
                        cnvprs = root.xpath(".//p:cNvPr[@id]", namespaces=ns)
                        if len(cnvprs) >= 2:
                            cnvprs[1].set("id", cnvprs[0].get("id"))  # Inject duplicate cNvPr id
                        sptgts = root.xpath(".//p:timing//p:spTgt[@spid]", namespaces=ns)
                        if sptgts:
                            sptgts[0].set("spid", "999999")  # Inject dangling timing spid
                        data = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
                    zout.writestr(name, data)

            res = subprocess.run(
                ["python", str(SCRIPTS / "audit-pptx.py"), str(mutated), "--json"],
                capture_output=True, text=True
            )
            self.assertEqual(res.returncode, 1)
            report = json.loads(res.stdout)
            statuses = {m["check"]: m["status"] for m in report["matrix"]}
            self.assertEqual(statuses["Zero-repair OOXML integrity (cNvPr/spid/rels)"], "FAIL")
            joined_err = " ".join(report["errors"])
            self.assertIn("Duplicate p:cNvPr/@id", joined_err)
            self.assertIn("Dangling <p:timing> spid", joined_err)

    def test_generate_sim_gif_light_canvas_and_size(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as tmp:
            res = subprocess.run(
                [
                    "python", str(SCRIPTS / "generate-sim-gif.py"),
                    "--mode", "cp_pitch_sweep",
                    "--out", tmp,
                    "--brief", str(DEMO_DIR / "project-design-brief.json"),
                ],
                capture_output=True, text=True, check=True
            )
            gif_path = Path(tmp) / "nrel_cp_pitch_sweep.gif"
            self.assertTrue(gif_path.exists())
            self.assertLessEqual(gif_path.stat().st_size, int(2.5 * 1024 * 1024))
            with Image.open(gif_path) as img:
                self.assertGreaterEqual(getattr(img, "n_frames", 1), 20)
                rgb = img.convert("RGB").getpixel((5, 5))
                lum = (0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]) / 255.0
                self.assertGreaterEqual(lum, 0.85, f"GIF canvas luminance {lum:.2f} < 0.85")


if __name__ == "__main__":
    unittest.main()
