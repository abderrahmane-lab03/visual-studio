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
        self.assertIn(statuses["Short & objective slide titles"], ("PASS", "WARN"))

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
                # v4.3 universal PDF-safe Frame 0 rule: Frame 0 held ~800 ms and displays complete light-canvas state
                f0_dur = img.info.get("duration", 0)
                self.assertGreaterEqual(f0_dur, 700, f"Expected Frame 0 hold >= 700 ms (~0.8 s), got {f0_dur} ms")
                f0_rgb = img.convert("RGB")
                lum = (0.2126 * f0_rgb.getpixel((5, 5))[0] + 0.7152 * f0_rgb.getpixel((5, 5))[1] + 0.0722 * f0_rgb.getpixel((5, 5))[2]) / 255.0
                self.assertGreaterEqual(lum, 0.85, f"GIF canvas luminance {lum:.2f} < 0.85")
                # Verify Frame 0 differs from a mid-sweep frame (Frame 0 shows complete family envelope)
                img.seek(10)
                f10_rgb = img.convert("RGB")
                self.assertNotEqual(f0_rgb.tobytes(), f10_rgb.tobytes(), "Frame 0 must depict the complete summary state distinct from mid-sweep")

    def test_thank_you_slide_excluded_from_pagination(self):
        """18-thank-you is out-of-count: 10 counted slides + 11th Thank-You keeps NN / 10 numbering."""
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            nrel_spec = json.loads((DEMO_DIR / "deck.json").read_text(encoding="utf-8"))
            # Add an 11th unnumbered '18-thank-you' closing slide
            nrel_spec["slides"].append({
                "id": "s11-merci",
                "pattern": "18-thank-you",
                "unnumbered": True,
                "title": "Merci pour votre attention",
                "subtitle": "Questions & échanges",
                "notes": "Diapositive finale de remerciement hors décompte de pagination pour ouvrir les questions du jury.",
                "props": {"tone": "primary"}
            })
            spec_file = tmp_dir / "deck-11.json"
            out_pptx = tmp_dir / "deck-11.pptx"
            # Copy relative asset refs by pointing deck in DEMO_DIR? Better: use absolute paths or place temp spec?
            # Build a lightweight 11-slide spec (Cover + Plan + 8 KPI/Conclusion + 18-thank-you) so zero asset copy needed
            lite_slides = [
                {"id": "s01", "pattern": "01-title", "title": "Titre de soutenance", "notes": "Note orale de présentation générale de la soutenance technique."},
                {"id": "s02", "pattern": "17-plan", "title": "Feuille de route de l'étude", "notes": "Présentation de la feuille de route en quatre axes stratégiques.", "props": {"sections": [
                    {"title": "Contexte", "detail": "Enjeu"}, {"title": "Modèle", "detail": "Physique"},
                    {"title": "Résultats", "detail": "Analyse"}, {"title": "Conclusion", "detail": "Synthèse"}
                ]}},
            ]
            for k in range(3, 11):
                lite_slides.append({
                    "id": f"s{k:02d}", "pattern": "04-hero-kpi", "title": f"Indicateur technique {k} validé",
                    "notes": f"Explication technique détaillée de l'indicateur clé numéro {k} et de ses unités SI.",
                    "props": {"value": f"{k * 10} %", "label": f"Performance mesurée étape {k}"}
                })
            lite_slides.append({
                "id": "s11-merci", "pattern": "18-thank-you", "unnumbered": True,
                "title": "Merci pour votre attention", "subtitle": "Questions & échanges",
                "notes": "Diapositive finale de remerciement hors décompte de pagination pour les questions du jury.",
                "props": {"tone": "primary"}
            })
            spec_file.write_text(json.dumps({
                "meta": {"title": "Test 10+1", "language": "fr", "author": "Test", "mode": "academic-defense", "requirePlan": True},
                "slides": lite_slides
            }, ensure_ascii=False), encoding="utf-8")

            subprocess.run(["node", str(SCRIPTS / "build-deck.mjs"), str(spec_file), str(out_pptx)], check=True, capture_output=True, text=True)
            res = subprocess.run(["python", str(SCRIPTS / "audit-pptx.py"), str(out_pptx), "--spec", str(spec_file), "--json"], capture_output=True, text=True)
            report = json.loads(res.stdout)
            statuses = {m["check"]: m for m in report["matrix"]}
            self.assertEqual(statuses["Sequential footer numbering"]["status"], "PASS")
            self.assertIn("out of 10 counted", statuses["Sequential footer numbering"]["detail"])

    def test_morph_elements_hollow_contour_no_fill(self):
        """morphElements with fill='none' must emit <a:noFill/> and matching !!focus_frame objectName."""
        import zipfile
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            spec_file = tmp_dir / "morph.json"
            out_pptx = tmp_dir / "morph.pptx"
            spec_file.write_text(json.dumps({
                "meta": {"title": "Morph Test", "language": "fr", "author": "Test", "mode": "industrial-energy-audit"},
                "slides": [
                    {
                        "id": "m1", "pattern": "04-hero-kpi", "title": "Étape 1 : cadre initial",
                        "notes": "Première diapositive avec contour creux morphId encadrant le bloc initial.",
                        "morphElements": [{"morphId": "!!focus_frame", "x": 1.0, "y": 2.0, "w": 4.0, "h": 2.0, "fill": "none", "borderColor": "0071E3", "borderPt": 2.0}],
                        "props": {"value": "154 kW", "label": "Baseline"}
                    },
                    {
                        "id": "m2", "pattern": "04-hero-kpi", "transition": "morph", "title": "Étape 2 : cadre déplacé",
                        "notes": "Deuxième diapositive où le contour creux glisse vers le second bloc.",
                        "morphElements": [{"morphId": "!!focus_frame", "x": 7.0, "y": 2.5, "w": 4.5, "h": 2.2, "fill": "none", "borderColor": "059669", "borderPt": 2.0}],
                        "props": {"value": "62 kW", "label": "Optimisé"}
                    }
                ]
            }, ensure_ascii=False), encoding="utf-8")
            subprocess.run(["node", str(SCRIPTS / "build-deck.mjs"), str(spec_file), str(out_pptx)], check=True, capture_output=True, text=True)
            ns = {
                "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
                "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
            }
            with zipfile.ZipFile(out_pptx) as z:
                for sl_xml in ("ppt/slides/slide1.xml", "ppt/slides/slide2.xml"):
                    root = etree.fromstring(z.read(sl_xml))
                    sp_matches = root.xpath(".//p:sp[./p:nvSpPr/p:cNvPr[@name='!!focus_frame']]", namespaces=ns)
                    self.assertEqual(len(sp_matches), 1, f"Missing !!focus_frame on {sl_xml}")
                    sp = sp_matches[0]
                    # Hollow contour must have zero parasitic solidFill and must have an explicit border <a:ln>
                    self.assertFalse(sp.xpath("./p:spPr/a:solidFill", namespaces=ns), f"Unexpected <a:solidFill/> on {sl_xml}")
                    self.assertTrue(sp.xpath("./p:spPr/a:ln", namespaces=ns), f"Expected border <a:ln> on {sl_xml}")

    def test_plan_slide_rejects_more_than_6_axes(self):
        """Slide 2 '17-plan' must FAIL QA if it exceeds 6 roadmap axes."""
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            spec_file = tmp_dir / "plan7.json"
            out_pptx = tmp_dir / "plan7.pptx"
            spec_file.write_text(json.dumps({
                "meta": {"title": "Plan 7 Test", "language": "fr", "author": "Test", "mode": "academic-defense", "requirePlan": True},
                "slides": [
                    {"id": "p1", "pattern": "01-title", "title": "Titre test", "notes": "Note orale de couverture pour le test du plan à sept axes."},
                    {"id": "p2", "pattern": "17-plan", "title": "Plan trop détaillé", "notes": "Ce plan contient sept axes et doit être rejeté par l'audit.", "props": {
                        "sections": [{"title": f"Axe {i}", "detail": "Détail"} for i in range(1, 8)]
                    }}
                ]
            }, ensure_ascii=False), encoding="utf-8")
            subprocess.run(["node", str(SCRIPTS / "build-deck.mjs"), str(spec_file), str(out_pptx)], check=True, capture_output=True, text=True)
            res = subprocess.run(["python", str(SCRIPTS / "audit-pptx.py"), str(out_pptx), "--spec", str(spec_file), "--json"], capture_output=True, text=True)
            self.assertEqual(res.returncode, 1)
            report = json.loads(res.stdout)
            statuses = {m["check"]: m for m in report["matrix"]}
            self.assertEqual(statuses["Mode-aware Plan slide"]["status"], "FAIL")
            self.assertIn("> 6 max", statuses["Mode-aware Plan slide"]["detail"])

    def test_audit_rejects_raw_footer_filenames_and_unfilled_placeholders(self):
        """audit-pptx.py must FAIL if a visible footer contains .pdf/.csv/.xlsx or if [À compléter] remains."""
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            spec_file = tmp_dir / "bad-footer.json"
            out_pptx = tmp_dir / "bad-footer.pptx"
            spec_file.write_text(json.dumps({
                "meta": {"title": "Footer & Placeholder Test", "language": "fr", "author": "Test", "mode": "industrial-energy-audit"},
                "slides": [
                    {"id": "s1", "pattern": "01-title", "title": "Audit énergétique [À compléter]", "notes": "Note orale de couverture suffisamment longue pour passer la longueur minimale."},
                    {
                        "id": "s2", "pattern": "04-hero-kpi", "title": "Bilan énergétique annuel mesuré",
                        "footerSource": "Source : rapport_audit_2026.pdf · mesures.csv · bilan.xlsx",
                        "notes": "Explication orale du bilan énergétique mesuré sur site industriel.",
                        "props": {"value": "154 kW", "label": "Puissance appelée"}
                    }
                ]
            }, ensure_ascii=False), encoding="utf-8")
            subprocess.run(["node", str(SCRIPTS / "build-deck.mjs"), str(spec_file), str(out_pptx)], check=True, capture_output=True, text=True)
            res = subprocess.run(["python", str(SCRIPTS / "audit-pptx.py"), str(out_pptx), "--spec", str(spec_file), "--json"], capture_output=True, text=True)
            self.assertEqual(res.returncode, 1)
            report = json.loads(res.stdout)
            statuses = {m["check"]: m["status"] for m in report["matrix"]}
            self.assertEqual(statuses["Zero raw filenames in visible footers"], "FAIL")
            self.assertEqual(statuses["Zero forbidden placeholders/meta-tags/ASCII arrows"], "FAIL")

    def test_audit_rejects_plan_kicker_section_mismatch(self):
        """audit-pptx.py must FAIL if a slide kicker section number exceeds the number of Plan axes on Slide 2."""
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            spec_file = tmp_dir / "bad-kicker.json"
            out_pptx = tmp_dir / "bad-kicker.pptx"
            spec_file.write_text(json.dumps({
                "meta": {"title": "Plan Kicker Test", "language": "fr", "author": "Test", "mode": "academic-defense", "requirePlan": True},
                "slides": [
                    {"id": "s1", "pattern": "01-title", "title": "Étude thermique", "notes": "Note orale de couverture pour le test de cohérence plan et surtitres."},
                    {"id": "s2", "pattern": "17-plan", "title": "Feuille de route", "notes": "Présentation de la feuille de route structurée en trois axes majeurs.", "props": {
                        "sections": [
                            {"title": "Contexte", "detail": "Enjeu"},
                            {"title": "Modèle", "detail": "Simulation"},
                            {"title": "Résultats", "detail": "Validation"},
                        ]
                    }},
                    {
                        "id": "s3", "pattern": "04-hero-kpi", "kicker": "05 / SECTION HORS PLAN",
                        "title": "Indicateur de performance validé",
                        "notes": "Cette diapositive porte un numéro de section 05 supérieur aux 3 axes du Plan.",
                        "props": {"value": "42 %", "label": "Rendement global"}
                    }
                ]
            }, ensure_ascii=False), encoding="utf-8")
            subprocess.run(["node", str(SCRIPTS / "build-deck.mjs"), str(spec_file), str(out_pptx)], check=True, capture_output=True, text=True)
            res = subprocess.run(["python", str(SCRIPTS / "audit-pptx.py"), str(out_pptx), "--spec", str(spec_file), "--json"], capture_output=True, text=True)
            self.assertEqual(res.returncode, 1)
            report = json.loads(res.stdout)
            statuses = {m["check"]: m["status"] for m in report["matrix"]}
            self.assertEqual(statuses["Plan <-> kicker section numbering"], "FAIL")

    def test_morph_progress_bar_and_jump_button_zero_underline_ooxml(self):
        """build-deck.mjs emits !!nav_cursor on morphProgress slides and u='none' on addJumpButton."""
        import zipfile
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            spec_file = tmp_dir / "nav-jump.json"
            out_pptx = tmp_dir / "nav-jump.pptx"
            spec_file.write_text(json.dumps({
                "meta": {"title": "Nav Cursor & Jump Test", "language": "fr", "author": "Test", "mode": "industrial-energy-audit"},
                "slides": [
                    {
                        "id": "s1", "pattern": "04-hero-kpi", "title": "Synthèse des performances mesurées",
                        "morphProgress": {"sectionIndex": 1, "totalSections": 3},
                        "jumpButtons": [{"label": "Annexe A1 →", "targetId": "a1", "tone": "primary"}],
                        "notes": "Présentation de la synthèse avec barre de progression Morph et bouton annexe.",
                        "props": {"value": "92 kW", "label": "Gain de puissance"}
                    },
                    {
                        "id": "a1", "pattern": "04-hero-kpi", "transition": "morph", "hidden": True, "title": "Annexe de calcul détaillé",
                        "morphProgress": {"sectionIndex": 2, "totalSections": 3},
                        "jumpButtons": [{"label": "← Retour", "targetId": "s1", "tone": "baseline"}],
                        "notes": "Annexe Q&A masquée avec bouton de retour sans soulignement hyperlien.",
                        "props": {"value": "1,4 an", "label": "Temps de retour"}
                    }
                ]
            }, ensure_ascii=False), encoding="utf-8")
            subprocess.run(["node", str(SCRIPTS / "build-deck.mjs"), str(spec_file), str(out_pptx)], check=True, capture_output=True, text=True)
            ns = {
                "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
                "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
            }
            with zipfile.ZipFile(out_pptx) as z:
                for sl_xml in ("ppt/slides/slide1.xml", "ppt/slides/slide2.xml"):
                    root = etree.fromstring(z.read(sl_xml))
                    self.assertTrue(root.xpath(".//p:cNvPr[@name='!!nav_cursor']", namespaces=ns), f"Missing !!nav_cursor on {sl_xml}")
                    for hl in root.xpath(".//a:hlinkClick[@action='ppaction://hlinksldjump']", namespaces=ns):
                        sp = hl.xpath("ancestor::p:sp[1]", namespaces=ns)[0]
                        for rpr in sp.xpath(".//a:rPr", namespaces=ns):
                            self.assertEqual(rpr.get("u"), "none", f"Jump button must have u='none' on {sl_xml}")

    def test_audit_short_nominal_titles_pass_and_long_or_promotional_warn(self):
        """v4.4: Short nominal titles (e.g. Conclusion, Méthodologie) PASS; >7 words/>55 chars or promotional wording WARN."""
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            # 1. Clean short nominal titles (including formerly banned 'Méthodologie' & 'Conclusion') -> PASS
            good_spec = tmp_dir / "good-titles.json"
            good_pptx = tmp_dir / "good-titles.pptx"
            good_spec.write_text(json.dumps({
                "meta": {"title": "Titre de couverture complet", "language": "fr", "author": "Test", "mode": "industrial-energy-audit"},
                "slides": [
                    {"id": "s1", "pattern": "01-title", "title": "Le génie énergétique au Maroc", "notes": "Note orale de couverture suffisamment longue pour l'audit."},
                    {"id": "s2", "pattern": "04-hero-kpi", "title": "Méthodologie", "notes": "Présentation de la méthodologie d'analyse thermodynamique.", "props": {"value": "12 214 MW", "label": "Capacité installée"}},
                    {"id": "s3", "pattern": "04-hero-kpi", "title": "Situation énergétique du Maroc", "notes": "Analyse objective de la situation énergétique nationale.", "props": {"value": "46,3 %", "label": "Part EnR + STEP"}},
                    {"id": "s4", "pattern": "04-hero-kpi", "title": "Conclusion", "notes": "Synthèse finale des principaux enseignements techniques.", "props": {"value": "−20 %", "label": "Cible d'efficacité 2030"}}
                ]
            }, ensure_ascii=False), encoding="utf-8")
            subprocess.run(["node", str(SCRIPTS / "build-deck.mjs"), str(good_spec), str(good_pptx)], check=True, capture_output=True, text=True)
            res_good = subprocess.run(["python", str(SCRIPTS / "audit-pptx.py"), str(good_pptx), "--spec", str(good_spec), "--json"], capture_output=True, text=True)
            rep_good = json.loads(res_good.stdout)
            st_good = {m["check"]: m["status"] for m in rep_good["matrix"]}
            self.assertEqual(st_good["Short & objective slide titles"], "PASS")

            # 2. Long sentence-title (>7 words / >55 chars) & promotional wording -> WARN
            bad_spec = tmp_dir / "bad-titles.json"
            bad_pptx = tmp_dir / "bad-titles.pptx"
            bad_spec.write_text(json.dumps({
                "meta": {"title": "Test titres longs", "language": "fr", "author": "Test", "mode": "industrial-energy-audit"},
                "slides": [
                    {"id": "s1", "pattern": "01-title", "title": "Couverture", "notes": "Note orale de couverture suffisamment longue pour l'audit."},
                    {"id": "s2", "pattern": "04-hero-kpi", "title": "Noor et Tarfaya incarnent le moteur technique pour devenir un hub", "notes": "Titre trop long et promotionnel devant déclencher un avertissement.", "props": {"value": "580 MW", "label": "Noor"}}
                ]
            }, ensure_ascii=False), encoding="utf-8")
            subprocess.run(["node", str(SCRIPTS / "build-deck.mjs"), str(bad_spec), str(bad_pptx)], check=True, capture_output=True, text=True)
            res_bad = subprocess.run(["python", str(SCRIPTS / "audit-pptx.py"), str(bad_pptx), "--spec", str(bad_spec), "--json"], capture_output=True, text=True)
            rep_bad = json.loads(res_bad.stdout)
            st_bad = {m["check"]: m["status"] for m in rep_bad["matrix"]}
            self.assertEqual(st_bad["Short & objective slide titles"], "WARN")
            joined_w = " ".join(rep_bad["warnings"])
            self.assertIn("exceeds 7 words / 55 chars", joined_w)
            self.assertIn("Subjective/promotional wording", joined_w)


if __name__ == "__main__":
    unittest.main()
