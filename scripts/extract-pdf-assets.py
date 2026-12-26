#!/usr/bin/env python3
"""
Visual Studio (v3.1) — Source PDF Media Extractor (PyMuPDF)
Extracts high-resolution embedded photographs and figures from engineering source PDFs
into <project-dir>/assets/extracted/ so real project media replaces placeholder boxes.

Usage:
  python scripts/extract-pdf-assets.py --pdf <source.pdf> --out <dir/assets/extracted> [--min-dim 200]
"""
import argparse
import json
from pathlib import Path
import pymupdf


def extract_pdf_images(pdf_path: Path, outdir: Path, min_dim: int = 180, pages: list[int] = None) -> list[dict]:
    if not pdf_path.exists():
        raise FileNotFoundError(f"Source PDF not found: {pdf_path}")

    outdir.mkdir(parents=True, exist_ok=True)
    doc = pymupdf.open(str(pdf_path))
    seen_xrefs = set()
    manifest = []

    target_pages = pages or list(range(1, len(doc) + 1))
    for pno in target_pages:
        if pno < 1 or pno > len(doc):
            continue
        page = doc[pno - 1]
        imgs = page.get_images(full=True)
        for idx, info in enumerate(imgs, 1):
            xref = info[0]
            if xref in seen_xrefs:
                continue
            seen_xrefs.add(xref)
            base = doc.extract_image(xref)
            w, h = base["width"], base["height"]
            if w < min_dim or h < min_dim:
                continue
            ext = base.get("ext", "png")
            fname = f"p{pno:02d}_img{idx:02d}_{w}x{h}.{ext}"
            dest = outdir / fname
            dest.write_bytes(base["image"])
            manifest.append({
                "file": fname,
                "page": pno,
                "width": w,
                "height": h,
                "aspect": round(w / h, 2),
                "bytes": len(base["image"]),
            })

    (outdir / "extracted-manifest.json").write_text(
        json.dumps({"source_pdf": str(pdf_path), "images": manifest}, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return manifest


def main():
    ap = argparse.ArgumentParser(description="Extract high-resolution images from a source PDF.")
    ap.add_argument("--pdf", required=True, help="Path to source PDF")
    ap.add_argument("--out", required=True, help="Output directory (e.g. examples/<proj>/assets/extracted)")
    ap.add_argument("--min-dim", type=int, default=180, help="Minimum width and height in pixels")
    ap.add_argument("--pages", nargs="*", type=int, help="Optional 1-indexed page numbers to extract")
    args = ap.parse_args()

    items = extract_pdf_images(Path(args.pdf), Path(args.out), min_dim=args.min_dim, pages=args.pages)
    print(f"Extracted {len(items)} image(s) from {Path(args.pdf).name} -> {args.out}")
    for it in items:
        print(f"  p{it['page']:02d}: {it['file']} ({it['width']}x{it['height']}, ratio={it['aspect']})")


if __name__ == "__main__":
    main()
