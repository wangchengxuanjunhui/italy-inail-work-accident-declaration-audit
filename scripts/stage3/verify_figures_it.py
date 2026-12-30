# -*- coding: utf-8 -*-
"""Independent verification of the round-029 Italy stage 3 figures.

Re-reads every Stage 2 panel with its own parsing logic, compares every
Figure1_source.csv / Figure2_source.csv value against it, and checks image
metadata, hashes and the manifest.
"""
from __future__ import annotations

import csv
import datetime
import hashlib
import json
import sys
from pathlib import Path

from PIL import Image, ImageChops

sys.stdout.reconfigure(encoding="utf-8")

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[2]
S2 = BASE / "阶段2-B-意大利INAIL月度申报测量审计"
S3 = BASE / "阶段3-B-意大利INAIL月度申报测量审计"
FIG = S3 / "figures"

checks: list[dict] = []


def chk(cid: str, desc: str, ok: bool, detail: object = "") -> None:
    checks.append({"id": cid, "desc": desc, "ok": bool(ok), "detail": str(detail)})


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def read_rows(p: Path) -> list[dict[str, str]]:
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


manifest = json.loads((FIG / "figure_sources.json").read_text(encoding="utf-8"))
res = json.loads((S2 / "stage2_it_results.json").read_text(encoding="utf-8"))
monthly = read_rows(S2 / "it_monthly_panel_2025_2026.csv")
nd = read_rows(S2 / "it_nd_structure_panel.csv")
sem = read_rows(S2 / "it_semestral_funnel_panel.csv")
esaw = read_rows(S2 / "it_esaw_panel_2008_2024.csv")
snap_panel = read_rows(S2 / "it_snapshot_revision_panel.csv")
region = read_rows(S2 / "it_region_panel_2025_2026.csv")

M = {(r["year"], r["month"]): r for r in monthly}
ND = {(r["stratum_type"], r["stratum"], r["year"]): r for r in nd}
E = {int(r["year"]): r for r in esaw}
SEM = {(r["section"], r["metric"], r["year"]): r for r in sem}
SNAP = {(r["year"], r["metric"]): r for r in snap_panel}

expected = {
    "Figure1": ("Figure1_Italy_revisions_lags_truncation", 3900, 8520, "Figure1_source.csv", 198),
    "Figure2": ("Figure2_Italy_nd_funnel_esaw", 3900, 8520, "Figure2_source.csv", 156),
}

for label, (stem, width, height, src_name, nrows) in expected.items():
    entry = manifest["figures"][label]
    png = FIG / f"{stem}.png"
    tif = FIG / f"{stem}.tif"
    chk(f"{label}_exists", f"{label} PNG and TIFF exist", png.exists() and tif.exists())
    chk(f"{label}_manifest_png", f"{label} manifest PNG hash and bytes",
        entry["png"]["sha256"] == sha(png) and entry["png"]["bytes"] == png.stat().st_size)
    chk(f"{label}_manifest_tif", f"{label} manifest TIFF hash and bytes",
        entry["tif"]["sha256"] == sha(tif) and entry["tif"]["bytes"] == tif.stat().st_size)
    im_png = Image.open(png)
    im_tif = Image.open(tif)
    chk(f"{label}_dims", f"{label} dimensions {width}x{height}",
        im_png.size == (width, height) and im_tif.size == (width, height), (im_png.size, im_tif.size))
    chk(f"{label}_mode", f"{label} mode RGB", im_png.mode == "RGB" and im_tif.mode == "RGB",
        (im_png.mode, im_tif.mode))
    dpi_png = tuple(round(float(x), 3) for x in im_png.info.get("dpi", (0, 0)))
    dpi_tif = tuple(round(float(x), 3) for x in im_tif.info.get("dpi", (0, 0)))
    chk(f"{label}_dpi", f"{label} 600 dpi", all(abs(x - 600) < 0.01 for x in dpi_png + dpi_tif),
        (dpi_png, dpi_tif))
    comp = im_tif.tag_v2.get(259)
    chk(f"{label}_lzw", f"{label} TIFF LZW compression", comp == 5, comp)
    diff = ImageChops.difference(im_png.convert("RGB"), im_tif.convert("RGB"))
    chk(f"{label}_pixels_equal", f"{label} PNG and TIFF pixels identical", diff.getbbox() is None)
    small = im_png.convert("L").resize((390, 852))
    px = small.tobytes()
    nonwhite = sum(1 for v in px if v < 245) / len(px)
    chk(f"{label}_nonblank", f"{label} non-white pixel share reasonable", 0.02 < nonwhite < 0.60,
        round(nonwhite, 4))
    src = FIG / src_name
    data = read_rows(src)
    chk(f"{label}_source_exists", f"{label} source CSV exists", src.exists())
    chk(f"{label}_source_rows", f"{label} source CSV rows {nrows}", len(data) == nrows, len(data))
    chk(f"{label}_source_hash", f"{label} source CSV hash",
        entry["source_csv_sha256"] == sha(src) and entry["source_csv_bytes"] == src.stat().st_size)
    chk(f"{label}_source_panels", f"{label} source panel names recorded",
        len(entry["source_panels"]) >= 3, entry["source_panels"])
    chk(f"{label}_panels_text", f"{label} panel description present", len(entry["panels"]) > 100)

chk("manifest_dpi", "manifest dpi is 600", manifest["dpi"] == 600, manifest["dpi"])
chk("manifest_script", "manifest script path and sha match make_figures_it.py",
    manifest["script"].endswith("make_figures_it.py")
    and manifest["generated_script_sha256"] == sha(HERE / "make_figures_it.py"))
caps = FIG / "figure_captions.md"
cap_text = caps.read_text(encoding="utf-8")
chk("manifest_captions", "manifest captions hash and bytes",
    manifest["captions_sha256"] == sha(caps) and manifest["captions_bytes"] == caps.stat().st_size)
chk("captions_two", "captions contain Figure 1 and Figure 2 paragraphs",
    "**Figure 1.**" in cap_text and "**Figure 2.**" in cap_text)
chk("captions_sources", "captions reference both source files",
    "Figure1_source.csv" in cap_text and "Figure2_source.csv" in cap_text)
for name in manifest["source_panels"]:
    p = S2 / name
    sp = manifest["source_panels"][name]
    chk(f"panel_{name}", f"source panel {name} hash matches manifest",
        p.exists() and sp["sha256"] == sha(p) and sp["bytes"] == p.stat().st_size)

# ---------------- Figure 1 source CSV versus independent Stage 2 reads
d1 = read_rows(FIG / "Figure1_source.csv")
panel_counts: dict[str, int] = {}
for r in d1:
    panel_counts[r["panel"]] = panel_counts.get(r["panel"], 0) + 1
chk("f1_panel_counts", "Figure1 panel row counts A40 B10 C14 D80 E54",
    panel_counts == {"A": 40, "B": 10, "C": 14, "D": 80, "E": 54}, panel_counts)

f1_val_ok = 0
f1_val_bad: list[str] = []
for r in d1:
    p, yp, series, val = r["panel"], r["year_or_period"], r["series"], r["value"]
    exp = None
    if p == "A":
        y, m = yp.split("-")
        exp = int(M[(y, m)]["accident_month_cases"]) if series == "declarations_in_month" else int(M[(y, m)]["deaths"])
    elif p == "B":
        y = yp
        sr = res["snapshot_revision"][y]
        mp = {"september_snapshot_ytd": sr["sep_snapshot_ytd"], "october_single_month": sr["oct_single_month"],
              "backfill_to_prior_months": sr["backfill_to_prior_months"], "october_snapshot_ytd": sr["oct_snapshot_ytd"]}
        if series in mp:
            exp = mp[series]
        elif series == "backfill_share_of_increment_pct":
            exp = f'{sr["backfill_share_of_increment_pct"]:.2f}'
    elif p == "C":
        y = yp
        sr = res["snapshot_revision"][y]
        mp = {"snapshot_backfill": sr["backfill_to_prior_months"],
              "archive_backfill_jan_sep_protocol_oct": sr["zip_backfill_jan_sep_protocol_oct"],
              "residual_diff": sr["zip_minus_snapshot"], "september_layer": sr["sep_diff"],
              "january_august_layer": sr["jan_aug_diff"], "september_single_snapshot": sr["sep_single_snapshot"],
              "september_single_archive": sr["sep_single_zip_inmonth"]}
        exp = mp[series]
        # cross-check some values against the Stage 2 CSV panel as well
        if series == "archive_backfill_jan_sep_protocol_oct":
            sp = SNAP[(y, "backfill_to_prior_months")]
            if int(sp["zip_estimate"]) != exp:
                exp = None
    elif p == "D":
        y, m = yp.split("-")
        lm = res["lags"]["monthly"][y][m]
        mp = {"lag_max_days": lm["max"], "lag_p99_days": lm["p99"], "lag_p90_days": lm["p90"],
              "lag_median_days": lm["median"]}
        exp = mp[series]
        if series == "lag_max_days" and int(M[(y, m)]["lag_max"]) != exp:
            exp = None
        if series == "lag_p90_days" and int(M[(y, m)]["lag_p90"]) != exp:
            exp = None
        if series == "lag_median_days" and int(M[(y, m)]["lag_median"]) != exp:
            exp = None
    elif p == "E":
        if "-" in yp:
            y, m = yp.split("-")
            if series == "late_share_pct":
                exp = f'{float(M[(y, m)]["late_share_pct"]):.2f}'
            elif series == "late_cases":
                exp = int(M[(y, m)]["late_cases"])
        else:
            o = res["lags"]["overall"][yp]
            mp = {"late_cases_overall": o["late"], "late_share_overall_pct": f'{o["late_share_pct"]:.2f}',
                  "same_month_share_pct": f'{o["inmonth_share_pct"]:.2f}',
                  "same_day_share_pct": f'{o["same_day_share_pct"]:.2f}',
                  "median_lag_days": o["median"], "p90_lag_days": o["p90"], "p99_lag_days": o["p99"]}
            exp = mp[series]
    if exp is not None and str(exp) == str(val):
        f1_val_ok += 1
    else:
        f1_val_bad.append(f"{p}|{yp}|{series}|{val}|exp={exp}")
chk("f1_values", "Figure1 source CSV values match Stage 2 panels", not f1_val_bad,
    f"{f1_val_ok}/{len(d1)} ok; bad={f1_val_bad[:5]}")

# ---------------- Figure 2 source CSV versus independent Stage 2 reads
d2 = read_rows(FIG / "Figure2_source.csv")
panel_counts2: dict[str, int] = {}
for r in d2:
    panel_counts2[r["panel"]] = panel_counts2.get(r["panel"], 0) + 1
chk("f2_panel_counts", "Figure2 panel row counts A16 B40 C14 D68 E18",
    panel_counts2 == {"A": 16, "B": 40, "C": 14, "D": 68, "E": 18}, panel_counts2)

f2_val_ok = 0
f2_val_bad: list[str] = []
for r in d2:
    p, yp, series, val = r["panel"], r["year_or_period"], r["series"], r["value"]
    exp = None
    if p == "A":
        y = yp
        n = res["nd"]["national"][y]
        mp = {"tariff_nd_pct": f'{n["tariff_nd_pct"]:.2f}', "sector_nd_pct": f'{n["sector_nd_pct"]:.2f}',
              "tariff_nd_gestione_I_pct": f'{n["tariff_nd_I_pct"]:.2f}',
              "table_B111_non_determinata_pct": f'{n["table_ND_share_pct"]:.2f}',
              "tariff_nd_total": n["tariff_nd"], "tariff_nd_gestione_I": n["tariff_nd_I"]}
        if series in mp:
            exp = mp[series]
        else:
            st = "S" if "gestione_S" in series else "A"
            fld = "n_rows"
            exp = int(ND[("gestione", st, y)][fld])
    elif p == "B":
        reg = yp.split("-", 1)[1]
        row = ND[("region", reg, "2026")]
        exp = f'{float(row["nd_sector_pct"]):.2f}' if series == "sector_nd_pct_all" \
            else f'{float(row["gestione_I_nd_sector_pct"]):.2f}'
        # cross-check against the regional panel CSV
        rp = [x for x in region if x["region"] == reg and x["year"] == "2026"][0]
        if series == "sector_nd_pct_all" and f'{float(rp["sector_nd_pct"]):.2f}' != exp:
            exp = None
        if series == "sector_nd_pct_gestione_I" and f'{float(rp["gestione_I_sector_nd_pct"]):.2f}' != exp:
            exp = None
    elif p == "C":
        if yp == "2025-declarations":
            exp = int(SEM[("definition_2025", series, "2025")]["value"])
        elif yp == "2025-compensated":
            key = {"temporary_disability": "temporary", "lump_sum": "capital",
                   "direct_annuities": "direct_annuity", "survivors_annuities": "survivors_annuity",
                   "compensated_total": "total"}[series]
            exp = int(SEM[("compensated_2025", key, "2025")]["value"])
        elif yp == "2025-fatal":
            exp = int(SEM[("fatal_definition_2025", series, "2025")]["value"])
    elif p == "D":
        y = int(yp)
        mp = {"non_fatal_total": int(E[y]["non_fatal_total"]), "serious_dge4_total": int(E[y]["serious_dge4_total"]),
              "fatal_total": int(E[y]["fatal_total"]), "female_share_pct": f'{float(E[y]["female_share_pct"]):.2f}'}
        exp = mp[series]
    elif p == "E":
        if yp == "2021-2025":
            mv = res["semestral"]["monthly_vs_semestral"]
            mp = {"positive_fatal_2021": 842, "positive_fatal_2025": 623,
                  "monthly_jan_oct_2025": mv["monthly_jan_oct_2025"],
                  "semestral_year_2025": mv["semestral_year_2025"],
                  "monthly_semestral_gap": mv["total_gap"], "monthly_fatal_jan_oct_2025": mv["monthly_fatal_jan_oct_2025"],
                  "semestral_fatal_2025": mv["semestral_fatal_2025"], "monthly_semestral_fatal_gap": mv["fatal_gap"]}
            exp = mp[series]
            # cross-check derived counts against the semestral panel
            if series == "positive_fatal_2021" and int(SEM[("positive_fatal_series", "positive_fatal", "2021")]["value"]) != exp:
                exp = None
            if series == "positive_fatal_2025" and int(SEM[("positive_fatal_series", "positive_fatal", "2025")]["value"]) != exp:
                exp = None
        else:
            y = yp
            if series == "declarations_by_year_of_occurrence":
                exp = int(SEM[("yearly_series", "total", y)]["value"])
            else:
                exp = int(SEM[("yearly_series", "fatal", y)]["value"])
    if exp is not None and str(exp) == str(val):
        f2_val_ok += 1
    else:
        f2_val_bad.append(f"{p}|{yp}|{series}|{val}|exp={exp}")
chk("f2_values", "Figure2 source CSV values match Stage 2 panels", not f2_val_bad,
    f"{f2_val_ok}/{len(d2)} ok; bad={f2_val_bad[:5]}")

# ---------------- key identities repeated on the source CSV values
def getv(rows, panel, yp, series):
    for r in rows:
        if r["panel"] == panel and r["year_or_period"] == yp and r["series"] == series:
            return r["value"]
    raise KeyError((panel, yp, series))


chk("f1_identity_2026", "Figure1 source: 2026 snapshot identity",
    int(getv(d1, "B", "2026", "september_snapshot_ytd")) + int(getv(d1, "B", "2026", "october_single_month"))
    + int(getv(d1, "B", "2026", "backfill_to_prior_months")) == int(getv(d1, "B", "2026", "october_snapshot_ytd")))
chk("f1_identity_2025", "Figure1 source: 2025 snapshot identity",
    int(getv(d1, "B", "2025", "september_snapshot_ytd")) + int(getv(d1, "B", "2025", "october_single_month"))
    + int(getv(d1, "B", "2025", "backfill_to_prior_months")) == int(getv(d1, "B", "2025", "october_snapshot_ytd")))
chk("f1_residual_2026", "Figure1 source: 2026 residual = Sep + Jan-Aug layers",
    int(getv(d1, "C", "2026", "september_layer")) + int(getv(d1, "C", "2026", "january_august_layer"))
    == int(getv(d1, "C", "2026", "residual_diff")))
chk("f1_residual_2025", "Figure1 source: 2025 residual = Sep + Jan-Aug layers",
    int(getv(d1, "C", "2025", "september_layer")) + int(getv(d1, "C", "2025", "january_august_layer"))
    == int(getv(d1, "C", "2025", "residual_diff")))
chk("f1_monthly_sum", "Figure1 source: monthly deaths sum to 951/896 and cases to 518,886/497,341",
    sum(int(getv(d1, "A", f"2026-{m:02d}", "fatal_declarations")) for m in range(1, 11)) == 951
    and sum(int(getv(d1, "A", f"2025-{m:02d}", "fatal_declarations")) for m in range(1, 11)) == 896
    and sum(int(getv(d1, "A", f"2026-{m:02d}", "declarations_in_month")) for m in range(1, 11)) == 518886
    and sum(int(getv(d1, "A", f"2025-{m:02d}", "declarations_in_month")) for m in range(1, 11)) == 497341)
chk("f1_lag_endpoints", "Figure1 source: maximum lag falls from January to October (296 to 28 in 2026, 293 to 30 in 2025)",
    int(getv(d1, "D", "2026-01", "lag_max_days")) == 296 and int(getv(d1, "D", "2026-10", "lag_max_days")) == 28
    and int(getv(d1, "D", "2025-01", "lag_max_days")) == 293
    and int(getv(d1, "D", "2025-10", "lag_max_days")) == 30)
chk("f2_nd_composition", "Figure2 source: national tariff ND = I + S + A (2026)",
    int(getv(d2, "A", "2026", "tariff_nd_total")) == int(getv(d2, "A", "2026", "tariff_nd_gestione_I"))
    + int(getv(d2, "A", "2026", "gestione_S_records")) + int(getv(d2, "A", "2026", "gestione_A_records")))
chk("f2_funnel_sum", "Figure2 source: 2025 declaration components sum to 600,840",
    sum(int(getv(d2, "C", "2025-declarations", k)) for k in
        ("positivo", "comunicazione_e_franchigia", "negativo", "in_istruttoria")) == 600840)
chk("f2_comp_sum", "Figure2 source: compensation components sum to 316,786",
    sum(int(getv(d2, "C", "2025-compensated", k)) for k in
        ("temporary_disability", "lump_sum", "direct_annuities", "survivors_annuities")) == 316786)
chk("f2_esaw_endpoints", "Figure2 source: ESAW endpoints 503,431 to 262,818 and 780 to 482",
    int(getv(d2, "D", "2008", "non_fatal_total")) == 503431
    and int(getv(d2, "D", "2024", "non_fatal_total")) == 262818
    and int(getv(d2, "D", "2008", "fatal_total")) == 780
    and int(getv(d2, "D", "2024", "fatal_total")) == 482)

failed = [c for c in checks if not c["ok"]]
out = {
    "generated_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    "figure_script": "make_figures_it.py",
    "figure_script_sha256": sha(HERE / "make_figures_it.py"),
    "total": len(checks),
    "passed": len(checks) - len(failed),
    "failed": len(failed),
    "checks": checks,
}
(HERE / "verify_figures_it_result.json").write_text(
    json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
)
print("checks", len(checks), "passed", len(checks) - len(failed), "failed", len(failed))
for c in failed:
    print("FAIL", c)
