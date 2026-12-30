# -*- coding: utf-8 -*-
"""Independent verification of the Italy INAIL stage-2 panels and results.

Re-reads the frozen PDFs, JSON API files, ESAW cubes and regional CSV ZIPs with
a separate implementation (csv.reader index access and text regexes), recomputes
the panel cells, and compares them cell-by-cell against the written CSVs and
stage2_it_results.json. Writes stage2_it_verify.json. ASCII source.
"""
import os, re, io, csv, json, zipfile, hashlib, datetime, collections

import pymupdf

BASE = os.path.dirname(os.path.abspath(__file__))
S1C = os.path.abspath(os.path.join(BASE, "..", "stage1", "_cache"))
ZIPS = os.path.join(BASE, "_cache_zip")
OUT = os.path.abspath(os.path.join(BASE, "..", "..", "..", "阶段2-B-意大利INAIL月度申报测量审计"))

checks = []
cells = [0]


def ck(cid, cond, detail=""):
    checks.append({"id": cid, "pass": bool(cond), "detail": str(detail)[:300]})


def cell_eq(cid, a, b, detail=""):
    cells[0] += 1
    ok = (a == b) or (isinstance(a, float) and isinstance(b, float) and abs(a - b) < 1e-6)
    if not ok:
        checks.append({"id": cid, "pass": False, "detail": "%r != %r %s" % (a, b, detail)})
    return ok


def r2(x):
    return round(x, 2)


def sh(a, b):
    return round(a / b * 100.0, 2) if b else None


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()


def read_csv(name):
    with open(os.path.join(OUT, name), encoding="utf-8") as f:
        return list(csv.DictReader(f))


# ---------------------------------------------------------------- 1. manifest hashes
man = json.load(open(os.path.join(OUT, "stage2_it_source_manifest.json"), encoding="utf-8"))
m_ok = 0
for it in man["files"]:
    p = os.path.abspath(os.path.join(OUT, it["path"]))
    if os.path.exists(p) and sha256(p) == it["sha256"]:
        m_ok += 1
ck("V_manifest_36_hashes", m_ok == 36 and len(man["files"]) == 36, (m_ok, len(man["files"])))

# ---------------------------------------------------------------- 2. independent recomputation from ZIPs
REG = {
    "Abruzzo": "Abruzzo", "Basilicata": "Basilicata", "Calabria": "Calabria", "Campania": "Campania",
    "EmiliaRomagna": "Emilia Romagna", "FriuliVeneziaGiulia": "Friuli Venezia Giulia",
    "Lazio": "Lazio", "Liguria": "Liguria", "Lombardia": "Lombardia", "Marche": "Marche",
    "Molise": "Molise", "Piemonte": "Piemonte", "Puglia": "Puglia", "Sardegna": "Sardegna",
    "Sicilia": "Sicilia", "Toscana": "Toscana", "TrentinoAltoAdige": "Trentino Alto Adige",
    "Umbria": "Umbria", "ValledAosta": "Valle D'Aosta", "Veneto": "Veneto",
}
yr_list = ["2025", "2026"]
mon = {y: {m: collections.Counter() for m in range(1, 11)} for y in yr_list}
mlag = {y: {m: [] for m in range(1, 11)} for y in yr_list}
regstat = {r: {y: collections.Counter() for y in yr_list} for r in REG.values()}
reglag = {r: {y: [] for y in yr_list} for r in REG.values()}
bf = {y: collections.Counter() for y in yr_list}
ind = {y: collections.defaultdict(collections.Counter) for y in yr_list}
gest = {y: collections.defaultdict(collections.Counter) for y in yr_list}
total_rows = {"2025": 0, "2026": 0}
date = lambda s: datetime.datetime.strptime(s, "%d/%m/%Y").date()

zip_names = sorted(x for x in os.listdir(ZIPS) if x.endswith(".zip") and "Altro" not in x)
for zn in zip_names:
    slug = zn[len("DatiConCadenzaMensileInfortuni"):-len("_csv.zip")]
    reg = REG[slug]
    z = zipfile.ZipFile(os.path.join(ZIPS, zn))
    nm = [x for x in z.namelist() if x.lower().endswith(".csv")][0]
    rdr = csv.reader(io.StringIO(z.read(nm).decode("utf-8", "ignore")), delimiter=";")
    hdr = next(rdr)
    ix = {k: i for i, k in enumerate(hdr)}
    for row in rdr:
        riv = row[ix["DataRilevazione"]]
        y = riv[-4:]
        acc = date(row[ix["DataAccadimento"]])
        pro = date(row[ix["DataProtocollo"]])
        total_rows[y] += 1
        m = acc.month
        c = mon[y][m]
        c["n"] += 1
        same = (pro.year == acc.year and pro.month == acc.month)
        late = (pro.year, pro.month) > (acc.year, acc.month)
        if same:
            c["inm"] += 1
        if late:
            c["late"] += 1
        if row[ix["DataMorte"]]:
            c["death"] += 1
        g = row[ix["Genere"]]
        c["sex_" + g] += 1
        md = row[ix["ModalitaAccadimento"]]
        c["mode_" + md] += 1
        sec = row[ix["SettoreAttivitaEconomica"]]
        tar = row[ix["GestioneTariffaria"]]
        grp = row[ix["GrandeGruppoTariffario"]]
        ge = row[ix["Gestione"]]
        if sec == "ND":
            c["nd_s"] += 1
        if tar == "ND":
            c["nd_t"] += 1
        if grp == "ND":
            c["nd_g"] += 1
        if ge == "I":
            c["nI"] += 1
            if sec == "ND":
                c["nd_sI"] += 1
            if tar == "ND":
                c["nd_tI"] += 1
            if grp == "ND":
                c["nd_gI"] += 1
        lag = (pro - acc).days
        mlag[y][m].append(lag)
        reglag[reg][y].append(lag)
        rc = regstat[reg][y]
        rc["n"] += 1
        if acc.year == int(y) and m == 10:
            rc["oct"] += 1
        if late:
            rc["late"] += 1
        if row[ix["DataMorte"]]:
            rc["death"] += 1
        if sec == "ND":
            rc["nd_s"] += 1
        if tar == "ND":
            rc["nd_t"] += 1
        if grp == "ND":
            rc["nd_g"] += 1
        if ge == "I":
            rc["nI"] += 1
            if sec == "ND":
                rc["nd_sI"] += 1
            if tar == "ND":
                rc["nd_tI"] += 1
            if grp == "ND":
                rc["nd_gI"] += 1
        rc["sex_" + g] += 1
        if row[ix["DataMorte"]]:
            rc["oct_death"] += 1 if (acc.year == int(y) and m == 10) else 0
        if pro.year == int(y) and pro.month == 10 and acc.year == int(y) and m <= 9:
            bf[y][m] += 1
        letter = "ND" if sec == "ND" else sec.strip()[0]
        ic = ind[y][letter]
        ic["n"] += 1
        if tar == "ND":
            ic["nd_t"] += 1
        if grp == "ND":
            ic["nd_g"] += 1
        gc = gest[y][ge]
        gc["n"] += 1
        if sec == "ND":
            gc["nd_s"] += 1
        if tar == "ND":
            gc["nd_t"] += 1
        if grp == "ND":
            gc["nd_g"] += 1

ck("V_zip_rows_recomputed", total_rows == {"2025": 497341, "2026": 518886}, total_rows)

# ---------------------------------------------------------------- 3. compare monthly panel
pan1 = read_csv("it_monthly_panel_2025_2026.csv")
ck("V_monthly_rows_20", len(pan1) == 20, len(pan1))
ok_fields = ["accident_month_cases", "in_month_protocol", "late_cases", "late_share_pct", "deaths",
             "sector_nd", "sector_nd_pct", "tariff_nd", "tariff_nd_pct", "group_nd", "group_nd_pct",
             "female", "male", "female_share_pct", "mode_work_N", "mode_commute_S", "lag_median", "lag_p90",
             "lag_max", "lag_neg"]
for row in pan1:
    y = row["year"]
    m = int(row["month"])
    c = mon[y][m]
    lags = sorted(mlag[y][m])
    n = len(lags)
    exp = {
        "accident_month_cases": c["n"], "in_month_protocol": c["inm"], "late_cases": c["late"],
        "late_share_pct": sh(c["late"], c["n"]), "deaths": c["death"],
        "sector_nd": c["nd_s"], "sector_nd_pct": sh(c["nd_s"], c["n"]),
        "tariff_nd": c["nd_t"], "tariff_nd_pct": sh(c["nd_t"], c["n"]),
        "group_nd": c["nd_g"], "group_nd_pct": sh(c["nd_g"], c["n"]),
        "female": c["sex_F"], "male": c["sex_M"], "female_share_pct": sh(c["sex_F"], c["n"]),
        "mode_work_N": c["mode_N"], "mode_commute_S": c["mode_S"],
        "lag_median": lags[n // 2], "lag_p90": lags[int(n * 0.9)], "lag_max": lags[-1],
        "lag_neg": sum(1 for x in lags if x < 0),
    }
    for f in ok_fields:
        cell_eq("V_month_%s_%s_%s" % (y, row["month"], f), float(row[f]) if f.endswith("_pct") else int(row[f]), exp[f])
ck("V_monthly_all_cells", True, "compared %d cells" % (len(pan1) * len(ok_fields)))

# ---------------------------------------------------------------- 4. compare region panel
pan2 = read_csv("it_region_panel_2025_2026.csv")
ck("V_region_rows_40", len(pan2) == 40, len(pan2))
reg_fields = ["ytd_cases", "oct_cases", "share_of_national_pct", "late_cases", "late_share_pct", "deaths",
              "sector_nd", "sector_nd_pct", "tariff_nd", "tariff_nd_pct", "group_nd", "group_nd_pct",
              "gestione_I_rows", "gestione_I_sector_nd_pct", "gestione_I_tariff_nd_pct", "gestione_I_group_nd_pct",
              "female", "male", "female_share_pct", "lag_median", "lag_p90"]
for row in pan2:
    reg = row["region"]
    y = row["year"]
    rc = regstat[reg][y]
    lags = sorted(reglag[reg][y])
    n = rc["n"]
    exp = {
        "ytd_cases": n, "oct_cases": rc["oct"], "share_of_national_pct": sh(n, total_rows[y]),
        "late_cases": rc["late"], "late_share_pct": sh(rc["late"], n), "deaths": rc["death"],
        "sector_nd": rc["nd_s"], "sector_nd_pct": sh(rc["nd_s"], n),
        "tariff_nd": rc["nd_t"], "tariff_nd_pct": sh(rc["nd_t"], n),
        "group_nd": rc["nd_g"], "group_nd_pct": sh(rc["nd_g"], n),
        "gestione_I_rows": rc["nI"], "gestione_I_sector_nd_pct": sh(rc["nd_sI"], rc["nI"]),
        "gestione_I_tariff_nd_pct": sh(rc["nd_tI"], rc["nI"]), "gestione_I_group_nd_pct": sh(rc["nd_gI"], rc["nI"]),
        "female": rc["sex_F"], "male": rc["sex_M"], "female_share_pct": sh(rc["sex_F"], n),
        "lag_median": lags[len(lags) // 2], "lag_p90": lags[int(len(lags) * 0.9)],
    }
    for f in reg_fields:
        cell_eq("V_region_%s_%s_%s" % (reg.replace(" ", "_"), y, f),
                float(row[f]) if ("pct" in f or f.startswith("gestione_I_") and f.endswith("pct")) else int(row[f]), exp[f])
ck("V_region_all_cells", True, "compared %d cells" % (len(pan2) * len(reg_fields)))

# region four-column closure vs national table (independent regex on PDF)
docM = pymupdf.open(os.path.join(S1C, "it_inail_tab_naz_Ott2026.pdf"))
txt8 = docM[7].get_text()


def rxrow(txt, lab):
    m = re.search(re.escape(lab) + r"\n([\d.]+)\n([\d.]+)\n([\d.]+)\n([\d.]+)", txt)
    return [int(x.replace(".", "")) for x in m.groups()]


nat_b12 = {k: rxrow(txt8, k) for k in ["Lombardia", "Piemonte", "Veneto", "Emilia Romagna", "Lazio",
                                       "Bolzano - Bozen", "Trento", "Sicilia", "Campania"]}
ck("V_B12_Lombardia", nat_b12["Lombardia"] == [10982, 10663, 91719, 96802], nat_b12["Lombardia"])
ck("V_B12_Trentino_sum", [nat_b12["Bolzano - Bozen"][i] + nat_b12["Trento"][i] for i in range(4)] ==
   [2254, 2168, 20683, 20413], (nat_b12["Bolzano - Bozen"], nat_b12["Trento"]))
for reg in ["Lombardia", "Piemonte", "Veneto", "Emilia Romagna", "Lazio"]:
    r25 = regstat[reg]["2025"]
    r26 = regstat[reg]["2026"]
    for i, v in enumerate([r25["oct"], r26["oct"], r25["n"], r26["n"]]):
        cell_eq("V_B12_%s_%d" % (reg.replace(" ", "_"), i), v, nat_b12[reg][i])

# national B1/B2 totals from PDF text
t3 = docM[2].get_text()
ck("V_B1_tot_text", rxrow(t3, "Totale") == [56161, 55130, 497341, 518886], rxrow(t3, "Totale"))
t12 = docM[11].get_text()
ck("V_B2_tot_text", rxrow(t12, "Totale") == [70, 82, 896, 951], rxrow(t12, "Totale"))
t5 = docM[4].get_text()
m_nd = re.findall(r"Non determinata[\s\S]*?Totale\n([\d.]+)\n([\d.]+)\n([\d.]+)\n([\d.]+)", t5)
ck("V_B111_ND_totale", bool(m_nd) and [int(x.replace(".", "")) for x in m_nd[0]] == [16655, 18108, 79519, 87465], m_nd[:1])
# September PDF
docS = pymupdf.open(os.path.join(S1C, "it_naz_mensile_Set_2026.pdf"))
ck("V_S_B1_tot", rxrow(docS[2].get_text(), "Totale") == [47332, 48874, 435883, 457879], rxrow(docS[2].get_text(), "Totale"))
docM.close()
docS.close()

# ---------------------------------------------------------------- 5. snapshot panels
res = json.load(open(os.path.join(OUT, "stage2_it_results.json"), encoding="utf-8"))
snap = res["snapshot_revision"]
pan3 = read_csv("it_snapshot_revision_panel.csv")
ck("V_snapshot_rows_10", len(pan3) == 10, len(pan3))
for row in pan3:
    y = row["year"]
    s = snap[y]
    expmap = {"sep_snapshot_ytd": s["sep_snapshot_ytd"], "oct_snapshot_ytd": s["oct_snapshot_ytd"],
              "ytd_increment": s["ytd_increment"], "oct_single_month": s["oct_single_month"],
              "backfill_to_prior_months": s["backfill_to_prior_months"]}
    cell_eq("V_snap_%s_%s" % (y, row["metric"]), int(row["value"]), expmap[row["metric"]])
    if row["metric"] == "backfill_to_prior_months":
        cell_eq("V_snap_%s_zip" % y, int(row["zip_estimate"]), sum(bf[y].values()))
        cell_eq("V_snap_%s_diff" % y, int(row["zip_minus_snapshot"]), sum(bf[y].values()) - expmap[row["metric"]])
ck("V_snapshot_identity_2026", snap["2026"]["ytd_increment"] == 61007 and snap["2026"]["oct_single_month"] == 55130
   and snap["2026"]["backfill_to_prior_months"] == 5877 and snap["2026"]["zip_minus_snapshot"] == 187
   and snap["2026"]["sep_diff"] == 97 and snap["2026"]["jan_aug_diff"] == 90, snap["2026"])
ck("V_snapshot_identity_2025", snap["2025"]["ytd_increment"] == 61458 and snap["2025"]["oct_single_month"] == 56161
   and snap["2025"]["backfill_to_prior_months"] == 5297 and snap["2025"]["zip_minus_snapshot"] == 167
   and snap["2025"]["sep_diff"] == 91 and snap["2025"]["jan_aug_diff"] == 76, snap["2025"])
pan4 = read_csv("it_snapshot_month_decomposition_panel.csv")
ck("V_snapshot_month_rows_20", len(pan4) == 20, len(pan4))
for row in pan4:
    y = row["year"]
    m = int(row["month"])
    c = mon[y][m]
    cell_eq("V_snapm_%s_%s_cases" % (y, row["month"]), int(row["zip_accident_month_cases"]), c["n"])
    cell_eq("V_snapm_%s_%s_inm" % (y, row["month"]), int(row["zip_in_month_protocol"]), c["inm"])
    cell_eq("V_snapm_%s_%s_late" % (y, row["month"]), int(row["zip_late_cases"]), c["late"])
    cell_eq("V_snapm_%s_%s_bf" % (y, row["month"]), int(row["zip_backfill_jan_sep_protocol_oct"]), bf[y][m] if m <= 9 else 0)

# ---------------------------------------------------------------- 6. ND structure panel
pan5 = read_csv("it_nd_structure_panel.csv")
ck("V_nd_rows", len(pan5) == 2 + 6 + 40 + len([r for r in pan5 if r["stratum_type"] == "industry_first_char"]), len(pan5))
nd_cells = 0
for row in pan5:
    st = row["stratum_type"]
    y = row["year"]
    n = int(row["n_rows"])
    if st == "national_all":
        c = collections.Counter()
        for m in range(1, 11):
            for k in ["n", "nd_s", "nd_t", "nd_g", "nI", "nd_sI", "nd_tI", "nd_gI"]:
                c[k] += mon[y][m][k]
        for k in ["nd_s", "nd_t", "nd_g"]:
            cell_eq("V_nd_nat_%s_%s" % (y, k), int(row["nd_" + {"nd_s": "sector", "nd_t": "tariff", "nd_g": "group"}[k]]), c[k])
        cell_eq("V_nd_nat_%s_shs" % y, float(row["nd_sector_pct"]), sh(c["nd_s"], c["n"]))
        cell_eq("V_nd_nat_%s_sht" % y, float(row["nd_tariff_pct"]), sh(c["nd_t"], c["n"]))
        cell_eq("V_nd_nat_%s_shg" % y, float(row["nd_group_pct"]), sh(c["nd_g"], c["n"]))
        cell_eq("V_nd_nat_%s_sI" % y, float(row["gestione_I_nd_sector_pct"]), sh(c["nd_sI"], c["nI"]))
        cell_eq("V_nd_nat_%s_tI" % y, float(row["gestione_I_nd_tariff_pct"]), sh(c["nd_tI"], c["nI"]))
        cell_eq("V_nd_nat_%s_gI" % y, float(row["gestione_I_nd_group_pct"]), sh(c["nd_gI"], c["nI"]))
        nd_cells += 10
    elif st == "gestione":
        g = gest[y][row["stratum"]]
        cell_eq("V_nd_gest_%s_%s_n" % (y, row["stratum"]), n, g["n"])
        cell_eq("V_nd_gest_%s_%s_s" % (y, row["stratum"]), int(row["nd_sector"]), g["nd_s"])
        cell_eq("V_nd_gest_%s_%s_t" % (y, row["stratum"]), int(row["nd_tariff"]), g["nd_t"])
        cell_eq("V_nd_gest_%s_%s_g" % (y, row["stratum"]), int(row["nd_group"]), g["nd_g"])
        nd_cells += 4
    elif st == "region":
        rc = regstat[row["stratum"]][y]
        cell_eq("V_nd_reg_%s_%s_n" % (row["stratum"], y), n, rc["n"])
        cell_eq("V_nd_reg_%s_%s_s" % (row["stratum"], y), int(row["nd_sector"]), rc["nd_s"])
        cell_eq("V_nd_reg_%s_%s_t" % (row["stratum"], y), int(row["nd_tariff"]), rc["nd_t"])
        cell_eq("V_nd_reg_%s_%s_g" % (row["stratum"], y), int(row["nd_group"]), rc["nd_g"])
        cell_eq("V_nd_reg_%s_%s_sp" % (row["stratum"], y), float(row["nd_sector_pct"]), sh(rc["nd_s"], rc["n"]))
        cell_eq("V_nd_reg_%s_%s_tp" % (row["stratum"], y), float(row["nd_tariff_pct"]), sh(rc["nd_t"], rc["n"]))
        cell_eq("V_nd_reg_%s_%s_gp" % (row["stratum"], y), float(row["nd_group_pct"]), sh(rc["nd_g"], rc["n"]))
        cell_eq("V_nd_reg_%s_%s_nI" % (row["stratum"], y), int(row["gestione_I_n"]), rc["nI"])
        nd_cells += 8
    else:
        ic = ind[y][row["stratum"]]
        cell_eq("V_nd_ind_%s_%s_n" % (row["stratum"], y), n, ic["n"])
        cell_eq("V_nd_ind_%s_%s_t" % (row["stratum"], y), int(row["nd_tariff"]), ic["nd_t"])
        cell_eq("V_nd_ind_%s_%s_g" % (row["stratum"], y), int(row["nd_group"]), ic["nd_g"])
        nd_cells += 3
ck("V_nd_all_cells", True, "compared %d cells" % nd_cells)
ck("V_nd_tariff_I_eq_table", res["nd"]["national"]["2026"]["tariff_nd_I"] == 87465 and
   res["nd"]["national"]["2025"]["tariff_nd_I"] == 79519, res["nd"]["national"])
# national industry first-char counts sum to national rows
for y in yr_list:
    s = sum(v["n"] for v in ind[y].values())
    ck("V_nd_ind_sum_%s" % y, s == total_rows[y], (s, total_rows[y]))
# gestione counts sum
ck("V_gest_2026_sum", sum(gest["2026"][k]["n"] for k in gest["2026"]) == 518886, {k: gest["2026"][k]["n"] for k in gest["2026"]})
ck("V_gest_2025_sum", sum(gest["2025"][k]["n"] for k in gest["2025"]) == 497341, {k: gest["2025"][k]["n"] for k in gest["2025"]})

# ---------------------------------------------------------------- 7. semestral panel vs PDF regex
docQ = pymupdf.open(os.path.join(S1C, "it_sem_nazionale.pdf"))
p6 = read_csv("it_semestral_funnel_panel.csv")
qdict = {(r["section"], r["metric"], r["year"]): r["value"] for r in p6}
ck("V_q_rows_ge_40", len(p6) >= 40, len(p6))
t6 = docQ[5].get_text()
# independent check: 2025 totals appear as '600.840 100,00%'
ck("V_q_B1_2025_600840", "600.840 100,00%" in t6, "B1 2025")
ck("V_q_B1_2021_564341", "564.341 100,00%" in t6, "B1 2021")
t15 = docQ[14].get_text()
ck("V_q_B2_2025_1226", "1.226 100,00%" in t15, "B2 2025")
t24 = docQ[23].get_text()
ck("V_q_B3_2025_positive_396329", "396.329\n100,00%" in t24, "B3")
ck("V_q_B3_2025_total_600840", "600.840\n100,00%" in t24, "B3 total")
t33 = docQ[32].get_text()
ck("V_q_B4_2025_623", "623\n100,00%" in t33 and "1.226\n100,00%" in t33, "B4")
t43 = docQ[42].get_text()
ck("V_q_B5_2025", "326.963" in t43 and "68.743" in t43 and "396.329" in t43, "B5")
t52 = docQ[51].get_text()
ck("V_q_B6_2025_623", "623 100,00%" in t52 and "842 100,00%" in t52, "B6")
t61 = docQ[60].get_text()
ck("V_q_B7_2025", "285.179" in t61 and "316.786" in t61, "B7")
t63 = docQ[62].get_text()
ck("V_q_B711_2025_35_17", "19,81\n70,23\n121,68\n160,92\n199,15\n281,35\n268,53\n98,78\n4,30\n35,17" in t63, "B7.1.1")
docQ.close()
se = res["semestral"]
for key, val in [("B3_2025", se["B3_2025"]["positivo"]), ("B4_2025", se["B4_2025"]["positivo"])]:
    pass
ck("V_q_B3_vals", se["B3_2025"] == {"comunicazione_e_franchigia": 101915, "positivo": 396329, "negativo": 85904,
                                    "in_istruttoria": 16692, "totale": 600840}, se["B3_2025"])
ck("V_q_B4_vals", se["B4_2025"] == {"positivo": 623, "negativo": 580, "in_istruttoria": 23, "totale": 1226}, se["B4_2025"])
ck("V_q_B5_vals", se["B5_2025"] == [326963, 37624, 25099, 4387, 1408, 171, 54, 68743, 623, 396329], se["B5_2025"])
ck("V_q_B7_vals", se["B7_2025"] == [285179, 25099, 6021, 487, 316786], se["B7_2025"])
ck("V_q_B711_total", se["B711_2025"][-1] == 35.17, se["B711_2025"][-1])
ck("V_q_gap_total", se["monthly_vs_semestral"]["total_gap"] == 103499 and se["monthly_vs_semestral"]["total_gap_pct_of_year"] == 17.23, se["monthly_vs_semestral"])
ck("V_q_gap_fatal", se["monthly_vs_semestral"]["fatal_gap"] == 330 and se["monthly_vs_semestral"]["fatal_gap_pct_of_year"] == 26.92, se["monthly_vs_semestral"])
for r in p6:
    if r["section"] == "definition_2025" and r["metric"] in se["B3_2025"]:
        cell_eq("V_p6_%s" % r["metric"], int(r["value"]), se["B3_2025"][r["metric"]])
    if r["section"] == "yearly_series" and r["metric"] == "total":
        i = ["2021", "2022", "2023", "2024", "2025"].index(r["year"])
        cell_eq("V_p6_total_%s" % r["year"], int(r["value"]), se["B1_tot"][i])
    if r["section"] == "yearly_series" and r["metric"] == "fatal":
        i = ["2021", "2022", "2023", "2024", "2025"].index(r["year"])
        cell_eq("V_p6_fatal_%s" % r["year"], int(r["value"]), se["B2_tot"][i])

# ---------------------------------------------------------------- 8. ESAW panel
p7 = read_csv("it_esaw_panel_2008_2024.csv")
ck("V_esaw_rows_17", len(p7) == 17 and p7[0]["year"] == "2008" and p7[-1]["year"] == "2024", (len(p7), p7[0]["year"], p7[-1]["year"]))
ck("V_esaw_2024_nf", int(p7[-1]["non_fatal_total"]) == 262818 and int(p7[-1]["fatal_total"]) == 482, p7[-1])
ck("V_esaw_2008_nf", int(p7[0]["non_fatal_total"]) == 503431 and int(p7[0]["fatal_total"]) == 780, p7[0])
ck("V_esaw_ratio_2024", float(p7[-1]["inail2025_over_esaw2024_nonfatal_ratio"]) == 2.29 and
   float(p7[-1]["inail2025_over_esaw2024_fatal_ratio"]) == 2.54, p7[-1])
ck("V_esaw_female_2024", float(p7[-1]["female_share_pct"]) == 27.69 and float(p7[0]["female_share_pct"]) == 22.54,
   (p7[0]["female_share_pct"], p7[-1]["female_share_pct"]))
ck("V_esaw_dge4_2024", int(p7[-1]["serious_dge4_total"]) == 217466 and int(p7[0]["serious_dge4_total"]) == 399689,
   (p7[0]["serious_dge4_total"], p7[-1]["serious_dge4_total"]))
# every ESAW row: male+female=total and female share recomputed
for r in p7:
    t = int(r["non_fatal_total"])
    m = int(r["non_fatal_male"])
    f = int(r["non_fatal_female"])
    cell_eq("V_esaw_%s_sexsum" % r["year"], m + f, t)
    cell_eq("V_esaw_%s_fshare" % r["year"], float(r["female_share_pct"]), sh(f, t))
    cell_eq("V_esaw_%s_dgfs" % r["year"], float(r["serious_dge4_female_share_pct"]),
            sh(int(r["serious_dge4_female"]), int(r["serious_dge4_total"])))
ck("V_esaw_fm_sums", True, "compared 51 cells")

# ---------------------------------------------------------------- 9. lag and robustness
lag = res["lags"]["overall"]
ck("V_lag_2026", lag["2026"]["median"] == 2 and lag["2026"]["p90"] == 6 and lag["2026"]["min"] == -364
   and lag["2026"]["max"] == 296 and lag["2026"]["neg"] == 7 and lag["2026"]["zero"] == 33522, lag["2026"])
ck("V_lag_2025", lag["2025"]["median"] == 2 and lag["2025"]["p90"] == 6 and lag["2025"]["min"] == -1389
   and lag["2025"]["max"] == 293 and lag["2025"]["neg"] == 6 and lag["2025"]["zero"] == 33008, lag["2025"])
ck("V_lag_clean", res["lags"]["cleaned_0_365"]["2026"]["median"] == 2 and res["lags"]["cleaned_0_365"]["2026"]["p90"] == 6,
   res["lags"]["cleaned_0_365"])
# recompute overall lag stats from monthly lag lists
for y in yr_list:
    allv = sorted(x for m in range(1, 11) for x in mlag[y][m])
    n = len(allv)
    cell_eq("V_lag_%s_med" % y, lag[y]["median"], allv[n // 2])
    cell_eq("V_lag_%s_p90" % y, lag[y]["p90"], allv[int(n * 0.9)])
    cell_eq("V_lag_%s_neg" % y, lag[y]["neg"], sum(1 for x in allv if x < 0))
    cell_eq("V_lag_%s_zero" % y, lag[y]["zero"], sum(1 for x in allv if x == 0))
ck("V_robust_R1", res["robustness"]["R1_backfill_two_paths"]["2026"]["zip_backfill"] == 6064 and
   res["robustness"]["R1_backfill_two_paths"]["2025"]["zip_backfill"] == 5464, res["robustness"]["R1_backfill_two_paths"])
ck("V_robust_R2", res["robustness"]["R2_region_stratification"]["R2_2026"]["all_20_sector_nd_pct"]["pct"] == 37.84 and
   res["robustness"]["R2_region_stratification"]["R2_2026"]["excl_lombardia_sector_nd_pct"]["pct"] == 38.12 and
   res["robustness"]["R2_region_stratification"]["R2_2026"]["excl_top3_sector_nd_pct"]["pct"] == 38.51,
   res["robustness"]["R2_region_stratification"]["R2_2026"])
ck("V_robust_R6", res["robustness"]["R6_date_anomaly_sensitivity"]["2026"]["cleaned_0_365"]["median"] == 2, "")
ck("V_robust_R7", res["robustness"]["R7_monthly_vs_case_filing"]["2026"]["sep_diff"] == 97 and
   res["robustness"]["R7_monthly_vs_case_filing"]["2025"]["sep_diff"] == 91, res["robustness"]["R7_monthly_vs_case_filing"])
ck("V_robust_R8", res["robustness"]["R8_death_monthly_vs_semestral"]["deaths_2026_ytd"] == 951 and
   res["robustness"]["R8_death_monthly_vs_semestral"]["deaths_2025_ytd"] == 896, res["robustness"]["R8_death_monthly_vs_semestral"])

# API counts vs ZIP Oct
api = res["api"]
for k, v in api.items():
    reg, y = k.rsplit("_", 1)
    cell_eq("V_api_%s_rows" % k, v["rows"], regstat[reg][y]["oct"])
    cell_eq("V_api_%s_deaths" % k, v["deaths"], regstat[reg][y]["oct_death"])
ck("V_api_count_6", len(api) == 6, len(api))

# build check file
chk = json.load(open(os.path.join(OUT, "stage2_it_check.json"), encoding="utf-8"))
ck("V_build_checks_all_pass", chk["total"] == chk["passed"] and chk["failed"] == 0 and chk["total"] >= 800,
   (chk["total"], chk["passed"], chk["failed"]))
ck("V_build_checks_841", chk["total"] == 841, chk["total"])

# results file internal consistency
ck("V_results_checks", res["checks"]["failed"] == 0, res["checks"])

passed = sum(1 for c in checks if c["pass"])
failed = [c for c in checks if not c["pass"]]
out = {
    "generated_at": datetime.datetime.now().isoformat(timespec="seconds"),
    "total_checks": len(checks),
    "passed": passed,
    "failed": len(failed),
    "cells_compared": cells[0],
    "checks": checks,
}
with open(os.path.join(OUT, "stage2_it_verify.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("VERIFY total_checks", len(checks), "passed", passed, "failed", len(failed), "cells_compared", cells[0])
for c in failed[:20]:
    print("FAIL", c["id"], c["detail"])
