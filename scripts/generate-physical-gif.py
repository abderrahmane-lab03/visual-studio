#!/usr/bin/env python3
"""
Visual Studio (v5.0) — Living 3D Physical Phenomenon GIF Generator & Coordinate Grid Mapper

Animates zero-text 3D engineering cutaways (airflow, fluid loops, solar radiation, heat transfer,
electrical current, acoustic waves) into silky-smooth, zero-codec looping GIFs with:
  - Pixel coordinate grid mapper (--grid) so waypoints match exact image geometry
  - Smooth arc-length parameterized comet-tail particle streams
  - Pulsing sensor LEDs / thermal glows / solar halos and rising/falling mist emitters
  - Shared single global palette quantized from Frame 0 (zero palette flicker, compact size)
  - PDF-safe Frame 0 (complete distributed flow visible immediately on static PDF export)

Usage:
  1. Generate a labeled pixel coordinate grid over a base cutaway PNG:
       python scripts/generate-physical-gif.py --grid base_cutaway.png --out grid_cutaway.png --step 100

  2. Synthesize a looping physical phenomenon GIF from a JSON animation config:
       python scripts/generate-physical-gif.py --config anim_config.json
"""
import argparse
import json
import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont


def hex_to_rgb(hex_color: str) -> tuple:
    h = str(hex_color or "#0B5CAD").strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6:
        return (11, 92, 173)
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def sample_polyline(pts, n_samples: int = 360):
    """Arc-length parameterized smooth interpolation along polyline waypoints."""
    arr = np.array(pts, dtype=float)
    if len(arr) < 2:
        raise ValueError("Each stream requires at least 2 [x, y] waypoints.")
    diffs = np.diff(arr, axis=0)
    seglens = np.hypot(diffs[:, 0], diffs[:, 1])
    cum = np.concatenate([[0.0], np.cumsum(seglens)])
    total = float(cum[-1])
    if total <= 1e-6:
        return np.full(n_samples, arr[0, 0]), np.full(n_samples, arr[0, 1])
    s = np.linspace(0.0, total, n_samples)
    xs = np.interp(s, cum, arr[:, 0])
    ys = np.interp(s, cum, arr[:, 1])
    # Gentle corner rounding while preserving exact start/end anchors
    if len(arr) > 2:
        k = 7
        kernel = np.ones(k) / k
        for _ in range(2):
            xs_s = np.convolve(np.pad(xs, k // 2, mode="edge"), kernel, mode="valid")
            ys_s = np.convolve(np.pad(ys, k // 2, mode="edge"), kernel, mode="valid")
            xs[1:-1], ys[1:-1] = xs_s[1:-1], ys_s[1:-1]
    return xs, ys


def draw_comet(
    overlay_draw: ImageDraw.ImageDraw,
    xs: np.ndarray,
    ys: np.ndarray,
    u: float,
    color_rgb: tuple,
    radius: float = 5.5,
    tail_len: float = 0.12,
    alpha_max: int = 225,
    fade_ends: bool = True,
):
    """Draw a smooth luminous comet-tail tracer particle at normalized arc position u in [0, 1)."""
    n = len(xs)
    end_fade = 1.0
    if fade_ends:
        if u < 0.08:
            end_fade = u / 0.08
        elif u > 0.92:
            end_fade = (1.0 - u) / 0.08
    if end_fade <= 0.02:
        return

    steps = 12
    for k in range(steps, -1, -1):
        frac = k / steps
        uk = u - frac * tail_len
        if uk < 0.0 or uk > 1.0:
            continue
        idx = min(n - 1, max(0, int(uk * (n - 1))))
        px, py = float(xs[idx]), float(ys[idx])
        r = radius * (1.0 - 0.68 * frac)
        a = int(alpha_max * end_fade * ((1.0 - frac) ** 1.45))
        if a <= 3 or r < 0.8:
            continue
        overlay_draw.ellipse([px - r, py - r, px + r, py + r], fill=(*color_rgb, a))

    # Crisp bright head core
    idx0 = min(n - 1, max(0, int(u * (n - 1))))
    px, py = float(xs[idx0]), float(ys[idx0])
    rc = radius * 0.45
    ac = int(245 * end_fade)
    overlay_draw.ellipse([px - rc, py - rc, px + rc, py + rc], fill=(255, 255, 255, ac))


def render_coordinate_grid(image_path: Path, out_path: Path, step: int = 100, minor_step: int = 50) -> dict:
    """Overlay a crisp coordinate grid with pixel labels onto any cutaway PNG for exact waypoint mapping."""
    base = Image.open(image_path).convert("RGBA")
    W, H = base.size
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)

    try:
        font = ImageFont.truetype("segoeui.ttf", max(12, min(18, W // 85)))
    except Exception:
        font = ImageFont.load_default()

    # Minor grid lines
    if minor_step and minor_step > 0:
        for x in range(0, W, minor_step):
            if x % step != 0:
                dr.line([(x, 0), (x, H)], fill=(148, 163, 184, 70), width=1)
        for y in range(0, H, minor_step):
            if y % step != 0:
                dr.line([(0, y), (W, y)], fill=(148, 163, 184, 70), width=1)

    # Major grid lines + high-contrast coordinate pills
    for x in range(0, W, step):
        dr.line([(x, 0), (x, H)], fill=(11, 92, 173, 140), width=1)
        lbl = str(x)
        dr.rectangle([x + 2, 2, x + 44, 22], fill=(255, 255, 255, 215))
        dr.text((x + 5, 4), lbl, fill=(11, 92, 173, 255), font=font)

    for y in range(0, H, step):
        dr.line([(0, y), (W, y)], fill=(11, 92, 173, 140), width=1)
        lbl = str(y)
        dr.rectangle([2, y + 2, 44, y + 22], fill=(255, 255, 255, 215))
        dr.text((5, y + 4), lbl, fill=(185, 28, 28, 255), font=font)

    comp = Image.alpha_composite(base, ov).convert("RGB")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    comp.save(out_path)
    return {"out": str(out_path), "width": W, "height": H, "step": step}


def save_quantized_gif(pil_frames, out_path: Path, duration_ms: int = 70, frame0_hold_ms: int = None, max_colors: int = 256):
    """Save looping GIF using ONE shared global palette quantized from Frame 0 (zero flicker)."""
    if not pil_frames:
        raise ValueError("At least one frame is required.")
    q0 = pil_frames[0].convert("RGB").quantize(colors=max_colors, method=Image.Quantize.MEDIANCUT)
    qframes = [q0]
    for fr in pil_frames[1:]:
        qframes.append(fr.convert("RGB").quantize(palette=q0, dither=Image.Dither.FLOYDSTEINBERG))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    durations = [int(frame0_hold_ms) if frame0_hold_ms else int(duration_ms)] + [int(duration_ms)] * (len(qframes) - 1)
    qframes[0].save(
        str(out_path),
        save_all=True,
        append_images=qframes[1:],
        duration=durations,
        loop=0,
        optimize=True,
    )
    return {
        "out": str(out_path),
        "frames": len(qframes),
        "width": qframes[0].size[0],
        "height": qframes[0].size[1],
        "size_kb": round(out_path.stat().st_size / 1024.0, 1),
    }


def build_from_config(config_path: Path) -> dict:
    cfg = json.loads(config_path.read_text(encoding="utf-8"))
    cfg_dir = config_path.parent

    base_rel = cfg.get("base_image")
    if not base_rel:
        raise ValueError("Config missing required 'base_image' path.")
    base_path = Path(base_rel)
    if not base_path.is_absolute():
        base_path = (cfg_dir / base_path).resolve()

    out_rel = cfg.get("out_gif")
    if not out_rel:
        raise ValueError("Config missing required 'out_gif' path.")
    out_path = Path(out_rel)
    if not out_path.is_absolute():
        out_path = (cfg_dir / out_path).resolve()

    base = Image.open(base_path).convert("RGBA")
    orig_w, orig_h = base.size
    target_w = int(cfg.get("target_width") or min(1080, orig_w))
    scale = float(target_w) / float(orig_w) if target_w < orig_w else 1.0
    W, H = int(round(orig_w * scale)), int(round(orig_h * scale))
    if scale != 1.0:
        base = base.resize((W, H), Image.Resampling.LANCZOS)

    n_frames = max(6, int(cfg.get("n_frames", 24)))
    duration_ms = max(30, int(cfg.get("duration_ms", 70)))
    frame0_hold_ms = cfg.get("frame0_hold_ms")
    blur_radius = float(cfg.get("blur_radius", 2.2))
    max_colors = int(cfg.get("max_colors", 256))

    # Pre-sample all polyline streams
    prepared_streams = []
    for st in cfg.get("streams", []):
        pts = [(float(x) * scale, float(y) * scale) for x, y in st["points"]]
        xs, ys = sample_polyline(pts, n_samples=int(st.get("samples", 360)))
        prepared_streams.append({
            "xs": xs,
            "ys": ys,
            "color": hex_to_rgb(st.get("color", "#0B5CAD")),
            "count": max(1, int(st.get("count", 2))),
            "radius": float(st.get("radius", 5.5)) * (scale if st.get("scale_radius", False) else 1.0),
            "tail_len": float(st.get("tail_len", 0.14)),
            "alpha": int(st.get("alpha", 225)),
            "phase_offset": float(st.get("phase_offset", 0.0)),
            "fade_ends": bool(st.get("fade_ends", True)),
        })

    pulses = cfg.get("pulses", [])
    mists = cfg.get("mist", [])

    frames = []
    for f in range(n_frames):
        t = f / float(n_frames)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dr = ImageDraw.Draw(ov)

        # 1. Comet-tail fluid/airflow/energy particle streams
        for st in prepared_streams:
            cnt = st["count"]
            for i in range(cnt):
                u = (t + (i / float(cnt)) + st["phase_offset"]) % 1.0
                draw_comet(
                    dr,
                    st["xs"],
                    st["ys"],
                    u,
                    st["color"],
                    radius=st["radius"],
                    tail_len=st["tail_len"],
                    alpha_max=st["alpha"],
                    fade_ends=st["fade_ends"],
                )

        # 2. Pulsing status LEDs / solar halos / thermal spots
        for p in pulses:
            px = float(p["x"]) * scale
            py = float(p["y"]) * scale
            pulse = 0.5 + 0.5 * math.sin(2.0 * math.pi * (t + float(p.get("phase_offset", 0.0))))
            rx = (float(p.get("rx", p.get("radius", 8.0))) + float(p.get("expand", 3.5)) * pulse) * scale
            ry = (float(p.get("ry", p.get("rx", p.get("radius", 8.0)))) + float(p.get("expand", 3.5)) * pulse) * scale
            a_min = int(p.get("min_alpha", 45))
            a_max = int(p.get("max_alpha", 160))
            alpha = int(a_min + (a_max - a_min) * pulse)
            col = hex_to_rgb(p.get("color", "#22C55E"))
            dr.ellipse([px - rx, py - ry, px + rx, py + ry], fill=(*col, alpha))
            if p.get("core_radius"):
                cr = float(p["core_radius"]) * scale
                cc = hex_to_rgb(p.get("core_color", p.get("color", "#22C55E")))
                dr.ellipse([px - cr, py - cr, px + cr, py + cr], fill=(*cc, 240))

        # 3. Drifting vapor / steam / smoke emitters
        for m in mists:
            cnt = max(1, int(m.get("count", 4)))
            col = hex_to_rgb(m.get("color", "#E1F2FF"))
            r0 = float(m.get("radius_start", 2.5))
            r1 = float(m.get("radius_end", 5.0))
            a_max = int(m.get("alpha", 130))
            x0, y0 = float(m["x"]), float(m["y"])
            dx, dy = float(m.get("dx", 0.0)), float(m.get("dy", 36.0))
            spread_x = float(m.get("spread_x", 6.0))
            for k in range(cnt):
                um = (t + k / float(cnt)) % 1.0
                mx = (x0 + (k - (cnt - 1) / 2.0) * spread_x + dx * um + math.sin(um * 6.0) * 3.0) * scale
                my = (y0 + dy * um) * scale
                mr = (r0 + (r1 - r0) * um) * scale
                ma = int(a_max * math.sin(math.pi * um))
                if ma > 2:
                    dr.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(*col, ma))

        if blur_radius > 0:
            glow = ov.filter(ImageFilter.GaussianBlur(radius=blur_radius))
            comp = Image.alpha_composite(base, glow)
            comp = Image.alpha_composite(comp, ov)
        else:
            comp = Image.alpha_composite(base, ov)
        frames.append(comp)

    return save_quantized_gif(
        frames,
        out_path,
        duration_ms=duration_ms,
        frame0_hold_ms=frame0_hold_ms,
        max_colors=max_colors,
    )


def main():
    ap = argparse.ArgumentParser(description="Visual Studio v5.0 — Living 3D Physical Phenomenon GIF Generator")
    ap.add_argument("--grid", help="Path to base cutaway PNG/JPG to render a pixel coordinate overlay grid")
    ap.add_argument("--out", help="Output path for --grid mode")
    ap.add_argument("--step", type=int, default=100, help="Major grid spacing in px (default: 100)")
    ap.add_argument("--minor-step", type=int, default=50, help="Minor grid spacing in px (default: 50)")
    ap.add_argument("--config", help="Path to JSON animation specification for GIF synthesis")
    args = ap.parse_args()

    if args.grid:
        src = Path(args.grid)
        out = Path(args.out) if args.out else src.with_name(f"grid_{src.stem}.png")
        res = render_coordinate_grid(src, out, step=args.step, minor_step=args.minor_step)
        print(f"Rendered coordinate grid ({res['width']}x{res['height']} px, step={res['step']}) -> {res['out']}")
    elif args.config:
        res = build_from_config(Path(args.config))
        print(f"Generated physical GIF ({res['frames']} frames, {res['width']}x{res['height']}, {res['size_kb']} KB) -> {res['out']}")
    else:
        ap.error("Specify either --grid <image> or --config <anim.json>.")


if __name__ == "__main__":
    main()
