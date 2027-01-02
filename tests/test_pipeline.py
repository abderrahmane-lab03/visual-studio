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

    def test_rehearsal_v5_zero_nrel_leak_and_film_cheat_sheet(self):
        """v5.0: generate-rehearsal.py never leaks NREL/DFIG/Simulink Q&A onto non-wind decks and emits film + cheat sheet."""
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            spec_file = tmp_dir / "hvac-deck.json"
            out_md = tmp_dir / "rehearsal-guide.md"
            spec_file.write_text(json.dumps({
                "meta": {"title": "CVC Chambre d'isolement", "language": "fr", "author": "Ingénieur", "mode": "academic-defense"},
                "keyNumbers": [
                    {"label": "Débit soufflage", "value": "800 m³/h (222 L/s)", "meaning": "100 % air neuf hygiénique"},
                    {"label": "Dépression", "value": "−15 Pa", "meaning": "Cascade couloir → sas → chambre"},
                ],
                "slides": [
                    {
                        "id": "s01", "pattern": "01-title", "title": "CVC Chambre d'isolement",
                        "keyIdea": "Dimensionner une CTA hospitalière à pression négative.",
                        "notes": "Bonjour messieurs les membres du jury, voici notre étude CVC.",
                    },
                    {
                        "id": "s02", "pattern": "17-plan", "title": "Feuille de route",
                        "keyIdea": "Quatre étapes : contexte, confinement, bilan HAP et sélection.",
                        "notes": "Notre démarche suit quatre étapes clés du climat jusqu'au matériel.",
                    },
                    {
                        "id": "s03", "pattern": "19-dual-donut", "title": "Part de l'air neuf",
                        "clickScript": {
                            "keyIdea": "L'air neuf écrase tout : 70 % en été, 96 % en hiver.",
                            "onScreen": "Donuts été et hiver",
                            "intro": "On compare immédiatement les deux saisons.",
                            "clicks": [{"num": 1, "label": "Synthèse", "text": "L'air neuf pilote toute la CTA."}],
                        },
                        "juryQA": {
                            "q": "Pourquoi la batterie froide reste-t-elle identique à 6,2 kW ?",
                            "a": "Parce que le pic est dominé par l'air neuf et la condensation latente à 10,8 °C.",
                        },
                        "notes": "Notes de secours pour l'air neuf.",
                    },
                ],
            }, ensure_ascii=False), encoding="utf-8")

            subprocess.run(
                [
                    "python", str(SCRIPTS / "generate-rehearsal.py"),
                    "--deck", str(spec_file), "--out", str(out_md), "--target-min", "10",
                ],
                check=True, capture_output=True, text=True,
            )
            txt = out_md.read_text(encoding="utf-8")
            self.assertIn("Le film complet en 3 phrases", txt)
            self.assertIn("Chiffres clés à connaître", txt)
            self.assertIn("Règles d'or « Zéro par-cœur »", txt)
            self.assertIn("batterie froide reste-t-elle identique", txt)
            # Zero wind-turbine leakage!
            for forbidden in ("NREL", "DFIG", "Simulink", "Betz", "multiplicateur"):
                self.assertNotIn(forbidden, txt, f"Off-topic '{forbidden}' leaked into HVAC rehearsal guide")

    def test_generate_physical_gif_grid_and_loop(self):
        """v5.0: generate-physical-gif.py renders coordinate grid and synthesizes flicker-free looping physical GIF."""
        from PIL import Image
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            base_png = tmp_dir / "cutaway.png"
            grid_png = tmp_dir / "grid_cutaway.png"
            out_gif = tmp_dir / "cutaway_anim.gif"
            cfg_json = tmp_dir / "anim.json"

            # Pure #FFFFFF synthetic 400x240 cutaway base
            Image.new("RGB", (400, 240), (255, 255, 255)).save(base_png)

            subprocess.run(
                ["python", str(SCRIPTS / "generate-physical-gif.py"), "--grid", str(base_png), "--out", str(grid_png), "--step", "100"],
                check=True, capture_output=True, text=True,
            )
            self.assertTrue(grid_png.exists())
            with Image.open(grid_png) as g_img:
                self.assertEqual(g_img.size, (400, 240))

            cfg_json.write_text(json.dumps({
                "base_image": str(base_png),
                "out_gif": str(out_gif),
                "target_width": 400,
                "n_frames": 12,
                "duration_ms": 70,
                "streams": [
                    {"name": "supply", "points": [[20, 120], [180, 120], [280, 80], [380, 80]], "color": "#0B5CAD", "count": 3},
                    {"name": "exhaust", "points": [[360, 180], [240, 180], [140, 180]], "color": "#DC2626", "count": 2},
                ],
                "pulses": [{"x": 200, "y": 60, "rx": 6, "color": "#22C55E", "core_radius": 2.5}],
                "mist": [{"x": 100, "y": 140, "dy": 30, "count": 3, "color": "#E1F2FF"}],
            }), encoding="utf-8")

            subprocess.run(
                ["python", str(SCRIPTS / "generate-physical-gif.py"), "--config", str(cfg_json)],
                check=True, capture_output=True, text=True,
            )
            self.assertTrue(out_gif.exists())
            with Image.open(out_gif) as gif:
                self.assertEqual(getattr(gif, "n_frames", 1), 12)
                f0_rgb = gif.convert("RGB")
                lum = (0.2126 * f0_rgb.getpixel((5, 5))[0] + 0.7152 * f0_rgb.getpixel((5, 5))[1] + 0.0722 * f0_rgb.getpixel((5, 5))[2]) / 255.0
                self.assertGreaterEqual(lum, 0.85)

    def test_generate_donut_and_psychrometric_sim_gif(self):
        """v5.0: generate-donut.py outputs 300-DPI PNG and generate-sim-gif.py psychrometric_cycle guarantees highlight_rh."""
        from PIL import Image
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            donut_png = tmp_dir / "summer_donut.png"
            subprocess.run(
                [
                    "python", str(SCRIPTS / "generate-donut.py"),
                    "--values", "1656,1403,1090,204",
                    "--colors", "#0B5CAD,#3B82F6,#0D9488,#C2410C",
                    "--center", "70 %",
                    "--sublabel", "Air neuf",
                    "--out", str(donut_png),
                ],
                check=True, capture_output=True, text=True,
            )
            self.assertTrue(donut_png.exists())
            with Image.open(donut_png) as im:
                self.assertGreaterEqual(im.size[0], 900)

            subprocess.run(
                [
                    "python", str(SCRIPTS / "generate-sim-gif.py"),
                    "--mode", "psychrometric_cycle",
                    "--highlight-rh", "45",
                    "--out", str(tmp_dir),
                ],
                check=True, capture_output=True, text=True,
            )
            psy_gif = tmp_dir / "psychrometric_cycle.gif"
            self.assertTrue(psy_gif.exists())
            with Image.open(psy_gif) as gif:
                self.assertGreaterEqual(getattr(gif, "n_frames", 1), 20)
                self.assertGreaterEqual(gif.info.get("duration", 0), 700)

    def test_audit_chart_anti_repetition_and_dual_donut_pass(self):
        """v5.0: audit-pptx.py warns on consecutive vertical bar charts and passes with 19-dual-donut."""
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            # 1. Deck using 19-dual-donut passes showLegendKey=false & chart variety
            donut_spec = tmp_dir / "donut-deck.json"
            donut_pptx = tmp_dir / "donut-deck.pptx"
            donut_spec.write_text(json.dumps({
                "meta": {"title": "Donut Audit", "language": "fr", "author": "Test", "mode": "industrial-energy-audit"},
                "slides": [
                    {"id": "s1", "pattern": "01-title", "title": "Couverture", "notes": "Note orale de couverture suffisamment longue pour l'audit."},
                    {"id": "s2", "pattern": "19-dual-donut", "title": "Part de l'air neuf", "notes": "Comparaison visuelle été et hiver en deux anneaux proportionnels."},
                ],
            }, ensure_ascii=False), encoding="utf-8")
            subprocess.run(["node", str(SCRIPTS / "build-deck.mjs"), str(donut_spec), str(donut_pptx)], check=True, capture_output=True, text=True)
            res_d = subprocess.run(["python", str(SCRIPTS / "audit-pptx.py"), str(donut_pptx), "--spec", str(donut_spec), "--json"], capture_output=True, text=True)
            rep_d = json.loads(res_d.stdout)
            st_d = {m["check"]: m["status"] for m in rep_d["matrix"]}
            self.assertEqual(st_d["Native charts showLegendKey=false"], "PASS")
            self.assertEqual(st_d["Chart variety (no consecutive vertical bars)"], "PASS")

            # 2. Deck with 2 consecutive vertical bar charts triggers WARN
            custom_js = tmp_dir / "custom-slides.mjs"
            custom_js.write_text(
                "export function barSlide(slide, data, ctx) {\n"
                "  ctx.primitives.addNativeChart(slide, { labels: ['A', 'B'], values: [10, 20] }, { x: 1, y: 2, w: 6, h: 3.5 }, ctx.tokens);\n"
                "}\n",
                encoding="utf-8",
            )
            bar_spec = tmp_dir / "bars-deck.json"
            bar_pptx = tmp_dir / "bars-deck.pptx"
            bar_spec.write_text(json.dumps({
                "meta": {"title": "Consecutive Bars", "language": "fr", "author": "Test", "mode": "industrial-energy-audit"},
                "slides": [
                    {"id": "s1", "pattern": "01-title", "title": "Couverture", "notes": "Note orale de couverture suffisamment longue pour l'audit."},
                    {"id": "s2", "pattern": "custom", "renderer": "barSlide", "title": "Bilan été", "notes": "Premier graphique en barres verticales sur les charges d'été."},
                    {"id": "s3", "pattern": "custom", "renderer": "barSlide", "title": "Bilan hiver", "notes": "Second graphique en barres verticales consécutif qui doit alerter."},
                ],
            }, ensure_ascii=False), encoding="utf-8")
            subprocess.run(["node", str(SCRIPTS / "build-deck.mjs"), str(bar_spec), str(bar_pptx)], check=True, capture_output=True, text=True)
            res_b = subprocess.run(["python", str(SCRIPTS / "audit-pptx.py"), str(bar_pptx), "--spec", str(bar_spec), "--json"], capture_output=True, text=True)
            rep_b = json.loads(res_b.stdout)
            st_b = {m["check"]: m["status"] for m in rep_b["matrix"]}
            self.assertEqual(st_b["Chart variety (no consecutive vertical bars)"], "WARN")

    def test_powershell_safety_guards_present(self):
        """v5.0: PowerShell scripts guard against closing user PowerPoint ($wasRunning) and self-mirroring."""
        for script_name in ("apply-animations.ps1", "render-preview.ps1"):
            txt = (SCRIPTS / script_name).read_text(encoding="utf-8")
            self.assertIn("$wasRunning", txt, f"{script_name} missing $wasRunning PowerPoint guard")
            self.assertIn("if (-not $wasRunning)", txt, f"{script_name} must only Quit PowerPoint when not already running")
        sync_txt = (SCRIPTS / "sync-skill.ps1").read_text(encoding="utf-8")
        self.assertIn("$srcNorm -ieq $destNorm", sync_txt, "sync-skill.ps1 must skip self-mirroring")

    def test_audit_detects_ai_vertical_accent_bars_and_passes_polished_hvac(self):
        """v5.0: audit-pptx.py passes Zero AI-cliché vertical accent bars on polished HVAC example and warns on thick colored stripes."""
        hvac_pptx = SKILL_ROOT / "examples" / "al-hoceima-hvac-isolation" / "Soutenance_CVC_Chambre_Isolement_AlHoceima_FINAL.pptx"
        res_h = subprocess.run(["python", str(SCRIPTS / "audit-pptx.py"), str(hvac_pptx), "--json"], capture_output=True, text=True)
        rep_h = json.loads(res_h.stdout)
        st_h = {m["check"]: m["status"] for m in rep_h["matrix"]}
        self.assertEqual(st_h["Zero AI-cliché vertical accent bars"], "PASS")
        self.assertEqual(st_h["Zero-repair OOXML integrity (cNvPr/spid/rels)"], "PASS")
        self.assertEqual(st_h["Speaker notes <-> clicks 1:1 sync"], "PASS")

        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            custom_js = tmp_dir / "custom-slides.mjs"
            custom_js.write_text(
                "export function aiStripeSlide(slide, data, ctx) {\n"
                "  slide.addShape('rect', { x: 1.0, y: 2.0, w: 0.07, h: 1.2, fill: { color: '0D9488' }, line: { color: '0D9488', pt: 0 } });\n"
                "  slide.addText('Bloc générique', { x: 1.2, y: 2.0, w: 4.0, h: 0.5 });\n"
                "}\n",
                encoding="utf-8",
            )
            spec_p = tmp_dir / "stripe.json"
            out_p = tmp_dir / "stripe.pptx"
            spec_p.write_text(json.dumps({
                "meta": {"title": "Stripe Test", "language": "fr", "author": "Test", "mode": "industrial-energy-audit"},
                "slides": [
                    {"id": "s1", "pattern": "01-title", "title": "Couverture", "notes": "Note orale de couverture suffisamment longue pour l'audit."},
                    {"id": "s2", "pattern": "custom", "renderer": "aiStripeSlide", "title": "Test barre verticale", "notes": "Diapositive avec barre verticale colorée devant déclencher l'alerte anti-IA."},
                ],
            }, ensure_ascii=False), encoding="utf-8")
            subprocess.run(["node", str(SCRIPTS / "build-deck.mjs"), str(spec_p), str(out_p)], check=True, capture_output=True, text=True)
            res_s = subprocess.run(["python", str(SCRIPTS / "audit-pptx.py"), str(out_p), "--spec", str(spec_p), "--json"], capture_output=True, text=True)
            rep_s = json.loads(res_s.stdout)
            st_s = {m["check"]: m["status"] for m in rep_s["matrix"]}
            self.assertEqual(st_s["Zero AI-cliché vertical accent bars"], "WARN")

    def test_v51_concept_visuals_soft_skills_rehearsal_and_fr_decimal_audit(self):
        """v5.1: generate-concept-visuals.py (venn3/matrix2x2/pdca), soft-skills planner, binôme rehearsal split, FR decimal check, and @clickN_ guard."""
        from PIL import Image
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            # 1. Generate all 3 conceptual 300-DPI visuals
            for vtype in ("venn3", "matrix2x2", "pdca"):
                out_png = tmp_dir / f"{vtype}.png"
                subprocess.run(
                    ["python", str(SCRIPTS / "generate-concept-visuals.py"), "--type", vtype, "--out", str(out_png), "--dpi", "150"],
                    check=True, capture_output=True, text=True,
                )
                self.assertTrue(out_png.exists())
                with Image.open(out_png) as im:
                    self.assertGreaterEqual(im.size[0], 700)

            # 2. plan-deck.mjs infers soft-skills domain
            brief_out = tmp_dir / "soft-brief.json"
            subprocess.run(
                [
                    "node", str(SCRIPTS / "plan-deck.mjs"),
                    "--project-id", "soft-test",
                    "--title", "Chapitre 3 : Développer ses aptitudes professionnelles",
                    "--out", str(brief_out),
                ],
                check=True, capture_output=True, text=True,
            )
            brief = json.loads(brief_out.read_text(encoding="utf-8"))
            self.assertEqual(brief["engineering_domain"], "soft-skills")

            # 3. generate-rehearsal.py emits balanced binôme handoff table when presenters[] >= 2
            spec_p = tmp_dir / "binome.json"
            out_md = tmp_dir / "rehearsal.md"
            out_pptx = tmp_dir / "binome.pptx"
            spec_p.write_text(json.dumps({
                "meta": {
                    "title": "Aptitudes professionnelles",
                    "language": "fr",
                    "presenters": ["Abderrahmane El Haimar", "Ilyas Eddafir"],
                    "supervisor": "Pr. Hlimi Mohamed",
                    "mode": "academic-defense",
                    "requirePlan": False,
                },
                "slides": [
                    {"id": "s1", "pattern": "01-title", "title": "Aptitudes professionnelles", "notes": "Introduction orale de la présentation en binôme."},
                    {"id": "s2", "pattern": "04-hero-kpi", "title": "Qualités mesurées", "notes": "Cette diapositive contient volontairement un point anglais pour tester l'audit.", "props": {"kpiValue": "88.3 %", "kpiLabel": "Résolution de problèmes"}},
                    {"id": "s3", "pattern": "04-hero-kpi", "title": "Prise d'initiative", "notes": "Deuxième indicateur en virgule française pour le test.", "props": {"kpiValue": "73,7 %", "kpiLabel": "Initiative"}},
                    {"id": "s4", "pattern": "04-hero-kpi", "title": "Conclusion", "notes": "Synthèse finale de la présentation en binôme.", "props": {"kpiValue": "70 %", "kpiLabel": "Expérience terrain"}},
                ],
            }, ensure_ascii=False), encoding="utf-8")

            subprocess.run(
                ["python", str(SCRIPTS / "generate-rehearsal.py"), "--deck", str(spec_p), "--out", str(out_md), "--target-min", "15"],
                check=True, capture_output=True, text=True,
            )
            md_txt = out_md.read_text(encoding="utf-8")
            self.assertIn("Répartition conseillée du binôme", md_txt)
            self.assertIn("Abderrahmane El Haimar", md_txt)
            self.assertIn("Ilyas Eddafir", md_txt)

            # 4. audit-pptx.py warns on English decimal dot '%' inside French deck
            subprocess.run(["node", str(SCRIPTS / "build-deck.mjs"), str(spec_p), str(out_pptx)], check=True, capture_output=True, text=True)
            res_a = subprocess.run(["python", str(SCRIPTS / "audit-pptx.py"), str(out_pptx), "--spec", str(spec_p), "--json"], capture_output=True, text=True)
            rep_a = json.loads(res_a.stdout)
            st_a = {m["check"]: m["status"] for m in rep_a["matrix"]}
            self.assertEqual(st_a["French decimal consistency (comma vs dot)"], "WARN")

            # 5. apply-animations.ps1 supports @click1_*..@click3_* & render-preview.ps1 supports -IncludeHiddenInPdf
            self.assertIn("@click([1-3])_", (SCRIPTS / "apply-animations.ps1").read_text(encoding="utf-8"))
            self.assertIn("IncludeHiddenInPdf", (SCRIPTS / "render-preview.ps1").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
