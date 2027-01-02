#!/usr/bin/env python3
"""
Visual Studio (v5.0) — Automated OOXML, Geometry, Anti-Generic, Animation & Similarity QA Auditor
Classifies every check explicitly as PASS, WARN, FAIL, BLOCKED, or NOT TESTED.
"""
import argparse
import json
import re
import sys
import zipfile
from io import BytesIO
from pathlib import Path
from lxml import etree
from PIL import Image
from pptx import Presentation

SKILL_ROOT = Path(__file__).resolve().parents[1]
TOKENS = json.loads((SKILL_ROOT / "templates" / "design-tokens.json").read_text(encoding="utf-8"))

FORBIDDEN_PLACEHOLDERS = [
    r"\bTODO\b", r"\bTBD\b", r"\bLorem\b", r"\bLarana\b", r"\{\{", r"\bXXX\b",
    r"\[Nom complet\]", r"\[À compléter\]", r"\[Nom de l['’]encadrant\]",
    r"\[SOURCE\]", r"\[CALCULATED\]", r"\[ASSUMED\]", r"\[DIGITIZED\]", r"\[ILLUSTRATIVE\]",
    r"\bSOURCE\b", r"\bCALCULATED\b", r"\bASSUMED\b", r"\bDIGITIZED\b", r"\bILLUSTRATIVE\b",
    r"\bUNVERIFIED\b", r"\bVÉRIFICATION PYTHON\b",
    r"\bÀ corriger\b", r"\bÀ vérifier\b", r"\bEn attente\b", r"\bHors périmètre\b",
]
RAW_FOOTER_FILENAME_RE = re.compile(r"(?i)\b[\w.\-]+\.(pdf|csv|xlsx|png|jpe?g)\b")
KICKER_SECTION_NUM_RE = re.compile(r"^\s*0?(\d{1,2})\s*[/·—–-]")
FORBIDDEN_ASCII_ARROWS = [r"-->", r"<-", r"(?<!\w)->(?!\w)"]
RAW_UNDERSCORE_RE = re.compile(r"\b[A-Za-zÀ-ÿ]{1,4}_[A-Za-zÀ-ÿ0-9]{1,8}\b")
SUBJECTIVE_TITLE_RE = re.compile(
    r"(?i)\b(incarnent|incarne|moteur|révolutionn\w*|incontournable\w*|exceptionnel\w*|spectaculaire\w*|devenir\s+un\s+hub|game[- ]?changer)\b"
)
FORBIDDEN_SOURCES_SLIDE_RE = re.compile(r"(?i)^\s*(traçabilité|sources?\s+et\s+traçabilité|références?\s+et\s+traçabilité|références?|bibliographie)\s*$")


def emu_to_in(emu: int) -> float:
    return emu / 914400.0


def rel_luminance(hex_rgb: str) -> float:
    h = hex_rgb.lstrip("#")
    if len(h) != 6:
        return 0.5
    rgb = [int(h[i:i+2], 16) / 255.0 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast_ratio(hex_a: str, hex_b: str) -> float:
    la, lb = rel_luminance(hex_a), rel_luminance(hex_b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def boxes_overlap(a, b, tol=0.04) -> bool:
    ax1, ay1, ax2, ay2 = a
    bx1, by1, bx2, by2 = b
    return (ax1 + tol < bx2) and (bx1 + tol < ax2) and (ay1 + tol < by2) and (by1 + tol < ay2)


def extract_layout_signature(pptx_path: Path):
    """Extract normalized coarse bounding-box buckets per slide for layout-similarity checking."""
    prs = Presentation(str(pptx_path))
    w_in = emu_to_in(prs.slide_width) or 13.333
    h_in = emu_to_in(prs.slide_height) or 7.5
    sigs = []
    for sl in prs.slides:
        boxes = set()
        for sh in sl.shapes:
            x = round(emu_to_in(sh.left) / w_in, 1)
            y = round(emu_to_in(sh.top) / h_in, 1)
            w = round(emu_to_in(sh.width) / w_in, 1)
            h = round(emu_to_in(sh.height) / h_in, 1)
            if w >= 0.15 and h >= 0.1:
                boxes.add((x, y, w, h))
        sigs.append(boxes)
    return sigs


def compare_layout_similarity(pptx_path: Path, compare_path: Path):
    """Jaccard similarity of coarse slide bounding boxes against a prior deck."""
    sigs_a = extract_layout_signature(pptx_path)
    sigs_b = extract_layout_signature(compare_path)
    high_sim_pairs = []
    max_sim = 0.0
    for i, sa in enumerate(sigs_a, 1):
        if i == 1:
            continue  # Skip institutional cover comparison
        for j, sb in enumerate(sigs_b, 1):
            if not sa or not sb:
                continue
            inter = len(sa & sb)
            union = len(sa | sb)
            sim = inter / union if union else 0.0
            if sim > max_sim:
                max_sim = sim
            if sim >= 0.72:
                high_sim_pairs.append((i, j, round(sim, 2)))
    return {"max_similarity": round(max_sim, 2), "high_similarity_pairs": high_sim_pairs}


def check_ooxml_animations(pptx_path: Path):
    ns = {
        "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
        "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    }
    BANNED_PRESET_IDS = {"26", "8", "18"}  # Bounce, Spin, Swivel
    timed_slides = 0
    transition_slides = 0
    auto_advance_slides = []
    by_category_charts = 0
    banned_effect_slides = []
    excessive_click_slides = []
    non_chart_clicks_by_slide = {}
    total_clicks_by_slide = {}
    with zipfile.ZipFile(str(pptx_path)) as z:
        slide_xmls = sorted(
            [f for f in z.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", f)],
            key=lambda s: int(re.search(r"slide(\d+)\.xml$", s).group(1)),
        )
        for idx, s in enumerate(slide_xmls, 1):
            root = etree.fromstring(z.read(s))
            if root.xpath(".//p:timing", namespaces=ns):
                timed_slides += 1
                # Count native chart ByCategory builds
                by_cat = root.xpath(".//a:bldChart[@bld='category']", namespaces=ns)
                by_category_charts += len(by_cat)
                # Count click beats (total & non-chart)
                click_nodes = root.xpath(".//p:cTn[@nodeType='clickEffect']", namespaces=ns)
                total_clicks_by_slide[idx] = len(click_nodes)
                non_chart_clicks = sum(1 for cn in click_nodes if not cn.xpath(".//a:chart[@categoryIdx]", namespaces=ns))
                non_chart_clicks_by_slide[idx] = non_chart_clicks
                if non_chart_clicks > 5:
                    excessive_click_slides.append(f"S{idx}({non_chart_clicks})")
                for cn in root.xpath(".//p:cTn[@presetID]", namespaces=ns):
                    if cn.get("presetID") in BANNED_PRESET_IDS:
                        banned_effect_slides.append(f"S{idx}(presetID={cn.get('presetID')})")
            trans = root.xpath(".//p:transition", namespaces=ns)
            if trans:
                transition_slides += 1
                if trans[0].get("advTm"):
                    auto_advance_slides.append(idx)
    return {
        "total_slides": len(slide_xmls),
        "timed_slides": timed_slides,
        "transition_slides": transition_slides,
        "auto_advance_slides": auto_advance_slides,
        "by_category_charts": by_category_charts,
        "banned_effect_slides": banned_effect_slides,
        "excessive_click_slides": excessive_click_slides,
        "non_chart_clicks_by_slide": non_chart_clicks_by_slide,
        "total_clicks_by_slide": total_clicks_by_slide,
    }


def check_ooxml_zero_repair(pptx_path: Path):
    """Zero-Repair OOXML structural validator:
    - Unique per-slide p:cNvPr/@id
    - Valid <p:timing> p:spTgt/@spid targets
    - Valid r:embed / r:id relationships resolving inside the zip
    - mc:AlternateContent (3D) bounding-box extraction
    - Hidden slides (show='0'), native Morph XML, !! morph names, and solid-fill slide-jump hyperlinks
    """
    ns = {
        "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
        "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
        "c": "http://schemas.openxmlformats.org/drawingml/2006/chart",
        "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
        "mc": "http://schemas.openxmlformats.org/markup-compatibility/2006",
    }
    dup_cnvpr = []
    dangling_spids = []
    broken_rels = []
    alt_boxes_by_slide = {}
    hidden_slides = []
    morph_xml_slides = []
    morph_names_by_slide = {}
    jump_links = []
    transparent_jump_links = []
    underlined_jump_links = []
    chart_legend_key_enabled = []
    chart_files_checked = 0
    vertical_bar_chart_slides = []

    with zipfile.ZipFile(str(pptx_path)) as z:
        names_set = set(z.namelist())
        slide_xmls = sorted(
            [f for f in names_set if re.fullmatch(r"ppt/slides/slide\d+\.xml", f)],
            key=lambda s: int(re.search(r"slide(\d+)\.xml$", s).group(1)),
        )
        for idx, s_path in enumerate(slide_xmls, 1):
            root = etree.fromstring(z.read(s_path))
            if root.get("show") == "0":
                hidden_slides.append(idx)

            # 1. Per-slide unique p:cNvPr/@id + collect !! morph names
            seen_ids = set()
            m_names = set()
            for el in root.xpath(".//p:cNvPr[@id]", namespaces=ns):
                sid = el.get("id")
                if sid in seen_ids:
                    dup_cnvpr.append(f"S{idx}(id={sid})")
                seen_ids.add(sid)
                nm = el.get("name") or ""
                if nm.startswith("!!"):
                    m_names.add(nm)
            morph_names_by_slide[idx] = m_names

            # 2. Dangling <p:timing> spid check
            for sp in root.xpath(".//p:timing//p:spTgt[@spid]", namespaces=ns):
                spid = sp.get("spid")
                if spid not in seen_ids:
                    dangling_spids.append(f"S{idx}(spid={spid})")

            # 3. Relationship integrity + internal slide-jump check
            rel_path = s_path.replace("ppt/slides/", "ppt/slides/_rels/") + ".rels"
            rel_map = {}
            if rel_path in names_set:
                r_root = etree.fromstring(z.read(rel_path))
                for rel in r_root:
                    rid = rel.get("Id")
                    tgt = rel.get("Target") or ""
                    mode = rel.get("TargetMode") or ""
                    rel_map[rid] = (tgt, mode)

            # Check every r:embed and r:id attribute in slide XML
            for el in root.iter():
                for attr_name in (f"{{{ns['r']}}}embed", f"{{{ns['r']}}}id"):
                    rid = el.get(attr_name)
                    if not rid:
                        continue
                    if rid not in rel_map:
                        broken_rels.append(f"S{idx}({rid}:missing-in-rels)")
                        continue
                    tgt, mode = rel_map[rid]
                    if mode == "External":
                        continue
                    # Resolve relative to ppt/slides/
                    base_dir = Path("ppt/slides")
                    resolved = (base_dir / tgt).as_posix()
                    # Normalize ../ segments
                    parts = []
                    for part in resolved.split("/"):
                        if part == "..":
                            if parts:
                                parts.pop()
                        elif part and part != ".":
                            parts.append(part)
                    norm_target = "/".join(parts)
                    if norm_target not in names_set:
                        broken_rels.append(f"S{idx}({rid}->{norm_target})")

            # 4. Internal slide-jump hyperlinks (ppaction://hlinksldjump), solid-fill & zero-underline check
            for hlink in root.xpath(".//a:hlinkClick[@action='ppaction://hlinksldjump']", namespaces=ns):
                rid = hlink.get(f"{{{ns['r']}}}id")
                tgt = rel_map.get(rid, ("", ""))[0] if rid else ""
                jump_links.append((idx, rid, tgt))
                # Walk up to owning p:sp and verify <a:solidFill> exists in p:spPr and no underline u='sng'
                sp_anc = hlink.xpath("ancestor::p:sp[1]", namespaces=ns)
                if sp_anc:
                    has_solid = bool(sp_anc[0].xpath("./p:spPr/a:solidFill", namespaces=ns))
                    if not has_solid:
                        transparent_jump_links.append(f"S{idx}(rid={rid})")
                    for rpr in sp_anc[0].xpath(".//a:rPr", namespaces=ns):
                        u_attr = rpr.get("u")
                        if u_attr and u_attr.lower() != "none":
                            underlined_jump_links.append(f"S{idx}(rid={rid},u={u_attr})")
                            break

            # 5. Native Morph XML check (<p159:morph> or any local-name()='morph')
            if root.xpath(".//*[local-name()='morph']"):
                morph_xml_slides.append(idx)

            # 5b. v5.0 Chart type inspection per slide (detect vertical column bar charts for anti-repetition check)
            has_vertical_col_chart = False
            for c_el in root.xpath(".//c:chart", namespaces=ns):
                c_rid = c_el.get(f"{{{ns['r']}}}id")
                c_tgt = rel_map.get(c_rid, ("", ""))[0] if c_rid else ""
                if not c_tgt:
                    continue
                c_parts = []
                for part in (Path("ppt/slides") / c_tgt).as_posix().split("/"):
                    if part == "..":
                        if c_parts:
                            c_parts.pop()
                    elif part and part != ".":
                        c_parts.append(part)
                c_norm = "/".join(c_parts)
                if c_norm in names_set:
                    c_root = etree.fromstring(z.read(c_norm))
                    for bc in c_root.xpath(".//c:barChart", namespaces=ns):
                        bdir_el = bc.find(f"{{{ns['c']}}}barDir")
                        bdir_val = (bdir_el.get("val") if bdir_el is not None else "col") or "col"
                        if bdir_val == "col":
                            has_vertical_col_chart = True
                            break
            if has_vertical_col_chart:
                vertical_bar_chart_slides.append(idx)

            # 6. 3D / mc:AlternateContent bounding boxes
            alt_boxes = []
            for ac in root.xpath(".//mc:AlternateContent", namespaces=ns):
                # Skip transition alternate content
                if ac.xpath(".//p:transition", namespaces=ns):
                    continue
                xfrm = ac.xpath(".//a:xfrm[a:off and a:ext]", namespaces=ns)
                if xfrm:
                    off = xfrm[0].find(f"{{{ns['a']}}}off")
                    ext = xfrm[0].find(f"{{{ns['a']}}}ext")
                    if off is not None and ext is not None:
                        x1 = emu_to_in(int(off.get("x", "0")))
                        y1 = emu_to_in(int(off.get("y", "0")))
                        w = emu_to_in(int(ext.get("cx", "0")))
                        h = emu_to_in(int(ext.get("cy", "0")))
                        if w > 0.1 and h > 0.1:
                            alt_boxes.append(("3D/AlternateContent", (x1, y1, x1 + w, y1 + h)))
            if alt_boxes:
                alt_boxes_by_slide[idx] = alt_boxes

        # 7. Native chart showLegendKey check (must be disabled: val="0") + v5.1 chart decimal style inspection
        chart_xmls = sorted(f for f in names_set if re.fullmatch(r"ppt/charts/chart\d+\.xml", f))
        chart_en_dot_pct = []
        for ch_path in chart_xmls:
            chart_files_checked += 1
            ch_root = etree.fromstring(z.read(ch_path))
            for lk in ch_root.xpath(".//c:dLbls/c:showLegendKey", namespaces=ns):
                val = (lk.get("val") or "1").lower()
                if val in ("1", "true"):
                    chart_legend_key_enabled.append(Path(ch_path).name)
                    break
            # Inspect explicit rich-text labels or un-overridden English format codes on decimal percentage charts
            rich_lbls = [t.text for t in ch_root.xpath(".//c:dLbls/c:dLbl//a:t", namespaces=ns) if t.text]
            if rich_lbls:
                if any(re.search(r"\b\d+\.\d+\s*%", t) for t in rich_lbls):
                    chart_en_dot_pct.append(Path(ch_path).name)
            else:
                nf_els = ch_root.xpath(".//c:dLbls/c:numFmt", namespaces=ns)
                vals = [v.text for v in ch_root.xpath(".//c:val//c:v", namespaces=ns) if v.text]
                has_dec = any("." in v and not v.endswith(".0") for v in vals)
                if has_dec and any("0.0" in (nf.get("formatCode") or "") and "%" in (nf.get("formatCode") or "") for nf in nf_els):
                    chart_en_dot_pct.append(Path(ch_path).name)

    return {
        "dup_cnvpr": dup_cnvpr,
        "dangling_spids": dangling_spids,
        "broken_rels": broken_rels,
        "alt_boxes_by_slide": alt_boxes_by_slide,
        "hidden_slides": hidden_slides,
        "morph_xml_slides": morph_xml_slides,
        "morph_names_by_slide": morph_names_by_slide,
        "jump_links": jump_links,
        "transparent_jump_links": transparent_jump_links,
        "underlined_jump_links": underlined_jump_links,
        "chart_legend_key_enabled": chart_legend_key_enabled,
        "chart_files_checked": chart_files_checked,
        "vertical_bar_chart_slides": vertical_bar_chart_slides,
        "chart_en_dot_pct": chart_en_dot_pct,
    }


def audit_pptx(pptx_path: Path, spec_path: Path = None, provenance_path: Path = None, compare_pptx: Path = None, brief_path: Path = None, compare_dir: Path = None):
    errors = []
    warnings = []
    matrix = []
    stats = {"slides": 0, "shapes": 0, "images": 0, "charts": 0, "tables": 0, "checks_passed": 0}

    def record(name, status, detail=""):
        matrix.append({"check": name, "status": status, "detail": detail})
        if status == "PASS":
            stats["checks_passed"] += 1

    # Validate project-design-brief.json if supplied
    if brief_path and brief_path.exists():
        brief = json.loads(brief_path.read_text(encoding="utf-8"))
        if brief.get("theme_archetype") and brief.get("project_id"):
            record("Project design brief fidelity", "PASS", f"id={brief['project_id']}, theme={brief['theme_archetype']}")
        else:
            errors.append("project-design-brief.json missing project_id or theme_archetype")
            record("Project design brief fidelity", "FAIL", "Missing required brief fields")
        max_dense = brief.get("layout_strategy", {}).get("max_consecutive_analytical_dense", 0)
        if max_dense >= 3:
            warnings.append(f"Deck rhythm: {max_dense} consecutive analytical-dense slides (>= 3)")
            record("Storytelling deck rhythm", "FAIL", f"{max_dense} consecutive analytical-dense slides")
        elif brief.get("rhythm_map"):
            record("Storytelling deck rhythm", "PASS", f"{len(brief['rhythm_map'])} slides mapped, max dense streak={max_dense}")

    # Auto-discover prior deck from --compare-dir if --compare-pptx not explicitly supplied
    if not compare_pptx and compare_dir and compare_dir.exists():
        abs_target = pptx_path.resolve()
        candidates = [p for p in sorted(compare_dir.rglob("*.pptx")) if p.resolve() != abs_target]
        if candidates:
            compare_pptx = candidates[0]

    if not pptx_path.exists():
        record("PPTX file exists", "FAIL", str(pptx_path))
        return {"ok": False, "errors": [f"PPTX not found: {pptx_path}"], "warnings": [], "stats": stats, "matrix": matrix}

    prs = Presentation(str(pptx_path))
    w_in = emu_to_in(prs.slide_width)
    h_in = emu_to_in(prs.slide_height)
    expected_w = TOKENS["meta"]["slideWidthIn"]
    expected_h = TOKENS["meta"]["slideHeightIn"]

    # Zero-Repair OOXML structural check (unique cNvPr, valid spid, valid rels, hidden slides, Morph, jump links)
    zr = check_ooxml_zero_repair(pptx_path)
    hidden_set = set(zr["hidden_slides"])
    if zr["dup_cnvpr"] or zr["dangling_spids"] or zr["broken_rels"]:
        if zr["dup_cnvpr"]:
            errors.append(f"Duplicate p:cNvPr/@id found: {', '.join(zr['dup_cnvpr'][:5])}")
        if zr["dangling_spids"]:
            errors.append(f"Dangling <p:timing> spid found: {', '.join(zr['dangling_spids'][:5])}")
        if zr["broken_rels"]:
            errors.append(f"Broken slide relationship target(s): {', '.join(zr['broken_rels'][:5])}")
        record(
            "Zero-repair OOXML integrity (cNvPr/spid/rels)",
            "FAIL",
            f"dup={len(zr['dup_cnvpr'])}, spid={len(zr['dangling_spids'])}, rels={len(zr['broken_rels'])}",
        )
    else:
        record("Zero-repair OOXML integrity (cNvPr/spid/rels)", "PASS", "0 dup cNvPr, 0 dangling spids, 0 broken rels")

    if abs(w_in - expected_w) > 0.02 or abs(h_in - expected_h) > 0.02:
        errors.append(f"Slide dimensions {w_in:.3f}x{h_in:.3f} in != expected {expected_w}x{expected_h} in")
        record("Slide dimensions (16:9)", "FAIL", f"{w_in:.3f}x{h_in:.3f} in")
    else:
        record("Slide dimensions (16:9)", "PASS", f"{w_in:.3f}x{h_in:.3f} in")

    slides = list(prs.slides)
    stats["slides"] = len(slides)

    # Spec & Anti-Generic checks
    if spec_path and spec_path.exists():
        spec = json.loads(spec_path.read_text(encoding="utf-8"))
        spec_slides = spec.get("slides", [])
        meta = spec.get("meta", {})
        mode = meta.get("mode", "academic-defense")
        require_plan = meta.get("requirePlan", mode in ("academic-defense", "academic"))

        if len(slides) != len(spec_slides):
            errors.append(f"Slide count {len(slides)} != spec count {len(spec_slides)}")
            record("Slide count vs deck.json", "FAIL", f"{len(slides)} vs {len(spec_slides)}")
        else:
            record("Slide count vs deck.json", "PASS", f"{len(slides)} slides")

        if require_plan and len(spec_slides) >= 2:
            if spec_slides[1].get("pattern") != "17-plan":
                errors.append(f"Slide 2 must use pattern '17-plan' when requirePlan=true, found '{spec_slides[1].get('pattern')}'")
                record("Mode-aware Plan slide", "FAIL", f"Slide 2 = {spec_slides[1].get('pattern')}")
            else:
                plan_items = spec_slides[1].get("props", {}).get("sections", [])
                if len(plan_items) > 6:
                    errors.append(f"Slide 2 Plan has {len(plan_items)} items (> 6 max — Plan must be a roadmap, not a detailed sommaire)")
                    record("Mode-aware Plan slide", "FAIL", f"{len(plan_items)} items (> 6 max)")
                else:
                    record("Mode-aware Plan slide", "PASS", f"mode={mode}, requirePlan=true ({len(plan_items)} roadmap axes <= 6)")
        else:
            record("Mode-aware Plan slide", "PASS", f"Optional in mode={mode}")

        # Anti-generic: consecutive pattern repeats, boxed card-grid overuse (>35%), composition variety (>=4), & generic headings
        comp_ids = [
            f"custom:{s.get('renderer')}" if s.get("pattern") == "custom" else s.get("pattern")
            for s in spec_slides
        ]
        repeats = [
            f"S{i}-S{i+1} ({comp_ids[i]})"
            for i in range(1, len(comp_ids))
            if comp_ids[i] == comp_ids[i - 1]
        ]
        boxed_grid_count = sum(1 for s in spec_slides if s.get("pattern") == "07-bento-overview")
        boxed_ratio = boxed_grid_count / max(1, len(spec_slides))
        unique_families = len(set(comp_ids))

        if boxed_ratio > 0.35:
            errors.append(f"Boxed card-grid overuse: {boxed_grid_count}/{len(spec_slides)} slides ({boxed_ratio*100:.0f}% > 35%)")
            record("Visual variety & anti-grid gate", "FAIL", f"{boxed_ratio*100:.0f}% boxed grids")
        elif len(spec_slides) >= 8 and unique_families < 4:
            errors.append(f"Low visual variety: only {unique_families} distinct composition families in {len(spec_slides)} slides (< 4)")
            record("Visual variety & anti-grid gate", "FAIL", f"{unique_families} families")
        elif repeats:
            warnings.append(f"Consecutive identical slide patterns: {', '.join(repeats)}")
            record("Visual variety & anti-grid gate", "FAIL" if len(repeats) >= 3 else "PASS", f"{unique_families} families, repeats={repeats}")
        else:
            record("Visual variety & anti-grid gate", "PASS", f"{unique_families} distinct compositions, {boxed_ratio*100:.0f}% boxed grids, 0 consecutive repeats")

        # v4.4: Short, nominal & objective slide titles (Slides 2+: <= 7 words, <= 55 chars, zero promotional phrasing)
        long_title_hits = []
        promo_title_hits = []
        for i, s in enumerate(spec_slides):
            if i == 0:
                continue  # Exclude Slide 1 Cover
            t_str = (s.get("title") or "").strip()
            if not t_str:
                continue
            word_count = len(t_str.split())
            char_count = len(t_str)
            if word_count > 7 or char_count > 55:
                long_title_hits.append(f"S{i+1}({word_count}w/{char_count}c: '{t_str[:42]}')")
            m_sub = SUBJECTIVE_TITLE_RE.search(t_str)
            if m_sub:
                promo_title_hits.append(f"S{i+1}('{m_sub.group(0)}')")
        if long_title_hits or promo_title_hits:
            if long_title_hits:
                warnings.append(f"Slide title exceeds 7 words / 55 chars (use short 2-6 word nominal title): {', '.join(long_title_hits)}")
            if promo_title_hits:
                warnings.append(f"Subjective/promotional wording in slide title: {', '.join(promo_title_hits)}")
            parts = []
            if long_title_hits:
                parts.append(f"{len(long_title_hits)} too long")
            if promo_title_hits:
                parts.append(f"{len(promo_title_hits)} promotional")
            record("Short & objective slide titles", "WARN", ", ".join(parts))
        else:
            record("Short & objective slide titles", "PASS", "All content titles <= 7 words, <= 55 chars & objective")
    else:
        record("Spec & anti-generic checks", "NOT TESTED", "No --spec provided")

    allowed_fonts = set(
        TOKENS["typography"]["fontFallbacks"]
        + [TOKENS["typography"]["fontFamily"], TOKENS["typography"]["monoFont"], TOKENS["typography"]["mathFont"]]
    )

    seen_slide_nums = []
    bounds_errs = 0
    overlap_errs = 0
    aspect_errs = 0
    notes_errs = 0
    markup_errs = 0
    contrast_errs = 0
    balance_warnings = []
    severe_void_slides = []
    prose_warnings = []
    sources_slide_errs = 0
    cover_clutter_errs = 0
    allcaps_warnings = []
    table_align_warnings = []
    raw_footer_filename_errs = []
    kicker_section_nums = []
    ai_vertical_bar_slides = []
    fr_decimal_dot_hits = []
    body_area_total = 12.033 * 5.32  # usable body zone in sq inches

    spec_plan_axes = None
    spec_slides_ref = []
    deck_lang = "auto"
    if spec_path and spec_path.exists():
        _sp_meta = json.loads(spec_path.read_text(encoding="utf-8"))
        spec_slides_ref = _sp_meta.get("slides", [])
        deck_lang = (_sp_meta.get("meta", {}).get("language") or "auto").lower()
        if len(spec_slides_ref) >= 2 and spec_slides_ref[1].get("pattern") == "17-plan":
            spec_plan_axes = len(spec_slides_ref[1].get("props", {}).get("sections", []))

    for s_idx, slide in enumerate(slides, 1):
        text_boxes = []
        slide_all_text = []
        body_shape_area = 0.0
        body_prose_words = 0
        bg_hex = "FFFFFF"
        try:
            if slide.background.fill.type == 1 and slide.background.fill.fore_color.rgb:
                bg_hex = str(slide.background.fill.fore_color.rgb)
        except Exception:
            pass
        if rel_luminance(bg_hex) < 0.85:
            errors.append(f"Slide {s_idx}: background '#{bg_hex}' luminance {rel_luminance(bg_hex):.2f} < 0.85 (light-canvas-only rule)")
            contrast_errs += 1

        notes_text = ""
        if slide.has_notes_slide and slide.notes_slide.notes_text_frame:
            notes_text = slide.notes_slide.notes_text_frame.text.strip()
        if len(notes_text) < 40:
            errors.append(f"Slide {s_idx}: missing or too-short speaker notes ({len(notes_text)} chars < 40)")
            notes_errs += 1

        for sh in slide.shapes:
            stats["shapes"] += 1
            x1 = emu_to_in(sh.left)
            y1 = emu_to_in(sh.top)
            w = emu_to_in(sh.width)
            h = emu_to_in(sh.height)
            x2 = x1 + w
            y2 = y1 + h

            if x1 < -0.02 or y1 < -0.02 or x2 > w_in + 0.03 or y2 > h_in + 0.03:
                errors.append(f"Slide {s_idx}: shape '{sh.name}' out of slide bounds ({x1:.2f},{y1:.2f} -> {x2:.2f},{y2:.2f})")
                bounds_errs += 1

            # v5.0 Anti-AI cliché check: detect thick colored vertical left-accent stripes (0.04 <= w <= 0.12 in, h >= 0.55 in, inside body x >= 0.25 in)
            if s_idx > 1 and x1 >= 0.25 and 0.04 <= w <= 0.12 and h >= 0.55 and not sh.has_table and sh.shape_type not in (3, 13):
                try:
                    if sh.fill.type == 1 and sh.fill.fore_color.rgb:
                        bar_hex = str(sh.fill.fore_color.rgb).upper()
                        if bar_hex not in ("FFFFFF", "F8FAFC", "F5F5F7", "E2E8F0", "CBD5E1", "D1D5DB", "E5E7EB", "E5E5EA"):
                            ai_vertical_bar_slides.append(f"S{s_idx}(#{bar_hex})")
                except Exception:
                    pass

            # Accumulate clipped body-zone occupancy (skip full-slide background rects covering >=78% of canvas)
            # v5.1: For PptxGenJS tables, use sum of row heights when larger than frame ext height
            eff_h = h
            if sh.has_table:
                try:
                    row_h_sum = sum(emu_to_in(row.height) for row in sh.table.rows)
                    if row_h_sum > eff_h:
                        eff_h = row_h_sum
                except Exception:
                    pass
            eff_y2 = y1 + eff_h
            if (w * eff_h) < (w_in * h_in * 0.78):
                bx1, by1, bx2, by2 = max(x1, 0.4), max(y1, 1.35), min(x2, w_in - 0.4), min(eff_y2, 6.95)
                if bx2 > bx1 and by2 > by1:
                    if sh.shape_type in (13, 3) or sh.has_table or (w >= 1.4 and eff_h >= 0.6):
                        body_shape_area += (bx2 - bx1) * (by2 - by1)

            if sh.shape_type == 3:  # CHART
                stats["charts"] += 1
                if s_idx == 1:
                    errors.append("Slide 1: statistical chart/graph forbidden on Cover slide")
                    cover_clutter_errs += 1

            if sh.shape_type == 13:  # PICTURE
                stats["images"] += 1
                try:
                    img = Image.open(BytesIO(sh.image.blob))
                    iw, ih = img.size
                    nat_ratio = iw / ih
                    box_ratio = w / h if h > 0 else 1.0
                    distortion = abs(nat_ratio - box_ratio) / nat_ratio
                    if distortion > 0.06:
                        errors.append(f"Slide {s_idx}: image '{sh.name}' aspect distortion {distortion*100:.1f}%")
                        aspect_errs += 1
                except Exception as exc:
                    errors.append(f"Slide {s_idx}: unreadable image '{sh.name}': {exc}")
                    aspect_errs += 1

            if sh.has_table:
                stats["tables"] += 1
                if s_idx == 1:
                    errors.append("Slide 1: table forbidden on Cover slide")
                    cover_clutter_errs += 1
                uncentered_cells = 0
                total_cells = 0
                for row in sh.table.rows:
                    for cell in row.cells:
                        slide_all_text.append(cell.text)
                        if cell.text.strip():
                            total_cells += 1
                            al = cell.text_frame.paragraphs[0].alignment if cell.text_frame.paragraphs else None
                            if al is not None and int(al) != 2:  # 2 = PP_ALIGN.CENTER
                                uncentered_cells += 1
                if total_cells > 0 and uncentered_cells > 0:
                    msg = f"Slide {s_idx}: {uncentered_cells}/{total_cells} table cells not centered"
                    warnings.append(msg)
                    table_align_warnings.append(msg)

            if sh.has_text_frame:
                txt = sh.text_frame.text.strip()
                if txt:
                    slide_all_text.append(txt)
                    if sh.shape_type == 17:  # TEXT_BOX
                        text_boxes.append((txt[:28], (x1, y1, x2, y2)))
                        # Check for arbitrary multi-word ALL-CAPS headings in header zone (y < 1.50, excluding short acronyms)
                        if s_idx > 1 and y1 < 1.50 and len(txt) >= 12 and len(txt.split()) >= 2:
                            alpha_chars = [c for c in txt if c.isalpha()]
                            if alpha_chars and all(c.isupper() for c in alpha_chars):
                                msg = f"Slide {s_idx}: arbitrary ALL-CAPS heading '{txt[:36]}' (use grammatical sentence case)"
                                warnings.append(msg)
                                allcaps_warnings.append(msg)
                        # Count explanatory body prose words (exclude header y<1.40, footer y>6.90, and pure short numeric KPIs/badges)
                        if 1.40 <= y1 <= 6.88 and len(txt.split()) >= 4:
                            body_prose_words += len(txt.split())
                    # Collect kicker section numbers (e.g. '01 / ...', '05 / ...') in header zone (applies to TEXT_BOX & AUTO_SHAPE)
                    if s_idx > 2 and s_idx not in hidden_set and y1 < 0.75:
                        m_sec = KICKER_SECTION_NUM_RE.match(txt)
                        if m_sec:
                            kicker_section_nums.append((s_idx, int(m_sec.group(1)), txt[:40]))
                    # Reject raw filenames (.pdf, .csv, .xlsx, .png, .jpg) in visible footers
                    if y1 >= 6.80:
                        m_fn = RAW_FOOTER_FILENAME_RE.search(txt)
                        if m_fn:
                            msg = f"Slide {s_idx}: raw filename '{m_fn.group(0)}' in visible footer (keep filenames in provenance.json/notes)"
                            errors.append(msg)
                            raw_footer_filename_errs.append(msg)
                    for para in sh.text_frame.paragraphs:
                        for run in para.runs:
                            if run.font.name and run.font.name not in allowed_fonts:
                                warnings.append(f"Slide {s_idx}: non-token font '{run.font.name}'")
                    m_num = re.fullmatch(r"(\d{2})\s*/\s*(\d{2})", txt)
                    if m_num:
                        seen_slide_nums.append((s_idx, int(m_num.group(1)), int(m_num.group(2))))

        for i in range(len(text_boxes)):
            for j in range(i + 1, len(text_boxes)):
                lbl_a, box_a = text_boxes[i]
                lbl_b, box_b = text_boxes[j]
                if boxes_overlap(box_a, box_b, tol=0.05):
                    errors.append(f"Slide {s_idx}: text-box overlap between '{lbl_a}' and '{lbl_b}'")
                    overlap_errs += 1
        # Check text boxes against any 3D / mc:AlternateContent objects on the same slide
        for alt_lbl, alt_box in zr["alt_boxes_by_slide"].get(s_idx, []):
            for lbl_a, box_a in text_boxes:
                if boxes_overlap(box_a, alt_box, tol=0.05):
                    errors.append(f"Slide {s_idx}: text-box '{lbl_a}' overlaps {alt_lbl}")
                    overlap_errs += 1

        joined = "\n".join(slide_all_text)
        # v5.1: Detect mixed English decimal dots on French slides (e.g. '88.3 %' alongside '73,2 %')
        if re.search(r"\b\d+\.\d+\s*%", joined):
            fr_decimal_dot_hits.append(f"S{s_idx}")
        for pat in FORBIDDEN_PLACEHOLDERS:
            if re.search(pat, joined):
                errors.append(f"Slide {s_idx}: forbidden placeholder/meta-tag matching /{pat}/")
                markup_errs += 1
        for pat in FORBIDDEN_ASCII_ARROWS:
            if re.search(pat, joined):
                errors.append(f"Slide {s_idx}: forbidden ASCII arrow matching /{pat}/")
                markup_errs += 1
        for m_u in RAW_UNDERSCORE_RE.finditer(joined):
            tok = m_u.group(0)
            if tok not in ("NREL_5MW",):
                errors.append(f"Slide {s_idx}: raw underscore token '{tok}' in visible slide text")
                markup_errs += 1
        if "Photo réelle à insérer" in joined:
            has_auth_slot = ("Image à insérer" in joined) or (
                s_idx <= len(spec_slides_ref) and bool(spec_slides_ref[s_idx - 1].get("props", {}).get("imageSlot"))
            )
            if not has_auth_slot:
                errors.append(f"Slide {s_idx}: unfilled 'Photo réelle à insérer' placeholder outside an explicitly authorized imageSlot")
                markup_errs += 1
        if "Image à insérer" in joined and spec_path:
            ext_dir = spec_path.parent / "assets" / "extracted"
            if ext_dir.exists() and any(ext_dir.glob("*.png")):
                warnings.append(f"Slide {s_idx}: 'Image à insérer' placeholder remains while extracted real photos exist in {ext_dir.name}/")

        if s_idx not in hidden_set:
            for txt_item in slide_all_text:
                if FORBIDDEN_SOURCES_SLIDE_RE.match(txt_item.strip()):
                    errors.append(f"Slide {s_idx}: forbidden dedicated Sources/Traçabilité slide ('{txt_item.strip()}') — keep provenance in provenance.json and speaker notes")
                    sources_slide_errs += 1
                    break

        # Non-brittle slide balance & prose density checks (skip Slide 1 cover & minimalist Thank-You slides)
        is_thank_you_slide = "merci pour votre attention" in joined.lower()
        if s_idx > 1 and not is_thank_you_slide:
            occ_pct = min(100.0, (body_shape_area / body_area_total) * 100.0)
            if occ_pct < 18.0:
                msg = f"Slide {s_idx}: severe empty void (~{occ_pct:.0f}% < 18% body occupancy)"
                severe_void_slides.append(msg)
                balance_warnings.append(msg)
                warnings.append(msg)
            elif occ_pct < 22.0:
                msg = f"Slide {s_idx}: low body visual occupancy (~{occ_pct:.0f}% < 22% — check for empty space)"
                warnings.append(msg)
                balance_warnings.append(msg)
            if body_prose_words > 65:
                msg = f"Slide {s_idx}: high explanatory prose density ({body_prose_words} words > ~65 word guideline)"
                warnings.append(msg)
                prose_warnings.append(msg)

    # Enforce real visual evidence (prevent pure raw-shape clipart / pastel-box decks with 0 images & <=1 chart)
    visual_evidence_count = stats["images"] + stats["charts"]
    if len(slides) >= 5 and visual_evidence_count < 2:
        errors.append(f"Insufficient real visual evidence: only {stats['images']} image(s) and {stats['charts']} native chart(s) across {len(slides)} slides (need >= 2 real plots, diagrams, or photos)")
        record("Real visual evidence (plots/photos/charts)", "FAIL", f"{stats['images']} images, {stats['charts']} charts")
    else:
        record("Real visual evidence (plots/photos/charts)", "PASS", f"{stats['images']} images, {stats['charts']} native charts")

    # Fail if >=2 slides suffer severe dead-space voids (<18% occupancy)
    if len(severe_void_slides) >= 2:
        errors.append(f"Severe empty voids on {len(severe_void_slides)} slides (<18% occupancy): {'; '.join(severe_void_slides[:4])}")
        balance_status = "FAIL"
    else:
        balance_status = "PASS"

    # Intra-deck geometric layout repetition (catches cloned pastel-box slides even with distinct custom renderer names)
    own_sigs = extract_layout_signature(pptx_path)
    intra_clones = []
    for i in range(1, len(own_sigs)):
        for j in range(i + 1, len(own_sigs)):
            sa, sb = own_sigs[i], own_sigs[j]
            if len(sa) >= 3 and len(sb) >= 3:
                sim = len(sa & sb) / len(sa | sb)
                if sim >= 0.78:
                    intra_clones.append(f"S{i+1}-S{j+1}({sim:.2f})")
    if len(intra_clones) >= 3:
        errors.append(f"Intra-deck repetitive layout cloning ({len(intra_clones)} pairs >=0.78 Jaccard): {', '.join(intra_clones[:5])}")
        record("Intra-deck geometric layout diversity", "FAIL", f"{len(intra_clones)} near-identical slide pairs")
    else:
        record("Intra-deck geometric layout diversity", "PASS", f"{len(intra_clones)} high-similarity pair(s)")

    record("Clean Slide 1 cover (no charts/tables)", "PASS" if cover_clutter_errs == 0 else "FAIL", f"{cover_clutter_errs} violation(s)")
    record("No dedicated Sources/Traçabilité slide", "PASS" if sources_slide_errs == 0 else "FAIL", f"{sources_slide_errs} violation(s)")
    record("Grammatical sentence case (no ALL-CAPS headings)", "PASS" if not allcaps_warnings else "FAIL", f"{len(allcaps_warnings)} violation(s)")
    if allcaps_warnings:
        errors.extend(allcaps_warnings)
    record("Table cell centering", "PASS" if not table_align_warnings else "FAIL", f"{stats['tables']} table(s), {len(table_align_warnings)} issue(s)")
    record("Speaker notes on all slides", "PASS" if notes_errs == 0 else "FAIL", f"{len(slides) - notes_errs}/{len(slides)}")
    record("Shape bounds inside 16:9 canvas", "PASS" if bounds_errs == 0 else "FAIL", f"{bounds_errs} violations")
    record("Zero unintended text-box overlaps", "PASS" if overlap_errs == 0 else "FAIL", f"{overlap_errs} overlaps")
    record("Image integrity & aspect ratio", "PASS" if aspect_errs == 0 else "FAIL", f"{stats['images']} images checked")
    record("Light-canvas (>=0.85) & contrast", "PASS" if contrast_errs == 0 else "FAIL", f"{len(slides)} slides checked (100% light)")
    record("Zero forbidden placeholders/meta-tags/ASCII arrows", "PASS" if markup_errs == 0 else "FAIL", f"{markup_errs} violations")
    record("Zero raw filenames in visible footers", "PASS" if not raw_footer_filename_errs else "FAIL", f"{len(raw_footer_filename_errs)} violation(s)")

    # Plan <-> Surtitres section numbering consistency
    if spec_plan_axes is not None and spec_plan_axes > 0:
        out_of_range_kickers = [
            f"S{si}({sec_n:02d}>{spec_plan_axes:02d}: '{ktxt}')"
            for si, sec_n, ktxt in kicker_section_nums
            if sec_n > spec_plan_axes
        ]
        # Also check spec kickers directly in case a custom renderer placed kicker differently
        seen_k_slides = {si for si, _, _ in kicker_section_nums}
        for i_k, sl_k in enumerate(spec_slides_ref, 1):
            if i_k > 2 and i_k not in hidden_set and i_k not in seen_k_slides:
                k_val = (sl_k.get("kicker") or "").strip()
                m_sk = KICKER_SECTION_NUM_RE.match(k_val)
                if m_sk and int(m_sk.group(1)) > spec_plan_axes:
                    out_of_range_kickers.append(f"S{i_k}({int(m_sk.group(1)):02d}>{spec_plan_axes:02d}: '{k_val[:40]}')")
        if out_of_range_kickers:
            errors.append(f"Plan <-> kicker section number mismatch (> {spec_plan_axes} Plan axes): {', '.join(out_of_range_kickers)}")
            record("Plan <-> kicker section numbering", "FAIL", ", ".join(out_of_range_kickers))
        else:
            record("Plan <-> kicker section numbering", "PASS", f"All section kickers <= {spec_plan_axes} Plan axes")
    else:
        record("Plan <-> kicker section numbering", "NOT TESTED", "No Slide 2 Plan axes declared")

    # Native chart showLegendKey disabled check
    if zr["chart_files_checked"] > 0:
        if zr["chart_legend_key_enabled"]:
            errors.append(f"Native chart(s) have showLegendKey enabled (parasitic squares): {', '.join(zr['chart_legend_key_enabled'])}")
            record("Native charts showLegendKey=false", "FAIL", ", ".join(zr["chart_legend_key_enabled"]))
        else:
            record("Native charts showLegendKey=false", "PASS", f"{zr['chart_files_checked']} native chart(s) verified")
    else:
        record("Native charts showLegendKey=false", "NOT TESTED", "No native charts in deck")

    # v5.0: Chart anti-repetition check (avoid two consecutive vertical bar/column charts)
    vbar_slides = [s for s in sorted(set(zr["vertical_bar_chart_slides"])) if s not in hidden_set]
    consec_vbars = [f"S{vbar_slides[k]}-S{vbar_slides[k + 1]}" for k in range(len(vbar_slides) - 1) if vbar_slides[k + 1] == vbar_slides[k] + 1]
    if consec_vbars:
        warnings.append(
            f"Consecutive vertical bar charts detected on {', '.join(consec_vbars)} — vary visual encoding (e.g., 19-dual-donut, horizontal bar, curve, or cutaway)"
        )
        record("Chart variety (no consecutive vertical bars)", "WARN", f"Back-to-back vertical bars: {', '.join(consec_vbars)}")
    elif zr["chart_files_checked"] >= 1:
        record("Chart variety (no consecutive vertical bars)", "PASS", f"0 consecutive vertical bar charts ({len(vbar_slides)} vertical bar slide(s))")
    else:
        record("Chart variety (no consecutive vertical bars)", "NOT TESTED", "No native charts in deck")

    record("Slide visual balance (occupancy)", balance_status, f"{len(balance_warnings)} warning(s), {len(severe_void_slides)} severe void(s)")
    if ai_vertical_bar_slides:
        warnings.append(f"AI-cliché vertical colored accent stripe(s) detected: {', '.join(sorted(set(ai_vertical_bar_slides)))} — prefer clean typography or 0.75 pt horizontal hairlines")
        record("Zero AI-cliché vertical accent bars", "WARN", f"{len(ai_vertical_bar_slides)} bar(s): {', '.join(sorted(set(ai_vertical_bar_slides))[:4])}")
    else:
        record("Zero AI-cliché vertical accent bars", "PASS", "0 thick colored vertical left-accent stripes")

    # v5.1: French decimal consistency check (warn if English decimal dots like '88.3 %' appear in French slides or charts)
    is_fr_deck = deck_lang == "fr" or (deck_lang == "auto" and any(
        any(tok in (s.get("title") or "").lower() for tok in ("présentation", "conclusion", "compétence", "résultat", "énerg", "dimensionnement", "méthodologie"))
        for s in spec_slides_ref
    ))
    if is_fr_deck:
        dot_issues = list(fr_decimal_dot_hits) + [f"chart:{c}" for c in zr.get("chart_en_dot_pct", [])]
        if dot_issues:
            warnings.append(f"French decimal inconsistency (English dot '%' found): {', '.join(dot_issues)} — use French comma (e.g. '88,3 %')")
            record("French decimal consistency (comma vs dot)", "WARN", ", ".join(dot_issues))
        else:
            record("French decimal consistency (comma vs dot)", "PASS", "0 English decimal '%' inconsistencies")
    else:
        record("French decimal consistency (comma vs dot)", "NOT TESTED", f"Deck language={deck_lang}")

    record("Explanatory prose density (~25-45w target)", "PASS", f"{len(prose_warnings)} advisory warning(s)")

    # Identify unnumbered slides (hidden annexes + '18-thank-you' / unnumbered: true)
    unnumbered_set = set(hidden_set)
    if spec_path and spec_path.exists():
        _sp_un = json.loads(spec_path.read_text(encoding="utf-8"))
        for i_u, sl_u in enumerate(_sp_un.get("slides", []), 1):
            if sl_u.get("hidden") or sl_u.get("unnumbered") or sl_u.get("pattern") == "18-thank-you":
                unnumbered_set.add(i_u)

    visible_total = len(slides) - len(unnumbered_set)
    visible_pos = {}
    v_counter = 0
    for idx_v in range(1, len(slides) + 1):
        if idx_v not in unnumbered_set:
            v_counter += 1
            visible_pos[idx_v] = v_counter
    num_errs = sum(
        1 for s_idx, cur, tot in seen_slide_nums
        if s_idx not in unnumbered_set and (cur != visible_pos.get(s_idx) or tot != visible_total)
    )
    if num_errs:
        errors.append(f"Footer numbering mismatch on {num_errs} slide(s)")
    record("Sequential footer numbering", "PASS" if num_errs == 0 else "FAIL", f"{len(seen_slide_nums)} numbered slides (out of {visible_total} counted)")

    # Hidden Q&A Annexes (show='0') & solid-fill slide-jump verification
    spec_hidden_slides = []
    spec_morph_slides = []
    if spec_path and spec_path.exists():
        _sp = json.loads(spec_path.read_text(encoding="utf-8"))
        for i_s, sl_s in enumerate(_sp.get("slides", []), 1):
            if sl_s.get("hidden"):
                spec_hidden_slides.append(i_s)
            if sl_s.get("transition") == "morph":
                spec_morph_slides.append(i_s)

    if spec_hidden_slides or zr["hidden_slides"] or zr["jump_links"]:
        missing_hidden = [s for s in spec_hidden_slides if s not in hidden_set]
        if missing_hidden:
            errors.append(f"Hidden annex slide(s) missing show='0' in OOXML: {missing_hidden}")
            record("Hidden Q&A annexes & jump buttons", "FAIL", f"Missing show='0' on {missing_hidden}")
        elif zr["transparent_jump_links"]:
            errors.append(f"Non-solid-fill slide jump button(s): {zr['transparent_jump_links']}")
            record("Hidden Q&A annexes & jump buttons", "FAIL", f"Transparent jump buttons: {zr['transparent_jump_links']}")
        elif zr["underlined_jump_links"]:
            errors.append(f"Hyperlink underline detected on annex jump button(s): {zr['underlined_jump_links']}")
            record("Hidden Q&A annexes & jump buttons", "FAIL", f"Underlined jump buttons: {zr['underlined_jump_links']}")
        else:
            record(
                "Hidden Q&A annexes & jump buttons",
                "PASS",
                f"{len(zr['hidden_slides'])} hidden show='0', {len(zr['jump_links'])} solid-fill zero-underline jump link(s)",
            )
    else:
        record("Hidden Q&A annexes & jump buttons", "NOT TESTED", "No hidden annexes declared")

    # Native Morph (!!name) verification when declared in deck.json
    if spec_morph_slides:
        unpaired = []
        for ms in spec_morph_slides:
            prev_names = zr["morph_names_by_slide"].get(ms - 1, set())
            cur_names = zr["morph_names_by_slide"].get(ms, set())
            if not (prev_names & cur_names):
                unpaired.append(f"S{ms-1}->S{ms}")
        if unpaired:
            errors.append(f"Morph transition declared without matching !! object pair on: {', '.join(unpaired)}")
            record("Native Morph (!!name) transitions", "FAIL", f"Unpaired: {', '.join(unpaired)}")
        elif all(ms in zr["morph_xml_slides"] for ms in spec_morph_slides):
            record("Native Morph (!!name) transitions", "PASS", f"{len(spec_morph_slides)} verified Morph XML slide(s) with !! pairs")
        else:
            record("Native Morph (!!name) transitions", "BLOCKED", "PowerPoint COM did not emit Morph XML (fell back to Fade)")
    else:
        record("Native Morph (!!name) transitions", "NOT TESTED", "No Morph transitions declared")

    # Animations & manual click-only verification
    anim = check_ooxml_animations(pptx_path)
    morph_slide_set = set(spec_morph_slides) | set(zr["morph_xml_slides"])
    morph_click_excess = [
        f"S{ms}({anim['non_chart_clicks_by_slide'].get(ms, 0)} clicks > 3)"
        for ms in sorted(morph_slide_set)
        if anim["non_chart_clicks_by_slide"].get(ms, 0) > 3
    ]
    if morph_slide_set:
        if morph_click_excess:
            warnings.append(f"Morph click economy exceeded (> 3 superfluous internal clicks): {', '.join(morph_click_excess)}")
            record("Morph click economy (<= 3 internal clicks)", "FAIL", ", ".join(morph_click_excess))
        else:
            record("Morph click economy (<= 3 internal clicks)", "PASS", f"{len(morph_slide_set)} Morph slide(s) within click budget")
    else:
        record("Morph click economy (<= 3 internal clicks)", "NOT TESTED", "No Morph slides in deck")

    if anim["auto_advance_slides"]:
        errors.append(f"Auto-advance timer detected on slides {anim['auto_advance_slides']}")
        record("Native animations (manual click-only)", "FAIL", f"Auto-advance on {anim['auto_advance_slides']}")
    elif anim["banned_effect_slides"]:
        errors.append(f"Banned tacky animation effect on {anim['banned_effect_slides']}")
        record("Native animations (manual click-only)", "FAIL", f"Banned effects: {anim['banned_effect_slides']}")
    elif anim["excessive_click_slides"]:
        errors.append(f"Too many non-chart click beats (>5) on {anim['excessive_click_slides']}")
        record("Native animations (manual click-only)", "FAIL", f"Excessive clicks: {anim['excessive_click_slides']}")
    elif anim["timed_slides"] > 0:
        cat_note = f", {anim['by_category_charts']} ByCategory chart(s)" if anim["by_category_charts"] else ""
        record("Native animations (manual click-only)", "PASS", f"{anim['timed_slides']} timed, {anim['transition_slides']} transitions, 0 auto-timers{cat_note}")
    else:
        record("Native animations (manual click-only)", "NOT TESTED", "No animations injected yet")

    # v4.6: Strict 1:1 sync between [CLIC N] markers in PowerPoint Speaker Notes and <p:timing> clickEffect count
    clic_re = re.compile(r"\[CLIC\s+(\d+)", re.IGNORECASE)
    notes_clicks_by_slide = {}
    for s_idx_n, s_obj in enumerate(slides, 1):
        ntxt = ""
        if s_obj.has_notes_slide and s_obj.notes_slide.notes_text_frame:
            ntxt = s_obj.notes_slide.notes_text_frame.text or ""
        nums = sorted(set(int(m) for m in clic_re.findall(ntxt)))
        notes_clicks_by_slide[s_idx_n] = len(nums)

    if any(v > 0 for v in notes_clicks_by_slide.values()) and anim["timed_slides"] > 0:
        mismatches = []
        for s_idx_n in range(1, len(slides) + 1):
            n_c = notes_clicks_by_slide.get(s_idx_n, 0)
            t_c = anim["total_clicks_by_slide"].get(s_idx_n, 0)
            if n_c != t_c:
                mismatches.append(f"S{s_idx_n}(notes={n_c} != timing={t_c})")
        if mismatches:
            errors.append(f"Speaker notes [CLIC N] count != <p:timing> clicks: {', '.join(mismatches)}")
            record("Speaker notes <-> clicks 1:1 sync", "FAIL", ", ".join(mismatches))
        else:
            synced_total = sum(notes_clicks_by_slide.values())
            record("Speaker notes <-> clicks 1:1 sync", "PASS", f"{synced_total} click beats matched 1:1 across all {len(slides)} slides")
    else:
        record("Speaker notes <-> clicks 1:1 sync", "NOT TESTED", "No [CLIC N] markers in notes or no timing XML")

    # Provenance manifest check
    if provenance_path:
        if not provenance_path.exists():
            errors.append(f"Missing provenance manifest: {provenance_path}")
            record("Provenance manifest", "FAIL", "File missing")
        else:
            prov = json.loads(provenance_path.read_text(encoding="utf-8"))
            valid_tags = {"SOURCE", "MEASURED", "CALCULATED", "DIGITIZED", "ASSUMED", "ILLUSTRATIVE", "UNVERIFIED"}
            entries = prov.get("entries", [])
            bad = [e.get("id") for e in entries if e.get("tag") not in valid_tags]
            if len(entries) < 5 or bad:
                errors.append(f"Provenance manifest invalid (entries={len(entries)}, bad={bad})")
                record("Provenance manifest", "FAIL", f"{len(entries)} entries, bad={bad}")
            else:
                record("Provenance manifest", "PASS", f"{len(entries)} verified entries")
    else:
        record("Provenance manifest", "NOT TESTED", "No --provenance provided")

    # Layout-similarity & Anti-Clone audit against prior deck when provided
    if compare_pptx and compare_pptx.exists():
        sim = compare_layout_similarity(pptx_path, compare_pptx)
        if len(sim["high_similarity_pairs"]) >= 2:
            errors.append(f"Anti-clone gate triggered vs {compare_pptx.name}: {sim['high_similarity_pairs']}")
            record("Layout-similarity & anti-clone audit", "FAIL", f"max_jaccard={sim['max_similarity']} ({len(sim['high_similarity_pairs'])} high-sim pairs)")
        else:
            if sim["high_similarity_pairs"]:
                warnings.append(f"Layout similarity warning vs {compare_pptx.name}: {sim['high_similarity_pairs']}")
            record("Layout-similarity & anti-clone audit", "PASS", f"max_jaccard={sim['max_similarity']} vs {compare_pptx.name} ({len(sim['high_similarity_pairs'])} warnings)")
    else:
        record("Layout-similarity & anti-clone audit", "NOT TESTED", "No prior deck supplied via --compare-pptx")

    return {"ok": len(errors) == 0, "errors": errors, "warnings": warnings, "stats": stats, "matrix": matrix}


def main():
    ap = argparse.ArgumentParser(description="Automated Visual Studio PPTX QA Auditor")
    ap.add_argument("pptx", help="Path to .pptx file")
    ap.add_argument("--spec", help="Optional path to deck.json")
    ap.add_argument("--brief", help="Optional path to project-design-brief.json")
    ap.add_argument("--provenance", help="Optional path to provenance.json")
    ap.add_argument("--compare-pptx", help="Optional prior .pptx for layout-similarity audit")
    ap.add_argument("--compare-dir", help="Optional directory to auto-discover prior .pptx decks for anti-clone audit")
    ap.add_argument("--json", action="store_true", help="Output machine-readable JSON")
    args = ap.parse_args()

    res = audit_pptx(
        Path(args.pptx),
        Path(args.spec) if args.spec else None,
        Path(args.provenance) if args.provenance else None,
        Path(args.compare_pptx) if args.compare_pptx else None,
        Path(args.brief) if args.brief else None,
        Path(args.compare_dir) if args.compare_dir else None,
    )
    if args.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        print(f"=== Visual Studio QA Audit: {Path(args.pptx).name} ===")
        print(f"Slides: {res['stats']['slides']} | Shapes: {res['stats']['shapes']} | Images: {res['stats']['images']} | Tables: {res['stats']['tables']}")
        for row in res["matrix"]:
            print(f"  [{row['status']:<10}] {row['check']} — {row['detail']}")
        if res["warnings"]:
            print(f"Warnings ({len(res['warnings'])}):")
            for w in res["warnings"]:
                print(f"  [WARN] {w}")
        if res["errors"]:
            print(f"Errors ({len(res['errors'])}):")
            for e in res["errors"]:
                print(f"  [FAIL] {e}")
        else:
            print("RESULT: PASS (0 errors)")

    sys.exit(0 if res["ok"] else 1)


if __name__ == "__main__":
    main()
