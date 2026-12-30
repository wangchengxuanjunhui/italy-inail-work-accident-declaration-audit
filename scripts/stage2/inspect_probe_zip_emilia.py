# -*- coding: utf-8 -*-
import os, io, zipfile, csv, collections, datetime

BASE = os.path.dirname(os.path.abspath(__file__))
zp = os.path.join(BASE, "_probe", "DatiConCadenzaMensileInfortuniEmiliaRomagna_csv.zip")
z = zipfile.ZipFile(zp)
name = [n for n in z.namelist() if n.endswith(".csv")][0]
txt = z.read(name).decode("utf-8", "ignore")
rdr = csv.DictReader(io.StringIO(txt), delimiter=";")
rows = list(rdr)
print("rows", len(rows))
by_rilev = collections.defaultdict(list)
for r in rows:
    by_rilev[r["DataRilevazione"]].append(r)
for k, v in by_rilev.items():
    months = collections.Counter(r["DataAccadimento"][3:10] for r in v)
    print("rilev", k, "n", len(v), "acc mon", sorted(months.items())[:15])
    print("  date range", min(r["DataAccadimento"] for r in v), max(r["DataAccadimento"] for r in v))
    print("  protocol range", min(r["DataProtocollo"] for r in v), max(r["DataProtocollo"] for r in v))
    print("  deaths", sum(1 for r in v if r["DataMorte"]))
    print("  ND sec", round(sum(1 for r in v if r["SettoreAttivitaEconomica"] == "ND") / len(v) * 100, 2),
          "tariff", round(sum(1 for r in v if r["GestioneTariffaria"] == "ND") / len(v) * 100, 2))

# For 2026 rilev, Oct cases: compare total to national Oct 2026 55,130? region only.
r26 = by_rilev["31/10/2026"]
oct26 = [r for r in r26 if r["DataAccadimento"][3:10] == "10/2026"]
print("Oct2026 rows", len(oct26), "M/N mode", collections.Counter(r["ModalitaAccadimento"] for r in oct26))
print("Oct2026 protoc months", collections.Counter(r["DataProtocollo"][3:10] for r in oct26).most_common(5))
# check whether all protocol <= end Oct 2026
print("prot max Oct26", max(r["DataProtocollo"] for r in oct26))
# monthly ytd sums
for mm in range(1, 11):
    tag = f"{mm:02d}/2026"
    n = sum(1 for r in r26 if r["DataAccadimento"][3:10] == tag)
    print("2026", tag, n)
