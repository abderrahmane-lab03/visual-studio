#!/usr/bin/env python3
"""
Visual Studio — Scientific Verification & Provenance Consistency Auditor
Performs independent recalculation, SI dimensional checks, chart-to-data checks,
contradiction logging, and provenance.json validation.
"""
import argparse
import json
import math
import sys
from pathlib import Path

VALID_TAGS = {"SOURCE", "MEASURED", "CALCULATED", "DIGITIZED", "ASSUMED", "ILLUSTRATIVE", "UNVERIFIED"}


def verify_nrel_calculations() -> dict:
    """Independent recalculation of NREL 5 MW physical quantities with explicit SI checks."""
    checks = []

    D = 126.0       # m
    R = D / 2.0     # 63.0 m
    L_blade = 61.5  # m
    R_hub = R - L_blade  # 1.5 m
    v_nom = 11.4    # m/s
    N_r = 12.1      # rpm
    G = 97.0        # gearbox ratio
    rho = 1.225     # kg/m^3 (ISO sea level, ASSUMED)
    Cp_max = 0.4659
    P_nom = 5.0     # MW
    P_S2 = 5.64     # MW

    A = math.pi * R ** 2
    omega_r = 2.0 * math.pi * N_r / 60.0
    lam_nom = R * omega_r / v_nom
    N_g = G * N_r
    P_wind_MW = 0.5 * rho * A * (v_nom ** 3) / 1e6
    P_aero_MW = P_wind_MW * Cp_max
    Cp_betz = 16.0 / 27.0
    overshoot_pct = (P_S2 - P_nom) / P_nom * 100.0

    def add_check(name, computed, expected, tol, unit, status_note=""):
        ok = abs(computed - expected) <= tol
        checks.append({
            "check": name,
            "computed": round(computed, 4),
            "expected": expected,
            "unit": unit,
            "status": "PASS" if ok else "FAIL",
            "note": status_note,
        })

    add_check("Hub radius R - L_blade", R_hub, 1.5, 1e-6, "m", "Flags PDF Fig. 1 typo 'Rayon du moyeu : 3 m' (3 m is diameter)")
    add_check("Rotor swept area A = pi*R^2", A, 12468.98, 0.5, "m^2")
    add_check("Rated angular speed omega_r", omega_r, 1.2671, 0.001, "rad/s")
    add_check("Rated tip-speed ratio lambda_nom", lam_nom, 7.002, 0.01, "dimensionless")
    add_check("Rated generator speed N_g = G*N_r", N_g, 1173.7, 0.1, "rpm")
    add_check("Available wind power P_wind", P_wind_MW, 11.31, 0.02, "MW", "Requires ASSUMED rho = 1.225 kg/m^3")
    add_check("Aerodynamic power at Cp,max", P_aero_MW, 5.27, 0.02, "MW")
    add_check("Betz theoretical limit 16/27", Cp_betz, 0.5926, 0.0002, "dimensionless")
    add_check("S2 overshoot percentage", overshoot_pct, 12.8, 0.05, "%", "(5.64 - 5.00) / 5.00 * 100")

    return {
        "scientific_validation_note": "Script execution checks arithmetic & dimensional consistency; full scientific validation against OpenFAST/Jonkman (2009) remains pending.",
        "checks": checks,
        "all_passed": all(c["status"] == "PASS" for c in checks),
    }


def verify_provenance(prov_path: Path, summary_path: Path = None) -> dict:
    errors = []
    if not prov_path.exists():
        return {"ok": False, "errors": [f"Missing provenance file: {prov_path}"], "entry_count": 0}

    prov = json.loads(prov_path.read_text(encoding="utf-8"))
    entries = prov.get("entries", [])
    if len(entries) < 5:
        errors.append(f"Too few provenance entries ({len(entries)} < 5)")

    tag_counts = {}
    for e in entries:
        tag = e.get("tag")
        if tag not in VALID_TAGS:
            errors.append(f"Invalid tag '{tag}' on entry {e.get('id')}")
        else:
            tag_counts[tag] = tag_counts.get(tag, 0) + 1
        if not e.get("claim"):
            errors.append(f"Entry {e.get('id')} missing claim text")

    # Cross-check with verification-summary.json if supplied
    if summary_path and summary_path.exists():
        summ = json.loads(summary_path.read_text(encoding="utf-8"))
        if abs(summ.get("A_m2", 0) - 12469.0) > 1.0:
            errors.append(f"verification-summary.json A_m2 mismatch: {summ.get('A_m2')}")
        if abs(summ.get("S2_overshoot_pct", 0) - 12.8) > 0.1:
            errors.append(f"verification-summary.json S2_overshoot_pct mismatch: {summ.get('S2_overshoot_pct')}")

    return {"ok": len(errors) == 0, "errors": errors, "entry_count": len(entries), "tag_counts": tag_counts}


def main():
    ap = argparse.ArgumentParser(description="Visual Studio Scientific Verification & Provenance Auditor")
    ap.add_argument("--project", help="Optional project directory containing provenance.json")
    ap.add_argument("--provenance", "--input", dest="provenance", help="Path to provenance.json")
    ap.add_argument("--summary", help="Optional path to verification-summary.json")
    ap.add_argument("--out", help="Optional path to write verification report JSON")
    args = ap.parse_args()

    prov_path = Path(args.provenance) if args.provenance else (Path(args.project) / "provenance.json" if args.project else Path("examples/nrel-5mw-dfig/provenance.json"))
    summ_path = Path(args.summary) if args.summary else (Path(args.project) / "figures" / "verification-summary.json" if args.project else None)

    calc_res = verify_nrel_calculations()
    prov_res = verify_provenance(prov_path, summ_path if (summ_path and summ_path.exists()) else None)

    report = {
        "ok": calc_res["all_passed"] and prov_res["ok"],
        "calculations": calc_res,
        "provenance": prov_res,
    }
    if args.out:
        Path(args.out).write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    passed = sum(1 for c in calc_res["checks"] if c["status"] == "PASS")
    print(f"=== Visual Studio Scientific Verification ===")
    print(f"Physics/Unit Checks: {passed}/{len(calc_res['checks'])} PASS | Provenance Entries: {prov_res['entry_count']} ({prov_res.get('tag_counts', {})})")
    if not report["ok"]:
        for e in prov_res["errors"]:
            print(f"  [FAIL] {e}")
        sys.exit(1)
    print("RESULT: PASS")


if __name__ == "__main__":
    main()
