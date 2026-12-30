# -*- coding: utf-8 -*-
"""Number reconciliation for the Italy INAIL stage-2 documents.

Checks internal arithmetic identities across stage2_it_results.json, the 7 CSV
panels, stage2_it_check.json and stage2_it_verify.json, and checks that the
headline numbers appear in 结果.md and 稳健性与外部对照.md. Writes
stage2_it_numbers_reconciliation.json. ASCII source.
"""
import os, csv, json, datetime

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(BASE, "..", "..", "..", "阶段2-B-意大利INAIL月度申报测量审计"))

res = json.load(open(os.path.join(OUT, "stage2_it_results.json"), encoding="utf-8"))
chk = json.load(open(os.path.join(OUT, "stage2_it_check.json"), encoding="utf-8"))
ver = json.load(open(os.path.join(OUT, "stage2_it_verify.json"), encoding="utf-8"))
docs = {
    "结果": open(os.path.join(OUT, "结果.md"), encoding="utf-8").read(),
    "稳健性与外部对照": open(os.path.join(OUT, "稳健性与外部对照.md"), encoding="utf-8").read(),
}
alltext = "\n".join(docs.values())

checks = []


def ck(cid, cond, detail=""):
    checks.append({"id": cid, "pass": bool(cond), "detail": str(detail)[:300]})


def eq(cid, a, b):
    ok = abs(float(a) - float(b)) <= 0.011
    ck(cid, ok, "%r vs %r" % (a, b))


M = res["national_monthly_oct_2026"]
S = res["snapshot_revision"]
SE = res["semestral"]
ND = res["nd"]["national"]
E = res["esaw"]

# national table identities
for i, y in enumerate(["2025", "2026"]):
    idx = 2 + i
    g = M["B11_gestion_totals"]
    ck("REC_B11_sum_" + y, sum(v[idx] for v in g.values()) == M["B1_total"][idx], (g, M["B1_total"][idx]))
    tt = M["B111_tariff_totals"]
    ck("REC_B111_sum_" + y, sum(v[idx] for v in tt.values()) == g["Industria e Servizi"][idx],
       (tt, g["Industria e Servizi"][idx]))
    ck("REC_B14_sum_" + y, M["B14_sex"]["F"][idx] + M["B14_sex"]["M"][idx] == M["B1_total"][idx])
    ck("REC_B1_mode_" + y, M["B1_occ"][idx] + M["B1_itinere"][idx] == M["B1_total"][idx])
ck("REC_B2_occ_iti_2026", 679 + 272 == 951)
ck("REC_B2_occ_iti_2025", 657 + 239 == 896)
ck("REC_oct_change", round((55130 - 56161) / 56161 * 100, 2) == -1.84)
ck("REC_ytd_change", round((518886 - 497341) / 497341 * 100, 2) == 4.33)
ck("REC_fatal_change", round((951 - 896) / 896 * 100, 2) == 6.14)

# snapshot identities
for y in ["2025", "2026"]:
    s = S[y]
    ck("REC_snap_increment_" + y, s["ytd_increment"] == s["oct_snapshot_ytd"] - s["sep_snapshot_ytd"])
    ck("REC_snap_backfill_" + y, s["backfill_to_prior_months"] == s["ytd_increment"] - s["oct_single_month"])
    ck("REC_snap_zip_diff_" + y, s["zip_minus_snapshot"] == s["zip_backfill_jan_sep_protocol_oct"] - s["backfill_to_prior_months"])
    ck("REC_snap_split_" + y, s["zip_minus_snapshot"] == s["sep_diff"] + s["jan_aug_diff"])
    ck("REC_snap_sep_" + y, s["sep_diff"] == s["sep_single_snapshot"] - s["sep_single_zip_inmonth"])
    ck("REC_snap_jan_aug_" + y, s["jan_aug_diff"] == s["jan_aug_zip_backfill"] - s["jan_aug_snapshot_increment"])
ck("REC_snap_2026_values", S["2026"]["ytd_increment"] == 61007 and S["2026"]["backfill_to_prior_months"] == 5877
   and S["2026"]["zip_minus_snapshot"] == 187 and S["2026"]["sep_diff"] == 97 and S["2026"]["jan_aug_diff"] == 90)
ck("REC_snap_2025_values", S["2025"]["ytd_increment"] == 61458 and S["2025"]["backfill_to_prior_months"] == 5297
   and S["2025"]["zip_minus_snapshot"] == 167 and S["2025"]["sep_diff"] == 91 and S["2025"]["jan_aug_diff"] == 76)
ck("REC_backfill_month_sum_2026", sum(S["2026"]["zip_backfill_by_accident_month"].values()) == 6064,
   sum(S["2026"]["zip_backfill_by_accident_month"].values()))
ck("REC_backfill_month_sum_2025", sum(S["2025"]["zip_backfill_by_accident_month"].values()) == 5464,
   sum(S["2025"]["zip_backfill_by_accident_month"].values()))
ck("REC_backfill_jan_aug_2026", sum(v for k, v in S["2026"]["zip_backfill_by_accident_month"].items() if k != "09") == 292)
ck("REC_backfill_jan_aug_2025", sum(v for k, v in S["2025"]["zip_backfill_by_accident_month"].items() if k != "09") == 244)

# monthly panel totals and lag
pan1 = list(csv.DictReader(open(os.path.join(OUT, "it_monthly_panel_2025_2026.csv"), encoding="utf-8")))
for y, total in (("2025", 497341), ("2026", 518886)):
    ck("REC_panel_monthly_" + y, sum(int(r["accident_month_cases"]) for r in pan1 if r["year"] == y) == total)
    ck("REC_panel_deaths_" + y, sum(int(r["deaths"]) for r in pan1 if r["year"] == y) == (896 if y == "2025" else 951))
ck("REC_panel_oct_2026", int([r for r in pan1 if r["year"] == "2026" and r["month"] == "10"][0]["accident_month_cases"]) == 55130)

# ND identities
for y in ["2025", "2026"]:
    d = ND[y]
    gest = res["nd"]["gestione"][y]
    sa = gest["S"]["n"] + gest["A"]["n"]
    ck("REC_nd_tariff_" + y, d["tariff_nd"] == d["tariff_nd_I"] + sa, (d["tariff_nd"], d["tariff_nd_I"], sa))
    ck("REC_nd_sector_" + y, d["sector_nd"] == d["sector_nd_I"] + sa)
    ck("REC_nd_group_" + y, d["group_nd"] == d["group_nd_I"] + sa)
    ck("REC_nd_table_eq_I_" + y, d["tariff_nd_I"] == d["table_ND_tariff"] and d["tariff_nd_I_pct"] == d["table_ND_share_pct"])
    ck("REC_nd_I_rows_" + y, d["rows_gestione_I"] == gest["I"]["n"] and d["rows_gestione_I"] + sa == d["rows"])
    ck("REC_nd_SA_all100_" + y, gest["S"]["nd_tariff"] == gest["S"]["n"] and gest["A"]["nd_tariff"] == gest["A"]["n"]
       and gest["S"]["nd_sector"] == gest["S"]["n"] and gest["A"]["nd_sector"] == gest["A"]["n"])

# semestral identities
b3 = SE["B3_2025"]
b4 = SE["B4_2025"]
b5 = SE["B5_2025"]
b7 = SE["B7_2025"]
ck("REC_B3_sum", sum(b3[k] for k in ["comunicazione_e_franchigia", "positivo", "negativo", "in_istruttoria"]) == b3["totale"] == 600840)
ck("REC_B4_sum", sum(b4[k] for k in ["positivo", "negativo", "in_istruttoria"]) == b4["totale"] == 1226)
ck("REC_B5_sum", b5[0] + b5[7] + b5[8] == b5[9] == 396329 and sum(b5[1:7]) == b5[7] == 68743)
ck("REC_B7_sum", sum(b7[:4]) == b7[4] == 316786)
ck("REC_B7_share", round(316786 / 600840 * 100, 2) == 52.72)
ck("REC_B711_total", SE["B711_2025"][-1] == 35.17)
ck("REC_gap_total", 600840 - 497341 == 103499 and round(103499 / 600840 * 100, 2) == 17.23)
ck("REC_gap_fatal", 1226 - 896 == 330 and round(330 / 1226 * 100, 2) == 26.92)
ck("REC_B6_change", round((623 - 842) / 842 * 100, 2) == -26.01)
ck("REC_B3_shares", round(396329 / 600840 * 100, 2) == 65.96 and round(101915 / 600840 * 100, 2) == 16.96)

# ESAW identities
ck("REC_esaw_ratio_nf", round(600840 / 262818, 2) == 2.29)
ck("REC_esaw_ratio_f", round(1226 / 482, 2) == 2.54)
ck("REC_esaw_nf_change", round((262818 - 503431) / 503431 * 100, 2) == -47.79)
ck("REC_esaw_f_change", round((482 - 780) / 780 * 100, 2) == -38.21)
ck("REC_esaw_sex_2024", 190048 + 72770 == 262818 and round(72770 / 262818 * 100, 2) == 27.69)
ck("REC_esaw_sex_2008", round(113484 / 503431 * 100, 2) == 22.54)
ck("REC_esaw_dge4_change", round((217466 - 399689) / 399689 * 100, 2) == -45.59)

# check + verify files
ck("REC_check_json", chk["total"] == 841 and chk["passed"] == 841 and chk["failed"] == 0, chk.get("total"))
ck("REC_verify_json", ver["total_checks"] == 60 and ver["passed"] == 60 and ver["failed"] == 0 and ver["cells_compared"] == 1934,
   (ver.get("total_checks"), ver.get("passed"), ver.get("failed"), ver.get("cells_compared")))

# headline tokens in docs
tokens = [
    "518,886", "497,341", "55,130", "56,161", "951", "896", "4.33%", "1.84%", "6.14%",
    "61,007", "5,877", "5,297", "6,064", "5,464", "187", "167", "97", "90", "91", "76",
    "1,016,227", "10,663", "6,534", "1,862", "4,251", "4,223", "10,982", "10982", "10663",
    "79,519", "87,465", "20.27%", "21.34%", "184,460", "196,328", "184,465", "196,414",
    "205,480", "219,278", "37.09%", "37.84%", "37.85%", "41.32%", "42.26%",
    "48,874", "48,777", "47,332", "47,241", "409,207", "409,005", "292", "202", "244", "168",
    "33,008", "33,522", "6.64%", "6.46%", "45,675", "48,486", "9.18%", "9.34%",
    "1,389", "364", "293", "296", "25.34%", "48.25%", "31.70%", "49.37%", "38.12%", "38.51%",
    "600,840", "1,226", "396,329", "65.96%", "101,915", "16.96%", "85,904", "14.30%", "16,692", "2.78%",
    "623", "580", "23", "50.82%", "47.31%", "316,786", "52.72%", "285,179", "25,099", "6,021", "487",
    "35.17", "326,963", "68,743", "37,624", "103,499", "17.23%", "330", "26.92%",
    "503,431", "262,818", "780", "482", "47.79%", "38.21%", "399,689", "217,466", "45.59%",
    "2.29", "2.54", "27.69%", "22.54%", "42.05%",
]
missing = [t for t in tokens if t not in alltext]
ck("REC_doc_tokens_all_present", not missing, missing[:30])
bad = ["17 至 17", "-25.99", "总阳性平均 98.78"]
ck("REC_doc_no_stale_errors", all(b not in alltext for b in bad), [b for b in bad if b in alltext])

out = {
    "generated_at": datetime.datetime.now().isoformat(timespec="seconds"),
    "total": len(checks),
    "passed": sum(1 for c in checks if c["pass"]),
    "failed": sum(1 for c in checks if not c["pass"]),
    "checks": checks,
}
with open(os.path.join(OUT, "stage2_it_numbers_reconciliation.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("RECON total", out["total"], "passed", out["passed"], "failed", out["failed"])
for c in checks:
    if not c["pass"]:
        print("FAIL", c["id"], c["detail"])
