# -*- coding: utf-8 -*-
"""Quick verification of INAIL regional CSV ZIP totals vs national monthly table (stage 2 setup)."""
import os, io, re, json, zipfile, csv, collections, hashlib
import pymupdf

BASE = os.path.dirname(os.path.abspath(__file__))
ZIPS = os.path.join(BASE, "_cache_zip")
S1 = os.path.abspath(os.path.join(BASE, "..", "stage1", "_cache"))
OUT = os.path.abspath(os.path.join(BASE, "..", "..", "..", "阶段2-B-意大利INAIL月度申报测量审计"))
os.makedirs(OUT, exist_ok=True)

meta = json.load(open(os.path.join(BASE, "stage2_it_zip_fetch_meta.json"), encoding="utf-8"))
files = sorted(f for f in os.listdir(ZIPS) if f.endswith(".zip"))

by_region = {}
tot_rows = 0
for fn in files:
    z = zipfile.ZipFile(os.path.join(ZIPS, fn))
    csvn = [n for n in z.namelist() if n.lower().endswith(".csv")]
    if not csvn:
        by_region[fn] = {"error": "no csv"}
        continue
    txt = z.read(csvn[0]).decode("utf-8", "ignore")
    rdr = csv.DictReader(io.StringIO(txt), delimiter=";")
    rows = list(rdr)
    tot_rows += len(rows)
    d = {"rows": len(rows), "by_rilev": collections.Counter(), "by_month": collections.defaultdict(collections.Counter)}
    for r in rows:
        ri = r.get("DataRilevazione", "")
        acc = r.get("DataAccadimento", "")
        mon = acc[3:10] if len(acc) >= 9 else ""
        d["by_rilev"][ri] += 1
        d["by_month"][ri][mon] += 1
    by_region[fn] = {"rows": d["rows"], "by_rilev": dict(d["by_rilev"]), "by_month": {kk: dict(vv) for kk, vv in d["by_month"].items()}}
    print(fn, len(rows), dict(d["by_rilev"]))

# totals
r26 = collections.Counter()
r25 = collections.Counter()
for fn, d in by_region.items():
    if "by_month" not in d:
        continue
    for mm, n in d["by_month"].get("31/10/2026", {}).items():
        r26[mm] += n
    for mm, n in d["by_month"].get("31/10/2025", {}).items():
        r25[mm] += n
print("2026 by month", sorted(r26.items()))
print("2025 by month", sorted(r25.items()))
print("2026 sum", sum(r26.values()), "expected 518886")
print("2025 sum", sum(r25.values()), "expected 497341")
print("Oct2026", r26.get("10/2026"), "expected 55130")
print("Oct2025", r25.get("10/2025"), "expected 56161")

# parse national B1.2 table rows from PDF (page 8, index 7)
doc = pymupdf.open(os.path.join(S1, "it_inail_tab_naz_Ott2026.pdf"))
txt = doc[7].get_text()

def getv(txt, label):
    m = re.search(re.escape(label) + r"\n([\d.]+)\n([\d.]+)\n([\d.]+)\n([\d.]+)", txt)
    return [int(x.replace(".", "")) for x in m.groups()] if m else None

reg_names = ["Piemonte", "Valle D'Aosta", "Lombardia", "Liguria", "Bolzano - Bozen", "Trento", "Veneto",
             "Friuli Venezia Giulia", "Emilia Romagna", "Toscana", "Umbria", "Marche", "Lazio", "Abruzzo",
             "Molise", "Campania", "Puglia", "Basilicata", "Calabria", "Sicilia", "Sardegna", "Non Determinato"]
nat = {k: getv(txt, k) for k in reg_names}
print("national B1.2 rows:")
for k in ["Lombardia", "Emilia Romagna", "Veneto", "Trento", "Bolzano - Bozen", "Non Determinato"]:
    print("  ", k, nat.get(k))

zip_slugs = {
    "Abruzzo": "DatiConCadenzaMensileInfortuniAbruzzo_csv.zip",
    "Basilicata": "DatiConCadenzaMensileInfortuniBasilicata_csv.zip",
    "Calabria": "DatiConCadenzaMensileInfortuniCalabria_csv.zip",
    "Campania": "DatiConCadenzaMensileInfortuniCampania_csv.zip",
    "Emilia Romagna": "DatiConCadenzaMensileInfortuniEmiliaRomagna_csv.zip",
    "Friuli Venezia Giulia": "DatiConCadenzaMensileInfortuniFriuliVeneziaGiulia_csv.zip",
    "Lazio": "DatiConCadenzaMensileInfortuniLazio_csv.zip",
    "Liguria": "DatiConCadenzaMensileInfortuniLiguria_csv.zip",
    "Lombardia": "DatiConCadenzaMensileInfortuniLombardia_csv.zip",
    "Marche": "DatiConCadenzaMensileInfortuniMarche_csv.zip",
    "Molise": "DatiConCadenzaMensileInfortuniMolise_csv.zip",
    "Piemonte": "DatiConCadenzaMensileInfortuniPiemonte_csv.zip",
    "Puglia": "DatiConCadenzaMensileInfortuniPuglia_csv.zip",
    "Sardegna": "DatiConCadenzaMensileInfortuniSardegna_csv.zip",
    "Sicilia": "DatiConCadenzaMensileInfortuniSicilia_csv.zip",
    "Toscana": "DatiConCadenzaMensileInfortuniToscana_csv.zip",
    "Umbria": "DatiConCadenzaMensileInfortuniUmbria_csv.zip",
    "Valle D'Aosta": "DatiConCadenzaMensileInfortuniValledAosta_csv.zip",
    "Veneto": "DatiConCadenzaMensileInfortuniVeneto_csv.zip",
    "Trentino Alto Adige": "DatiConCadenzaMensileInfortuniTrentinoAltoAdige_csv.zip",
}
print("\nregion comparisons (Oct2025, Oct2026, YTD2025, YTD2026): zip vs national")
mism = []
for nm, fn in zip_slugs.items():
    d = by_region.get(fn, {})
    m25 = d.get("by_month", {}).get("31/10/2025", {})
    m26 = d.get("by_month", {}).get("31/10/2026", {})
    oct25 = m25.get("10/2025", 0); oct26 = m26.get("10/2026", 0)
    ytd25 = sum(m25.values()); ytd26 = sum(m26.values())
    natrow = nat.get(nm) or ([nat["Bolzano - Bozen"][0] + nat["Trento"][0], nat["Bolzano - Bozen"][1] + nat["Trento"][1],
                              nat["Bolzano - Bozen"][2] + nat["Trento"][2], nat["Bolzano - Bozen"][3] + nat["Trento"][3]] if nm == "Trentino Alto Adige" else None)
    ok = natrow == [oct25, oct26, ytd25, ytd26]
    print("  ", nm, [oct25, oct26, ytd25, ytd26], "nat", natrow, "OK" if ok else "DIFF")
    if not ok:
        mism.append(nm)

print("mismatch regions:", mism)
print("trentino split: Bolzano + Trento =", [nat["Bolzano - Bozen"][i] + nat["Trento"][i] for i in range(4)])
print("Non Determinato:", nat.get("Non Determinato"))

summary = {
    "zips": len(files),
    "total_rows": tot_rows,
    "sum_2026_ytd": sum(r26.values()),
    "sum_2025_ytd": sum(r25.values()),
    "oct_2026": r26.get("10/2026"),
    "oct_2025": r25.get("10/2025"),
    "by_month_2026": dict(sorted(r26.items())),
    "by_month_2025": dict(sorted(r25.items())),
    "region_mismatches": mism,
    "national_b12": nat,
    "trentino_combined_2026_ytd": sum(by_region["DatiConCadenzaMensileInfortuniTrentinoAltoAdige_csv.zip"]["by_month"]["31/10/2026"].values()),
    "trentino_national_combined": [nat["Bolzano - Bozen"][i] + nat["Trento"][i] for i in range(4)],
}
json.dump(summary, open(os.path.join(BASE, "stage2_it_zip_verify_probe.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
