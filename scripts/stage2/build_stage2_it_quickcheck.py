# -*- coding: utf-8 -*-
"""Stage-2 source checks: regional CSV ZIPs vs national table, late reporting counts, ND shares."""
import os, io, re, json, zipfile, csv, collections, datetime, hashlib
import pymupdf

BASE = os.path.dirname(os.path.abspath(__file__))
ZIPS = os.path.join(BASE, "_cache_zip")
S1 = os.path.abspath(os.path.join(BASE, "..", "stage1", "_cache"))
OUT = os.path.abspath(os.path.join(BASE, "..", "..", "..", "阶段2-B-意大利INAIL月度申报测量审计"))
os.makedirs(OUT, exist_ok=True)

checks = []
def ck(name, cond, detail=""):
    checks.append({"id": name, "pass": bool(cond), "detail": str(detail)[:300]})
    if not cond:
        print("FAIL", name, detail)

def dparse(s):
    return datetime.datetime.strptime(s, "%d/%m/%Y").date()

def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()

files = sorted(f for f in os.listdir(ZIPS) if f.endswith(".zip") and "Altro" not in f)
ck("zips_nonempty_20", len(files) == 20, len(files))

rows_by_rilev_year = {"2025": 0, "2026": 0}
by_month = {"2025": collections.Counter(), "2026": collections.Counter()}
late_by_month = {"2025": collections.Counter(), "2026": collections.Counter()}
deaths_by_month = {"2025": collections.Counter(), "2026": collections.Counter()}
nd = {"2025": collections.Counter(), "2026": collections.Counter()}
sex = {"2025": collections.Counter(), "2026": collections.Counter()}
mode = {"2025": collections.Counter(), "2026": collections.Counter()}
age_blank = {"2025": 0, "2026": 0}
proto_after_rilev = 0
lag_days_all = {"2025": [], "2026": []}
oct_backfill = {"2025": 0, "2026": 0}
inmonth = {"2025": collections.Counter(), "2026": collections.Counter()}

for fn in files:
    z = zipfile.ZipFile(os.path.join(ZIPS, fn))
    csvn = [n for n in z.namelist() if n.lower().endswith(".csv")][0]
    txt = z.read(csvn).decode("utf-8", "ignore")
    rdr = csv.DictReader(io.StringIO(txt), delimiter=";")
    for r in rdr:
        ri = r["DataRilevazione"]
        yr = "2025" if ri.endswith("2025") else "2026"
        acc = dparse(r["DataAccadimento"]); pro = dparse(r["DataProtocollo"])
        am = f"{acc.month:02d}/{acc.year}"
        pm = f"{pro.month:02d}/{pro.year}"
        by_month[yr][am] += 1
        rows_by_rilev_year[yr] += 1
        if (pro.year, pro.month) > (acc.year, acc.month):
            late_by_month[yr][am] += 1
        if (pro.year, pro.month) == (acc.year, acc.month):
            inmonth[yr][am] += 1
        if acc.year == int(yr) and acc.month <= 9 and pro.year == int(yr) and pro.month == 10:
            oct_backfill[yr] += 1
        if r.get("DataMorte"):
            deaths_by_month[yr][am] += 1
        for k in ["SettoreAttivitaEconomica", "GestioneTariffaria", "GrandeGruppoTariffario"]:
            if r.get(k) == "ND":
                nd[yr][k] += 1
        sex[yr][r.get("Genere", "")] += 1
        mode[yr][r.get("ModalitaAccadimento", "")] += 1
        if not (r.get("Eta") or "").strip():
            age_blank[yr] += 1
        if pro > dparse("31/10/2026" if yr == "2026" else "31/10/2025"):
            proto_after_rilev += 1
        lag_days_all[yr].append((pro - acc).days)

print("rows year", rows_by_rilev_year)
ck("rows_2026_518886", rows_by_rilev_year["2026"] == 518886, rows_by_rilev_year["2026"])
ck("rows_2025_497341", rows_by_rilev_year["2025"] == 497341, rows_by_rilev_year["2025"])
print("2026 month totals", dict(sorted(by_month["2026"].items())))
print("2025 month totals", dict(sorted(by_month["2025"].items())))
print("2026 late by month", dict(sorted(late_by_month["2026"].items())))
print("2025 late by month", dict(sorted(late_by_month["2025"].items())))

late_jan_sep_2026 = sum(v for k, v in late_by_month["2026"].items() if k.endswith("2026") and int(k[:2]) <= 9)
late_jan_sep_2025 = sum(v for k, v in late_by_month["2025"].items() if k.endswith("2025") and int(k[:2]) <= 9)
print("oct backfill (acc Jan-Sep, protocol in Oct)", oct_backfill)
print("in-month protocol counts 2026", dict(sorted(inmonth["2026"].items())))
print("in-month protocol counts 2025", dict(sorted(inmonth["2025"].items())))
ck("oct_backfill_2026_ge_snapshot_diff", oct_backfill["2026"] >= 5877, oct_backfill["2026"])
ck("oct_backfill_2025_ge_snapshot_diff", oct_backfill["2025"] >= 5297, oct_backfill["2025"])
ck("late_oct26_zero", late_by_month["2026"].get("10/2026", 0) == 0, late_by_month["2026"].get("10/2026"))
ck("late_oct25_zero", late_by_month["2025"].get("10/2025", 0) == 0, late_by_month["2025"].get("10/2025"))
ck("proto_after_rilev_zero", proto_after_rilev == 0, proto_after_rilev)
ck("deaths_2026_951", sum(deaths_by_month["2026"].values()) == 951, sum(deaths_by_month["2026"].values()))
ck("deaths_2025_896", sum(deaths_by_month["2025"].values()) == 896, sum(deaths_by_month["2025"].values()))
ck("sex_2026_match", sex["2026"].get("F") == 187981 and sex["2026"].get("M") == 330905, dict(sex["2026"]))
ck("mode_2026_match", mode["2026"].get("N") == 430447 and mode["2026"].get("S") == 88439, dict(mode["2026"]))

print("deaths 2026 by month", dict(sorted(deaths_by_month["2026"].items())), "sum", sum(deaths_by_month["2026"].values()))
print("deaths 2025 by month", dict(sorted(deaths_by_month["2025"].items())), "sum", sum(deaths_by_month["2025"].values()))
print("2026 ND", {k: (v, round(v / rows_by_rilev_year["2026"] * 100, 2)) for k, v in nd["2026"].items()})
print("2025 ND", {k: (v, round(v / rows_by_rilev_year["2025"] * 100, 2)) for k, v in nd["2025"].items()})
print("sex 2026", dict(sex["2026"]), "mode 2026", dict(mode["2026"]))
print("age_blank", age_blank)
for yr in ["2025", "2026"]:
    l = sorted(lag_days_all[yr])
    print(yr, "lag median", l[len(l)//2], "p90", l[int(len(l)*0.9)], "max", max(l), "min", min(l), "neg", sum(1 for x in l if x < 0))

res = {
    "checks": checks, "all_pass": all(c["pass"] for c in checks),
    "rows": rows_by_rilev_year,
    "by_month_2026": dict(sorted(by_month["2026"].items())),
    "by_month_2025": dict(sorted(by_month["2025"].items())),
    "late_2026": dict(sorted(late_by_month["2026"].items())),
    "late_2025": dict(sorted(late_by_month["2025"].items())),
    "late_jan_sep_2026": late_jan_sep_2026, "late_jan_sep_2025": late_jan_sep_2025,
    "oct_backfill": oct_backfill,
    "snapshot_diff_jan_sep": {"2026": 5877, "2025": 5297},
    "oct_backfill_minus_snapshot_diff": {"2026": oct_backfill["2026"] - 5877, "2025": oct_backfill["2025"] - 5297},
    "inmonth_2026": dict(sorted(inmonth["2026"].items())),
    "inmonth_2025": dict(sorted(inmonth["2025"].items())),
    "deaths_2026": dict(sorted(deaths_by_month["2026"].items())),
    "deaths_2025": dict(sorted(deaths_by_month["2025"].items())),
    "deaths_sum_2026": sum(deaths_by_month["2026"].values()),
    "deaths_sum_2025": sum(deaths_by_month["2025"].values()),
    "nd_2026": dict(nd["2026"]), "nd_2025": dict(nd["2025"]),
    "sex_2026": dict(sex["2026"]), "mode_2026": dict(mode["2026"]),
    "sex_2025": dict(sex["2025"]), "mode_2025": dict(mode["2025"]),
}
json.dump(res, open(os.path.join(BASE, "stage2_it_zip_quickcheck.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
# copy into stage2 folder
json.dump(res, open(os.path.join(OUT, "stage2_it_zip_checks.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("checks", len(checks), "all_pass", res["all_pass"])
