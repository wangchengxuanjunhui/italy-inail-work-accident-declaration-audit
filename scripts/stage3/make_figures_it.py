# -*- coding: utf-8 -*-
"""Generate the two 600-dpi manuscript figures for the round-029 Italy
INAIL work accident reporting measurement audit.

Inputs are the frozen Stage 2 panels and results JSON in
阶段2-B-意大利INAIL月度申报测量审计. Outputs go to
阶段3-B-意大利INAIL月度申报测量审计/figures/.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[2]
S2 = BASE / "阶段2-B-意大利INAIL月度申报测量审计"
S3 = BASE / "阶段3-B-意大利INAIL月度申报测量审计"
FIG = S3 / "figures"
FIG.mkdir(parents=True, exist_ok=True)

DPI = 600
W = 6.5  # inches -> 3900 px at 600 dpi

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 8.0,
        "axes.titlesize": 8.6,
        "axes.labelsize": 7.8,
        "xtick.labelsize": 6.8,
        "ytick.labelsize": 6.8,
        "legend.fontsize": 6.3,
        "axes.linewidth": 0.8,
        "savefig.dpi": DPI,
        "figure.dpi": DPI,
    }
)

C_2025 = "#5B9BD5"
C_2026 = "#1F4E79"
C_OCT = "#1F4E79"
C_BASE = "#9DC3E6"
C_BF = "#D55E00"
C_ZIP = "#009E73"
C_FATAL = "#8C3B3B"
C_POS = "#009E73"
C_NOTIF = "#9DC3E6"
C_NEG = "#C0392B"
C_PEND = "#E69F00"
C_TEMP = "#1F4E79"
C_LUMP = "#5B9BD5"
C_ANN = "#E69F00"
C_SURV = "#7B5EA7"
C_ESAW = "#1F4E79"
C_ESAW4 = "#3F8F6B"
C_DGE4 = "#D55E00"


def read_csv(name: str) -> list[dict[str, str]]:
    with open(S2 / name, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def save(fig: plt.Figure, stem: str) -> tuple[Path, Path]:
    png = FIG / f"{stem}.png"
    tif = FIG / f"{stem}.tif"
    tmp = FIG / f"_tmp_{stem}.png"
    fig.savefig(tmp, dpi=DPI, facecolor="white")
    im = Image.open(tmp).convert("RGB")
    im.save(png, dpi=(DPI, DPI))
    im.save(tif, compression="tiff_lzw", dpi=(DPI, DPI))
    tmp.unlink()
    return png, tif


def panel_label(ax: plt.Axes, letter: str, title: str) -> None:
    ax.set_title(f"{letter}  {title}", loc="left", fontweight="bold", pad=5)


def rot_x(ax: plt.Axes) -> None:
    ax.tick_params(axis="x", labelrotation=45)
    for lbl in ax.get_xticklabels():
        lbl.set_ha("right")
        lbl.set_rotation_mode("anchor")


monthly = read_csv("it_monthly_panel_2025_2026.csv")
nd_rows = read_csv("it_nd_structure_panel.csv")
sem_rows = read_csv("it_semestral_funnel_panel.csv")
esaw_rows = read_csv("it_esaw_panel_2008_2024.csv")
res = json.loads((S2 / "stage2_it_results.json").read_text(encoding="utf-8"))

M: dict[str, dict[str, dict[str, str]]] = {"2025": {}, "2026": {}}
for r in monthly:
    M[r["year"]][r["month"]] = r
MONTHS = [f"{m:02d}" for m in range(1, 11)]
MLAB = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct"]

ND = {(r["stratum_type"], r["stratum"], r["year"]): r for r in nd_rows}
REG26 = [r for r in nd_rows if r["stratum_type"] == "region" and r["year"] == "2026"]
E = {int(r["year"]): r for r in esaw_rows}
YEARS_E = list(range(2008, 2025))
assert len(monthly) == 20 and len(REG26) == 20 and sorted(E) == YEARS_E

# frozen-value assertions (defensive double check of the Stage 2 panels)
for y in ("2025", "2026"):
    assert sum(int(M[y][m]["accident_month_cases"]) for m in MONTHS) == (
        497341 if y == "2025" else 518886
    )
    assert sum(int(M[y][m]["late_cases"]) for m in MONTHS) == (45675 if y == "2025" else 48486)
    assert sum(int(M[y][m]["deaths"]) for m in MONTHS) == (896 if y == "2025" else 951)
assert int(M["2026"]["10"]["accident_month_cases"]) == 55130 and int(M["2025"]["10"]["accident_month_cases"]) == 56161
assert int(M["2026"]["01"]["lag_max"]) == 296 and int(M["2026"]["10"]["lag_max"]) == 28
assert int(M["2025"]["01"]["lag_max"]) == 293 and int(M["2025"]["10"]["lag_max"]) == 30
assert all(int(M["2026"][m]["lag_median"]) == 2 for m in MONTHS)
assert int(M["2026"]["10"]["late_cases"]) == 0 and int(M["2025"]["10"]["late_cases"]) == 0
for k, exp in [("2025", (435883, 56161, 5297, 497341, 5464, 167, 91, 76)),
               ("2026", (457879, 55130, 5877, 518886, 6064, 187, 97, 90))]:
    sr = res["snapshot_revision"][k]
    got = (sr["sep_snapshot_ytd"], sr["oct_single_month"], sr["backfill_to_prior_months"],
           sr["oct_snapshot_ytd"], sr["zip_backfill_jan_sep_protocol_oct"],
           sr["zip_minus_snapshot"], sr["sep_diff"], sr["jan_aug_diff"])
    assert got == exp, (k, got)
    assert sr["sep_snapshot_ytd"] + sr["oct_single_month"] + sr["backfill_to_prior_months"] == sr["oct_snapshot_ytd"]
    assert sr["sep_diff"] + sr["jan_aug_diff"] == sr["zip_minus_snapshot"]
la = res["lags"]["overall"]["2026"]
lb = res["lags"]["overall"]["2025"]
assert (la["median"], la["p90"], la["p99"], la["max"], la["neg"], la["same_day_share_pct"],
        la["inmonth_share_pct"], la["late_share_pct"]) == (2, 6, 22, 296, 7, 6.46, 90.66, 9.34)
assert (lb["median"], lb["p90"], lb["p99"], lb["max"], lb["neg"], lb["same_day_share_pct"],
        lb["inmonth_share_pct"], lb["late_share_pct"]) == (2, 6, 22, 293, 6,6.64, 90.82, 9.18)
n26 = res["nd"]["national"]["2026"]
n25 = res["nd"]["national"]["2025"]
assert (n26["rows"], n26["sector_nd"], n26["tariff_nd"], n26["group_nd"], n26["tariff_nd_I"],
        n26["sector_nd_I"], n26["group_nd_I"], n26["table_ND_tariff"], n26["table_ND_share_pct"]) == (
    518886, 196328, 196414, 219278, 87465, 87379, 110329, 87465, 21.34)
assert (n25["rows"], n25["sector_nd"], n25["tariff_nd"], n25["group_nd"], n25["tariff_nd_I"],
        n25["sector_nd_I"], n25["group_nd_I"], n25["table_ND_tariff"], n25["table_ND_share_pct"]) == (
    497341, 184460, 184465, 205480, 79519, 79514, 100534, 79519, 20.27)
assert n26["tariff_nd"] == n26["tariff_nd_I"] + 87569 + 21380
assert n25["tariff_nd"] == n25["tariff_nd_I"] + 83310 + 21636
assert (int(ND[("gestione", "S", "2026")]["n_rows"]), int(ND[("gestione", "A", "2026")]["n_rows"])) == (87569, 21380)
assert float(ND[("gestione", "S", "2026")]["nd_tariff_pct"]) == 100.0
assert float(ND[("gestione", "A", "2026")]["nd_tariff_pct"]) == 100.0
reg_sorted = sorted(REG26, key=lambda r: -float(r["nd_sector_pct"]))
assert reg_sorted[0]["stratum"] == "Basilicata" and float(reg_sorted[0]["nd_sector_pct"]) == 48.25
assert reg_sorted[-1]["stratum"] == "Valle D'Aosta" and float(reg_sorted[-1]["nd_sector_pct"]) == 25.34
g_vals = [(float(r["gestione_I_nd_sector_pct"]), r["stratum"]) for r in REG26]
assert min(g_vals)[0] == 11.12 and max(g_vals)[0] == 35.87
se = res["semestral"]
assert se["B1_tot"] == [564341, 703386, 590342, 593652, 600840]
assert se["B2_tot"] == [1477, 1308, 1220, 1249, 1226]
b3 = se["B3_2025"]
assert (b3["comunicazione_e_franchigia"], b3["positivo"], b3["negativo"], b3["in_istruttoria"], b3["totale"]) == (
    101915, 396329, 85904, 16692, 600840)
b4 = se["B4_2025"]
assert (b4["positivo"], b4["negativo"], b4["in_istruttoria"], b4["totale"]) == (623, 580, 23, 1226)
assert se["B7_2025"] == [285179, 25099, 6021, 487, 316786]
assert se["B711_2025"][0] == 19.81 and se["B711_2025"][7] == 98.78 and se["B711_2025"][9] == 35.17
mv = se["monthly_vs_semestral"]
assert (mv["monthly_jan_oct_2025"], mv["semestral_year_2025"], mv["total_gap"], mv["total_gap_pct_of_year"],
        mv["monthly_fatal_jan_oct_2025"], mv["semestral_fatal_2025"], mv["fatal_gap"],
        mv["fatal_gap_pct_of_year"], mv["monthly_2025_share_of_year_pct"],
        mv["fatal_monthly_share_of_year_pct"]) == (497341, 600840, 103499, 17.23, 896, 1226, 330,
                                                   26.92, 82.77, 73.08)
assert se["positive_fatal_change_2021_2025_pct"] == -26.01
assert (int(E[2008]["non_fatal_total"]), int(E[2024]["non_fatal_total"])) == (503431, 262818)
assert (int(E[2008]["fatal_total"]), int(E[2024]["fatal_total"])) == (780, 482)
assert (int(E[2008]["serious_dge4_total"]), int(E[2024]["serious_dge4_total"])) == (399689, 217466)
assert res["esaw"]["ratio_nonfatal_ina2025_over_esaw2024"] == 2.29
assert res["esaw"]["ratio_fatal_ina2025_over_esaw2024"] == 2.54
assert res["esaw"]["nonfatal_change_2008_2024_pct"] == -47.79
assert res["esaw"]["fatal_change_2008_2024_pct"] == -38.21
assert res["esaw"]["dge4_change_2008_2024_pct"] == -45.59

# ================================================================== Figure 1
fig, axes = plt.subplots(5, 1, figsize=(W, 14.2))
fig.subplots_adjust(left=0.115, right=0.885, top=0.972, bottom=0.040, hspace=0.95)
MX = list(range(1, 11))

# ---------------- Panel A: monthly declarations and deaths, 2025 vs 2026
ax = axes[0]
c25 = [int(M["2025"][m]["accident_month_cases"]) for m in MONTHS]
c26 = [int(M["2026"][m]["accident_month_cases"]) for m in MONTHS]
d25 = [int(M["2025"][m]["deaths"]) for m in MONTHS]
d26 = [int(M["2026"][m]["deaths"]) for m in MONTHS]
ax2 = ax.twinx()
ax.plot(MX, c25, color=C_2025, lw=1.25, marker="o", ms=2.2, mfc="white", mew=0.6, zorder=4,
        label="Declarations 2025")
ax.plot(MX, c26, color=C_2026, lw=1.35, marker="s", ms=2.2, mfc="white", mew=0.6, zorder=4,
        label="Declarations 2026")
ax2.plot(MX, d25, color=C_FATAL, lw=0.95, ls=(0, (3, 1.5)), marker="^", ms=1.9, mfc="white", mew=0.5,
         zorder=3, label="Fatal 2025 (right)")
ax2.plot(MX, d26, color="#C0392B", lw=0.95, ls=(0, (3, 1.5)), marker="D", ms=1.8, mfc="white", mew=0.5,
         zorder=3, label="Fatal 2026 (right)")
ax.text(0.55, 66500, "Jan-Oct: 497,341 (2025) vs 518,886 (2026), +4.33%; fatal 896 vs 951 (+6.14%)",
        fontsize=6.1, ha="left", va="top", color="#222222")
ax.text(0.55, 62800, "October: 56,161 vs 55,130 (-1.84%); October fatal 70 vs 82",
        fontsize=6.1, ha="left", va="top", color="#222222")
ax.set_xlim(0.5, 10.5)
ax.set_ylim(25000, 72000)
ax2.set_ylim(55, 135)
ax.set_ylabel("Declarations in month")
ax2.set_ylabel("Fatal declarations", color=C_FATAL)
ax2.tick_params(axis="y", colors=C_FATAL)
ax.set_xticks(MX)
ax.set_xticklabels(MLAB)
ax.set_xticks(MX)
ax.set_xticklabels(MLAB)
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, p: f"{v / 1000:,.0f}"))
ax.set_ylabel("Declarations in month (thousands)")
ax.grid(axis="y", color="#DDDDDD", lw=0.5, zorder=0)
ax.spines[["top"]].set_visible(False)
ax2.spines[["top"]].set_visible(False)
panel_label(ax, "A", "Monthly declarations by accident month, January-October 2025 and 2026")
h1, l1 = ax.get_legend_handles_labels()
h2, l2 = ax2.get_legend_handles_labels()
ax.legend(h1 + h2, l1 + l2, loc="upper center", ncol=4, frameon=False, handlelength=1.5, columnspacing=1.0,
          bbox_to_anchor=(0.5, -0.19))

# ---------------- Panel B: two-snapshot revision identity
ax = axes[1]
sr25 = res["snapshot_revision"]["2025"]
sr26 = res["snapshot_revision"]["2026"]
xs = [0, 1]
base = [sr25["sep_snapshot_ytd"], sr26["sep_snapshot_ytd"]]
octm = [sr25["oct_single_month"], sr26["oct_single_month"]]
bf = [sr25["backfill_to_prior_months"], sr26["backfill_to_prior_months"]]
tot = [sr25["oct_snapshot_ytd"], sr26["oct_snapshot_ytd"]]
ax.bar(xs, base, width=0.52, color=C_BASE, edgecolor="white", zorder=3, label="September snapshot, Jan-Sep cumulative")
ax.bar(xs, octm, width=0.52, bottom=base, color=C_OCT, edgecolor="white", zorder=3, label="October single month")
ax.bar(xs, bf, width=0.52, bottom=[a + b for a, b in zip(base, octm)], color=C_BF, edgecolor="white", zorder=3,
       label="Backfill to January-September")
for x, b, o, f, t in zip(xs, base, octm, bf, tot):
    ax.text(x, b / 2, f"{b:,}", ha="center", va="center", fontsize=6.1, color="#1A3550")
    ax.text(x, b + o / 2, f"{o:,}", ha="center", va="center", fontsize=6.1, color="white")
ax.text(-0.42, 660000, "2026: 457,879 + 55,130 + 5,877 = 518,886 (backfill 9.63% of increment)",
        fontsize=6.0, ha="left", va="top", color="#222222")
ax.text(-0.42, 618000, "2025: 435,883 + 56,161 + 5,297 = 497,341 (backfill 8.62% of increment)",
        fontsize=6.0, ha="left", va="top", color="#222222")
ax.text(-0.42, 576000, "Increment over the September snapshot: 61,007 (2026) and 61,458 (2025)",
        fontsize=6.0, ha="left", va="top", color="#222222")
ax.set_xlim(-0.5, 2.05)
ax.set_ylim(0, 665000)
ax.set_xticks(xs)
ax.set_xticklabels(["2025", "2026"])
ax.set_ylabel("Declarations (thousands)")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, p: f"{v / 1000:,.0f}"))
ax.grid(axis="y", color="#DDDDDD", lw=0.5, zorder=0)
ax.spines[["top", "right"]].set_visible(False)
panel_label(ax, "B", "Decomposition of the revision between the September and October snapshots")
ax.legend(loc="upper center", ncol=1, frameon=False, handlelength=1.5, columnspacing=1.2,
          bbox_to_anchor=(0.5, -0.19))

# ---------------- Panel C: two-path backfill estimates and residual layers
ax = axes[2]
snap_bf = [sr25["backfill_to_prior_months"], sr26["backfill_to_prior_months"]]
zip_bf = [sr25["zip_backfill_jan_sep_protocol_oct"], sr26["zip_backfill_jan_sep_protocol_oct"]]
w = 0.34
ax.bar([0 - w / 2, 1 - w / 2], snap_bf, width=w, color=C_OCT, edgecolor="white", zorder=3,
       label="Snapshot difference")
ax.bar([0 + w / 2, 1 + w / 2], zip_bf, width=w, color=C_ZIP, edgecolor="white", zorder=3,
       label="Archive records (accident Jan-Sep, protocol Oct)")
for x, s, z in zip([0, 1], snap_bf, zip_bf):
    ax.text(x - w / 2, s + 110, f"{s:,}", ha="center", va="bottom", fontsize=6.0, color=C_OCT)
    ax.text(x + w / 2, z + 110, f"{z:,}", ha="center", va="bottom", fontsize=6.0, color=C_ZIP)
    ax.text(x, max(s, z) + 780, f"difference {z - s}", ha="center", va="bottom", fontsize=6.0, color="#222222")
ax.text(-0.42, 9850, "2026 residual 187 = September layer 97 + January-August layer 90",
        fontsize=6.0, ha="left", va="top", color="#222222")
ax.text(-0.42, 9050, "2025 residual 167 = September layer 91 + January-August layer 76",
        fontsize=6.0, ha="left", va="top", color="#222222")
ax.text(-0.42, 8250, "September layer = September single-month snapshot minus archive same-month records",
        fontsize=6.0, ha="left", va="top", color="#222222")
ax.set_xlim(-0.5, 1.7)
ax.set_ylim(0, 10050)
ax.set_xticks([0, 1])
ax.set_xticklabels(["2025", "2026"])
ax.set_ylabel("Backfilled declarations")
ax.grid(axis="y", color="#DDDDDD", lw=0.5, zorder=0)
ax.spines[["top", "right"]].set_visible(False)
panel_label(ax, "C", "Two-path backfill to January-September and the residual decomposition")
ax.legend(loc="upper center", ncol=2, frameon=False, handlelength=1.5, columnspacing=1.2,
          bbox_to_anchor=(0.5, -0.19))

# ---------------- Panel D: maximum and 99th-percentile lag by accident month
ax = axes[3]
max25 = [int(M["2025"][m]["lag_max"]) for m in MONTHS]
max26 = [int(M["2026"][m]["lag_max"]) for m in MONTHS]
p99_25 = [int(M["2025"][m]["lag_max"]) for m in MONTHS]
p99_26 = [int(M["2026"][m]["lag_max"]) for m in MONTHS]
# use the monthly lag table from results for p99
p99_25 = [res["lags"]["monthly"]["2025"][m]["p99"] for m in MONTHS]
p99_26 = [res["lags"]["monthly"]["2026"][m]["p99"] for m in MONTHS]
ax.plot(MX, max25, color=C_2025, lw=1.25, marker="o", ms=2.2, mfc="white", mew=0.6, zorder=4,
        label="Maximum lag 2025")
ax.plot(MX, max26, color=C_2026, lw=1.35, marker="s", ms=2.2, mfc="white", mew=0.6, zorder=4,
        label="Maximum lag 2026")
ax.plot(MX, p99_25, color=C_2025, lw=0.9, ls=(0, (3, 1.5)), marker="o", ms=1.7, mfc="white", mew=0.5,
        zorder=3, label="99th percentile 2025")
ax.plot(MX, p99_26, color=C_2026, lw=0.9, ls=(0, (3, 1.5)), marker="s", ms=1.7, mfc="white", mew=0.5,
        zorder=3, label="99th percentile 2026")
ax.text(0.55, 388, "Maximum lag falls toward the extract date: 296 to 28 days (2026) and 293 to 30 days (2025)",
        fontsize=6.0, ha="left", va="top", color="#222222")
ax.text(0.55, 353, "Overall: median 2 d, P90 6 d, P99 22 d; negative lags 7 (2026), 6 (2025); none > 365 d",
        fontsize=6.0, ha="left", va="top", color="#222222")
ax.text(0.55, 318, "P99 line near-flat 13-30 days; the maximum shrinks because recent records are truncated",
        fontsize=6.0, ha="left", va="top", color="#222222")
ax.set_xlim(0.5, 10.5)
ax.set_ylim(0, 400)
ax.set_xticks(MX)
ax.set_xticklabels(MLAB)
ax.set_ylabel("Reporting lag (days)")
ax.grid(axis="y", color="#DDDDDD", lw=0.5, zorder=0)
ax.spines[["top", "right"]].set_visible(False)
panel_label(ax, "D", "Reporting lag by accident month: right truncation in recent months")
ax.legend(loc="upper center", ncol=4, frameon=False, handlelength=1.5, columnspacing=0.9,
          bbox_to_anchor=(0.5, -0.19))

# ---------------- Panel E: late declaration share by month
ax = axes[4]
l25 = [float(M["2025"][m]["late_share_pct"]) for m in MONTHS]
l26 = [float(M["2026"][m]["late_share_pct"]) for m in MONTHS]
ax.plot(MX, l25, color=C_2025, lw=1.25, marker="o", ms=2.2, mfc="white", mew=0.6, zorder=4,
        label="Late share 2025")
ax.plot(MX, l26, color=C_2026, lw=1.35, marker="s", ms=2.2, mfc="white", mew=0.6, zorder=4,
        label="Late share 2026")
ax.text(0.55, 16.0, "Overall late declarations: 45,675 (9.18%) in 2025 and 48,486 (9.34%) in 2026",
        fontsize=6.0, ha="left", va="top", color="#222222")
ax.text(0.55, 14.7, "Same-month 90.82% vs 90.66%; same-day 6.64% vs 6.46%",
        fontsize=6.0, ha="left", va="top", color="#222222")
ax.annotate("October 0.00% by definition\n(protocol month = accident month)", xy=(10, 0.15), xytext=(7.15, 2.2),
            fontsize=5.8, ha="left", va="bottom", color="#8A3D00",
            arrowprops=dict(arrowstyle="-", lw=0.5, color="#8A3D00"))
ax.set_xlim(0.5, 10.5)
ax.set_ylim(0, 16.7)
ax.set_xticks(MX)
ax.set_xticklabels(MLAB)
ax.set_ylabel("Late declarations (%)")
ax.grid(axis="y", color="#DDDDDD", lw=0.5, zorder=0)
ax.spines[["top", "right"]].set_visible(False)
panel_label(ax, "E", "Late declarations by accident month, January-October 2025 and 2026")
ax.legend(loc="upper center", ncol=2, frameon=False, handlelength=1.5, columnspacing=1.2,
          bbox_to_anchor=(0.5, -0.19))

f1_stem = "Figure1_Italy_revisions_lags_truncation"
save(fig, f1_stem)
plt.close(fig)

src1 = FIG / "Figure1_source.csv"
with open(src1, "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["panel", "year_or_period", "series", "value", "unit", "flag"])
    for y in ("2025", "2026"):
        for i, m in enumerate(MONTHS):
            w.writerow(["A", f"{y}-{m}", "declarations_in_month", int(M[y][m]["accident_month_cases"]), "count", ""])
            w.writerow(["A", f"{y}-{m}", "fatal_declarations", int(M[y][m]["deaths"]), "count", ""])
    for y in ("2025", "2026"):
        sr = res["snapshot_revision"][y]
        w.writerow(["B", y, "september_snapshot_ytd", sr["sep_snapshot_ytd"], "count", ""])
        w.writerow(["B", y, "october_single_month", sr["oct_single_month"], "count", ""])
        w.writerow(["B", y, "backfill_to_prior_months", sr["backfill_to_prior_months"], "count", ""])
        w.writerow(["B", y, "october_snapshot_ytd", sr["oct_snapshot_ytd"], "count", ""])
        w.writerow(["B", y, "backfill_share_of_increment_pct", f'{sr["backfill_share_of_increment_pct"]:.2f}', "percent", ""])
        w.writerow(["C", y, "snapshot_backfill", sr["backfill_to_prior_months"], "count", ""])
        w.writerow(["C", y, "archive_backfill_jan_sep_protocol_oct", sr["zip_backfill_jan_sep_protocol_oct"], "count", ""])
        w.writerow(["C", y, "residual_diff", sr["zip_minus_snapshot"], "count", ""])
        w.writerow(["C", y, "september_layer", sr["sep_diff"], "count", ""])
        w.writerow(["C", y, "january_august_layer", sr["jan_aug_diff"], "count", ""])
        w.writerow(["C", y, "september_single_snapshot", sr["sep_single_snapshot"], "count", ""])
        w.writerow(["C", y, "september_single_archive", sr["sep_single_zip_inmonth"], "count", ""])
    for y in ("2025", "2026"):
        for m in MONTHS:
            mm = res["lags"]["monthly"][y][m]
            w.writerow(["D", f"{y}-{m}", "lag_max_days", mm["max"], "days", ""])
            w.writerow(["D", f"{y}-{m}", "lag_p99_days", mm["p99"], "days", ""])
            w.writerow(["D", f"{y}-{m}", "lag_p90_days", mm["p90"], "days", ""])
            w.writerow(["D", f"{y}-{m}", "lag_median_days", mm["median"], "days", ""])
            w.writerow(["E", f"{y}-{m}", "late_share_pct", f'{float(M[y][m]["late_share_pct"]):.2f}', "percent", ""])
            w.writerow(["E", f"{y}-{m}", "late_cases", int(M[y][m]["late_cases"]), "count", ""])
    for y in ("2025", "2026"):
        o = res["lags"]["overall"][y]
        w.writerow(["E", y, "late_cases_overall", o["late"], "count", ""])
        w.writerow(["E", y, "late_share_overall_pct", f'{o["late_share_pct"]:.2f}', "percent", ""])
        w.writerow(["E", y, "same_month_share_pct", f'{o["inmonth_share_pct"]:.2f}', "percent", ""])
        w.writerow(["E", y, "same_day_share_pct", f'{o["same_day_share_pct"]:.2f}', "percent", ""])
        w.writerow(["E", y, "median_lag_days", o["median"], "days", ""])
        w.writerow(["E", y, "p90_lag_days", o["p90"], "days", ""])
        w.writerow(["E", y, "p99_lag_days", o["p99"], "days", ""])

# ================================================================== Figure 2
fig, axes = plt.subplots(5, 1, figsize=(W, 14.2))
fig.subplots_adjust(left=0.155, right=0.885, top=0.972, bottom=0.040, hspace=0.95)

# ---------------- Panel A: ND shares by denominator and composition
ax = axes[0]
cats = ["All: tariff ND", "All: sector ND", "Gestione I: tariff ND", "Table B1.1.1: ND"]
v25 = [n25["tariff_nd_pct"], n25["sector_nd_pct"], n25["tariff_nd_I_pct"], n25["table_ND_share_pct"]]
v26 = [n26["tariff_nd_pct"], n26["sector_nd_pct"], n26["tariff_nd_I_pct"], n26["table_ND_share_pct"]]
ys = list(range(len(cats)))[::-1]
h = 0.34
ax.barh([y + h / 2 for y in ys], v25, height=h, color=C_2025, edgecolor="white", zorder=3, label="2025")
ax.barh([y - h / 2 for y in ys], v26, height=h, color=C_2026, edgecolor="white", zorder=3, label="2026")
for y, a, b in zip(ys, v25, v26):
    ax.text(a + 0.9, y + h / 2, f"{a:.2f}%", va="center", ha="left", fontsize=5.9, color="#2E75B6")
    ax.text(b + 0.9, y - h / 2, f"{b:.2f}%", va="center", ha="left", fontsize=5.9, color=C_2026)
ax.axvline(100, color="#888888", lw=0.6, ls=(0, (3, 2)), zorder=1)
ax.text(0.5, 4.55, "2026 national tariff ND 196,414 = 87,465 (Gestione I) + 87,569 (Gestione S) + 21,380 (Gestione A)",
        fontsize=6.0, ha="left", va="top", color="#222222")
ax.text(0.5, 4.20, "Gestione S and Gestione A: 100% ND in sector, tariff management and tariff group (2026 and 2025)",
        fontsize=6.0, ha="left", va="top", color="#222222")
ax.text(0.5, 3.85, "Table-level share equals Gestione I: 21.34% (87,465 of 409,937) in 2026 and 20.27% (79,519 of 392,395) in 2025",
        fontsize=6.0, ha="left", va="top", color="#222222")
ax.set_xlim(0, 112)
ax.set_ylim(-0.75, 4.75)
ax.set_yticks(ys)
ax.set_yticklabels(cats, fontsize=6.4)
ax.set_xlabel("Non-determinate share (%)")
ax.grid(axis="x", color="#DDDDDD", lw=0.5, zorder=0)
ax.spines[["top", "right"]].set_visible(False)
panel_label(ax, "A", "Non-determinate shares by denominator, 2025 and 2026")
ax.legend(loc="lower right", ncol=2, frameon=False, handlelength=1.5, columnspacing=1.2)

# ---------------- Panel B: regional sector ND shares, 2026
ax = axes[1]
names = [r["stratum"] for r in reg_sorted]
allp = [float(r["nd_sector_pct"]) for r in reg_sorted]
gip = [float(r["gestione_I_nd_sector_pct"]) for r in reg_sorted]
x = list(range(len(names)))
w = 0.40
ax.bar([i - w / 2 for i in x], allp, width=w, color=C_NEG, edgecolor="white", zorder=3, label="All records, sector ND")
ax.bar([i + w / 2 for i in x], gip, width=w, color=C_NOTIF, edgecolor="white", zorder=3,
       label="Gestione I, sector ND")
ax.axhline(37.84, color="#222222", lw=0.75, ls=(0, (3, 2)), zorder=4)
ax.text(19.35, 38.6, "national 37.84%", fontsize=5.8, ha="right", va="bottom", color="#222222")
ax.text(-0.45, 69.0, "All records: 25.34% (Valle D'Aosta) to 48.25% (Basilicata); Gestione I: 11.12% to 35.87%",
        fontsize=6.0, ha="left", va="top", color="#222222")
ax.text(-0.45, 65.0, "Excluding Lombardy 38.12%; excluding three largest regions 38.51% (national 37.84%)",
        fontsize=6.0, ha="left", va="top", color="#222222")
for i, (a, b) in enumerate(zip(allp, gip)):
    ax.text(i - w / 2, a + 0.8, f"{a:.1f}", ha="center", va="bottom", fontsize=4.6, color="#7B2D26", rotation=90)
    ax.text(i + w / 2, b + 0.8, f"{b:.1f}", ha="center", va="bottom", fontsize=4.6, color="#1F4E79", rotation=90)
ax.set_xlim(-0.7, 19.7)
ax.set_ylim(0, 72)
ax.set_xticks(x)
ax.set_xticklabels(names, rotation=45, ha="right", fontsize=5.9)
ax.set_ylabel("Sector ND share (%)")
ax.grid(axis="y", color="#DDDDDD", lw=0.5, zorder=0)
ax.spines[["top", "right"]].set_visible(False)
panel_label(ax, "B", "Regional sector non-determinate shares ranked, 2026")
ax.legend(loc="upper right", ncol=2, frameon=False, handlelength=1.5, columnspacing=1.0,
          bbox_to_anchor=(1.0, 0.79))

# ---------------- Panel C: 2025 semestral approval funnel
ax = axes[2]
decl = [b3["positivo"], b3["comunicazione_e_franchigia"], b3["negativo"], b3["in_istruttoria"]]
decl_cols = [C_POS, C_NOTIF, C_NEG, C_PEND]
decl_lbl = ["Positive", "Notification only", "Negative", "Pending"]
comp = [285179, 25099, 6021, 487]
comp_cols = [C_TEMP, C_LUMP, C_ANN, C_SURV]
comp_lbl = ["Temporary disability", "Lump sum", "Direct annuities", "Survivors' annuities"]
y_decl, y_comp = 1.55, 0.55
left = 0
for v, c, lb in zip(decl, decl_cols, decl_lbl):
    ax.barh(y_decl, v / 1000, left=left / 1000, height=0.50, color=c, edgecolor="white", zorder=3)
    if v > 30000:
        ax.text((left + v / 2) / 1000, y_decl, f"{v:,}\n({v / 600840 * 100:.2f}%)", ha="center", va="center",
                fontsize=5.8, color="white" if c in (C_POS, C_NEG) else "#1A3550")
    left += v
left = 0
for v, c, lb in zip(comp, comp_cols, comp_lbl):
    ax.barh(y_comp, v / 1000, left=left / 1000, height=0.50, color=c, edgecolor="white", zorder=3)
    if v > 100000:
        ax.text((left + v / 2) / 1000, y_comp, f"{v:,}\n({v / 316786 * 100:.2f}%)", ha="center", va="center",
                fontsize=5.8, color="white")
    left += v
ax.annotate("pending 16,692 (2.78%)", xy=(592, y_decl + 0.26), xytext=(455, y_decl + 0.42),
            fontsize=5.6, ha="left", va="bottom", color="#8A5A00",
            arrowprops=dict(arrowstyle="-", lw=0.5, color="#8A5A00"))
ax.text(0, 4.20, "All declarations 600,840: positive 396,329 (65.96%), notification only 101,915 (16.96%)",
        fontsize=5.9, ha="left", va="top", color="#222222")
ax.text(0, 3.86, "Negative 85,904 (14.30%); pending 16,692 (2.78%); compensated 316,786 (52.72%)",
        fontsize=5.9, ha="left", va="top", color="#222222")
ax.text(0, 3.52, "Of compensated: temporary 285,179 (90.02%), lump sum 25,099 (7.92%), annuities 6,021 (1.90%)",
        fontsize=5.9, ha="left", va="top", color="#222222")
ax.text(0, 3.18, "Survivors 487 (0.15%); fatal 1,226: positive 623, negative 580, pending 23",
        fontsize=5.9, ha="left", va="top", color="#222222")
ax.text(0, 2.84, "Mean temporary disability 35.17 days overall, 19.81 without impairment, 98.78 with impairment",
        fontsize=5.9, ha="left", va="top", color="#222222")
ax.set_yticks([y_decl, y_comp])
ax.set_yticklabels(["Declarations\n600,840", "Compensated\n316,786"], fontsize=6.1)
ax.set_xlim(0, 610)
ax.set_ylim(-0.35, 4.32)
ax.set_xlabel("Cases (thousands)")
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda v, p: f"{v:,.0f}"))
ax.grid(axis="x", color="#DDDDDD", lw=0.5, zorder=0)
ax.spines[["top", "right"]].set_visible(False)
panel_label(ax, "C", "Approval funnel of the 2025 semestral tables")

# ---------------- Panel D: ESAW Italy series 2008-2024
ax = axes[3]
nf = [int(E[y]["non_fatal_total"]) for y in YEARS_E]
dg = [int(E[y]["serious_dge4_total"]) for y in YEARS_E]
ft = [int(E[y]["fatal_total"]) for y in YEARS_E]
ax2 = ax.twinx()
ax.plot(YEARS_E, nf, color=C_ESAW, lw=1.3, marker="o", ms=2.1, mfc="white", mew=0.6, zorder=4,
        label="Non-fatal accidents (left)")
ax.plot(YEARS_E, dg, color=C_DGE4, lw=1.1, ls=(0, (3, 1.5)), marker="s", ms=2.0, mfc="white", mew=0.5,
        zorder=3, label="Four days or more (left)")
ax2.plot(YEARS_E, ft, color=C_FATAL, lw=1.1, marker="^", ms=2.0, mfc="white", mew=0.6, zorder=3,
         label="Fatal (right)")
ax.text(2007.55, 710000, "2008-2024: non-fatal -47.79% (503,431 to 262,818); fatal -38.21% (780 to 482)",
        fontsize=6.0, ha="left", va="top", color="#222222")
ax.text(2007.55, 668000, "Four days or more -45.59% (399,689 to 217,466); female share 22.54% (2008) to 27.69% (2024)",
        fontsize=6.0, ha="left", va="top", color="#222222")
ax.text(2007.55, 626000, "2020: non-fatal 323,683 and female share 42.05%",
        fontsize=6.0, ha="left", va="top", color="#222222")
ax.text(2007.55, 584000, "INAIL 2025 declarations / ESAW 2024: 2.29 non-fatal, 2.54 fatal (different definitions and years)",
        fontsize=6.0, ha="left", va="top", color="#222222")
ax.set_xlim(2007.5, 2024.65)
ax.set_ylim(0, 720000)
ax2.set_ylim(400, 1020)
ax.set_ylabel("Non-fatal accidents")
ax2.set_ylabel("Fatal accidents", color=C_FATAL)
ax2.tick_params(axis="y", colors=C_FATAL)
ax.set_xticks(YEARS_E[::1])
ax.set_xticklabels([str(y) for y in YEARS_E], rotation=45)
for lbl in ax.get_xticklabels():
    lbl.set_ha("right")
    lbl.set_rotation_mode("anchor")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, p: f"{v / 1000:,.0f}"))
ax.set_ylabel("Non-fatal accidents (thousands)")
ax.grid(axis="y", color="#DDDDDD", lw=0.5, zorder=0)
ax.spines[["top"]].set_visible(False)
ax2.spines[["top"]].set_visible(False)
panel_label(ax, "D", "Eurostat ESAW non-fatal and fatal accidents for Italy, 2008-2024")
h1, l1 = ax.get_legend_handles_labels()
h2, l2 = ax2.get_legend_handles_labels()
ax.legend(h1 + h2, l1 + l2, loc="upper center", ncol=3, frameon=False, handlelength=1.5, columnspacing=1.0,
          bbox_to_anchor=(0.5, -0.24))

# ---------------- Panel E: semestral yearly series 2021-2025
ax = axes[4]
ysem = [int(y) for y in se["years"]]
tot_s = se["B1_tot"]
fat_s = se["B2_tot"]
xs = list(range(len(ysem)))
ax2 = ax.twinx()
bars = ax.bar(xs, [v / 1000 for v in tot_s], width=0.55, color=C_BASE, edgecolor="white", zorder=3,
              label="Declarations by year of occurrence (left)")
for x, v in zip(xs, tot_s):
    ax.text(x, v / 1000 - 55, f"{v:,}", ha="center", va="center", fontsize=5.9, color="#1A3550")
ax2.plot(xs, fat_s, color=C_FATAL, lw=1.25, marker="o", ms=2.2, mfc="white", mew=0.6, zorder=4,
         label="Fatal declarations (right)")
for x, v in zip(xs, fat_s):
    ax2.text(x, v + 55, f"{v:,}", ha="center", va="bottom", fontsize=5.8, color=C_FATAL)
ax.text(-0.45, 1110, "2025: 600,840 declarations (+1.21% over 2024); fatal 1,226 (-1.84%)",
        fontsize=6.0, ha="left", va="top", color="#222222")
ax.text(-0.45, 1040, "Positive fatal: 842 (2021) to 623 (2025), -26.01%",
        fontsize=6.0, ha="left", va="top", color="#222222")
ax.text(-0.45, 970, "Monthly Jan-Oct 2025 497,341 = 82.77% of full-year 600,840 (gap 103,499, 17.23%)",
        fontsize=6.0, ha="left", va="top", color="#222222")
ax.text(-0.45, 900, "Monthly fatal Jan-Oct 2025 896 = 73.08% of 1,226 (gap 330, 26.92%)",
        fontsize=6.0, ha="left", va="top", color="#222222")
ax.set_xlim(-0.55, 4.55)
ax.set_ylim(0, 1180)
ax2.set_ylim(1000, 1900)
ax.set_xticks(xs)
ax.set_xticklabels([str(y) for y in ysem])
ax.set_ylabel("Declarations (thousands)")
ax2.set_ylabel("Fatal declarations", color=C_FATAL)
ax2.tick_params(axis="y", colors=C_FATAL)
ax.grid(axis="y", color="#DDDDDD", lw=0.5, zorder=0)
ax.spines[["top"]].set_visible(False)
ax2.spines[["top"]].set_visible(False)
panel_label(ax, "E", "Semestral declarations and fatal cases by year of occurrence, 2021-2025")
h1, l1 = ax.get_legend_handles_labels()
h2, l2 = ax2.get_legend_handles_labels()
ax.legend(h1 + h2, l1 + l2, loc="upper center", ncol=2, frameon=False, handlelength=1.5, columnspacing=1.0,
          bbox_to_anchor=(0.5, -0.20))

f2_stem = "Figure2_Italy_nd_funnel_esaw"
save(fig, f2_stem)
plt.close(fig)

src2 = FIG / "Figure2_source.csv"
with open(src2, "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["panel", "year_or_period", "series", "value", "unit", "flag"])
    for y in ("2025", "2026"):
        n = res["nd"]["national"][y]
        w.writerow(["A", y, "tariff_nd_pct", f'{n["tariff_nd_pct"]:.2f}', "percent", "all records"])
        w.writerow(["A", y, "sector_nd_pct", f'{n["sector_nd_pct"]:.2f}', "percent", "all records"])
        w.writerow(["A", y, "tariff_nd_gestione_I_pct", f'{n["tariff_nd_I_pct"]:.2f}', "percent", "Gestione I"])
        w.writerow(["A", y, "table_B111_non_determinata_pct", f'{n["table_ND_share_pct"]:.2f}', "percent", "Table B1.1.1"])
        w.writerow(["A", y, "tariff_nd_total", n["tariff_nd"], "count", "all records"])
        w.writerow(["A", y, "tariff_nd_gestione_I", n["tariff_nd_I"], "count", "Gestione I"])
    for y, s_val, a_val in (("2026", 87569, 21380), ("2025", 83310, 21636)):
        w.writerow(["A", y, "gestione_S_records", s_val, "count", "100% ND"])
        w.writerow(["A", y, "gestione_A_records", a_val, "count", "100% ND"])
    for r in reg_sorted:
        w.writerow(["B", f'2026-{r["stratum"]}', "sector_nd_pct_all", f'{float(r["nd_sector_pct"]):.2f}', "percent", ""])
        w.writerow(["B", f'2026-{r["stratum"]}', "sector_nd_pct_gestione_I", f'{float(r["gestione_I_nd_sector_pct"]):.2f}', "percent", ""])
    for k, v in [("comunicazione_e_franchigia", b3["comunicazione_e_franchigia"]), ("positivo", b3["positivo"]),
                 ("negativo", b3["negativo"]), ("in_istruttoria", b3["in_istruttoria"]), ("totale", b3["totale"])]:
        w.writerow(["C", "2025-declarations", k, v, "count", "Table B3"])
    for k, v in [("temporary_disability", comp[0]), ("lump_sum", comp[1]), ("direct_annuities", comp[2]),
                 ("survivors_annuities", comp[3]), ("compensated_total", se["B7_2025"][4])]:
        w.writerow(["C", "2025-compensated", k, v, "count", "Table B7"])
    for k, v in [("positivo", b4["positivo"]), ("negativo", b4["negativo"]), ("in_istruttoria", b4["in_istruttoria"]),
                 ("totale", b4["totale"])]:
        w.writerow(["C", "2025-fatal", k, v, "count", "Table B4"])
    for y in YEARS_E:
        w.writerow(["D", y, "non_fatal_total", int(E[y]["non_fatal_total"]), "count", ""])
        w.writerow(["D", y, "serious_dge4_total", int(E[y]["serious_dge4_total"]), "count", ""])
        w.writerow(["D", y, "fatal_total", int(E[y]["fatal_total"]), "count", ""])
        w.writerow(["D", y, "female_share_pct", f'{float(E[y]["female_share_pct"]):.2f}', "percent", ""])
    for y, t, ftv in zip(ysem, tot_s, fat_s):
        w.writerow(["E", y, "declarations_by_year_of_occurrence", t, "count", "Table B1"])
        w.writerow(["E", y, "fatal_by_year_of_occurrence", ftv, "count", "Table B2"])
    for k, v in [("positive_fatal_2021", 842), ("positive_fatal_2025", 623),
                 ("monthly_jan_oct_2025", 497341), ("semestral_year_2025", 600840),
                 ("monthly_semestral_gap", 103499), ("monthly_fatal_jan_oct_2025", 896),
                 ("semestral_fatal_2025", 1226), ("monthly_semestral_fatal_gap", 330)]:
        w.writerow(["E", "2021-2025", k, v, "count", "derived"])

print("wrote figures to", FIG)
for p in sorted(FIG.glob("Figure*")):
    print(p.name, p.stat().st_size)
