# -*- coding: utf-8 -*-
"""Compute Gestione I-restricted ND shares by accident month from the 20 frozen regional ZIP
archives (round-029 Italy, Gate B v1 DeepSeek P1-2 adjudication support).
Reads only the frozen archives; writes gestione_month_nd_it.json to stage 3 and stage3 src."""
import collections
import csv
import datetime
import hashlib
import io
import json
import os
import sys
import zipfile
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
BASE = HERE.parents[2]
S3 = BASE / "阶段3-B-意大利INAIL月度申报测量审计"
ZIPS = HERE.parent / "stage2" / "_cache_zip"

SLUG2REG = {
    "Abruzzo": "Abruzzo", "Basilicata": "Basilicata", "Calabria": "Calabria",
    "Campania": "Campania", "EmiliaRomagna": "Emilia Romagna",
    "FriuliVeneziaGiulia": "Friuli Venezia Giulia", "Lazio": "Lazio", "Liguria": "Liguria",
    "Lombardia": "Lombardia", "Marche": "Marche", "Molise": "Molise", "Piemonte": "Piemonte",
    "Puglia": "Puglia", "Sardegna": "Sardegna", "Sicilia": "Sicilia", "Toscana": "Toscana",
    "TrentinoAltoAdige": "Trentino Alto Adige", "Umbria": "Umbria",
    "ValledAosta": "Valle D'Aosta", "Veneto": "Veneto",
}

zip_files = sorted(f for f in os.listdir(ZIPS) if f.endswith(".zip") and "Altro" not in f)
assert len(zip_files) == 20, len(zip_files)
mon = {y: {m: collections.Counter() for m in range(1, 11)} for y in ("2025", "2026")}
reg_mon = collections.defaultdict(lambda: {y: {m: collections.Counter() for m in range(1, 11)} for y in ("2025", "2026")})
total_rows = 0
for fn in zip_files:
    slug = fn.replace("DatiConCadenzaMensileInfortuni", "").replace("_csv.zip", "")
    reg = SLUG2REG[slug]
    zf = zipfile.ZipFile(os.path.join(ZIPS, fn))
    csvn = [n for n in zf.namelist() if n.lower().endswith(".csv")][0]
    rdr = csv.DictReader(io.StringIO(zf.read(csvn).decode("utf-8", "ignore")), delimiter=";")
    for r in rdr:
        total_rows += 1
        yr = "2025" if r["DataRilevazione"] == "31/10/2025" else "2026"
        am = datetime.datetime.strptime(r["DataAccadimento"], "%d/%m/%Y").month
        g = r.get("Gestione", "")
        sec = r.get("SettoreAttivitaEconomica", "")
        tar = r.get("GestioneTariffaria", "")
        grp = r.get("GrandeGruppoTariffario", "")
        for c in (mon[yr][am], reg_mon[reg][yr][am]):
            c["n"] += 1
            c["g_" + g] += 1
            if g == "I":
                c["n_I"] += 1
                if sec == "ND":
                    c["nd_sec_I"] += 1
                if tar == "ND":
                    c["nd_tar_I"] += 1
                if grp == "ND":
                    c["nd_grp_I"] += 1
            else:
                if sec == "ND":
                    c["nd_sec_nonI"] += 1
assert total_rows == 1016227, total_rows

def pct(a, b):
    return round(a / b * 100.0, 2) if b else None

out = {"generated": datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S"), "total_rows": total_rows, "monthly": {}}
for y in ("2025", "2026"):
    out["monthly"][y] = []
    for m in range(1, 11):
        c = mon[y][m]
        out["monthly"][y].append({
            "month": m, "n": c["n"], "n_I": c["n_I"], "n_S": c["g_S"], "n_A": c["g_A"],
            "share_S_pct": pct(c["g_S"], c["n"]), "share_A_pct": pct(c["g_A"], c["n"]),
            "all_sector_nd_pct": pct(c["nd_sec_I"] + c["nd_sec_nonI"], c["n"]),
            "gestione_I_sector_nd_pct": pct(c["nd_sec_I"], c["n_I"]),
            "gestione_I_tariff_nd_pct": pct(c["nd_tar_I"], c["n_I"]),
            "gestione_I_tariff_group_nd_pct": pct(c["nd_grp_I"], c["n_I"]),
        })
# 2026 all-year Gestione I ND by month extremes
rows26 = out["monthly"]["2026"]
hi = max(rows26, key=lambda x: x["gestione_I_sector_nd_pct"])
lo = min(rows26, key=lambda x: x["gestione_I_sector_nd_pct"])
out["summary_2026"] = {
    "gestione_I_sector_nd_month_max": [hi["month"], hi["gestione_I_sector_nd_pct"]],
    "gestione_I_sector_nd_month_min": [lo["month"], lo["gestione_I_sector_nd_pct"]],
    "oct_all_sector_nd_pct": rows26[9]["all_sector_nd_pct"],
    "oct_gestione_I_sector_nd_pct": rows26[9]["gestione_I_sector_nd_pct"],
    "oct_share_S_pct": rows26[9]["share_S_pct"],
    "oct_share_A_pct": rows26[9]["share_A_pct"],
}
# regional Oct Gestione I ND 2026
reg_out = {}
for reg in sorted(reg_mon):
    c = reg_mon[reg]["2026"][10]
    reg_out[reg] = {"n": c["n"], "n_I": c["n_I"], "gestione_I_sector_nd_pct": pct(c["nd_sec_I"], c["n_I"]),
                    "all_sector_nd_pct": pct(c["nd_sec_I"] + c["nd_sec_nonI"], c["n"])}
out["region_oct_2026"] = reg_out
# national Gestione I Oct 2026 check and year total check
ci = mon["2026"][10]
out["national_oct_2026_gestione_I_tariff_nd_pct"] = pct(ci["nd_tar_I"], ci["n_I"])
year_n_I = sum(mon["2026"][m]["n_I"] for m in range(1, 11))
year_nd_tar_I = sum(mon["2026"][m]["nd_tar_I"] for m in range(1, 11))
assert year_n_I == 409937 and year_nd_tar_I == 87465, (year_n_I, year_nd_tar_I)
assert pct(year_nd_tar_I, year_n_I) == 21.34
out["year_2026_gestione_I_n"] = year_n_I
out["year_2026_gestione_I_tariff_nd"] = year_nd_tar_I
out["year_2026_gestione_I_tariff_nd_pct"] = pct(year_nd_tar_I, year_n_I)

txt = json.dumps(out, ensure_ascii=False, indent=2) + "\n"
(HERE / "gestione_month_nd_it.json").write_text(txt, encoding="utf-8", newline="\n")
(S3 / "gestione_month_nd_it.json").write_text(txt, encoding="utf-8", newline="\n")
print("wrote", len(txt), "sha256", hashlib.sha256(txt.encode("utf-8")).hexdigest())
print("2026 monthly gestione I sector ND %:", [(r["month"], r["gestione_I_sector_nd_pct"], r["share_S_pct"], r["share_A_pct"]) for r in rows26])
print("2025 monthly gestione I sector ND %:", [(r["month"], r["gestione_I_sector_nd_pct"]) for r in out["monthly"]["2025"]])
print("summary:", json.dumps(out["summary_2026"], ensure_ascii=False))
print("oct 2026 gestione I tariff ND:", out["national_oct_2026_gestione_I_tariff_nd_pct"])
