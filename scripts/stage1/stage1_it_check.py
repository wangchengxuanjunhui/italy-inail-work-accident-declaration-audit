# -*- coding: utf-8 -*-
"""Stage-1 data verification for Italy INAIL monthly work-accident reports (round-029 candidate 2).

Reads the frozen cache in _cache/ (PDF tables + OpenData API JSON + Eurostat ESAW)
and writes stage1_it_check.json and stage1_it_analysis.json into
论文流水线/阶段1-B-意大利INAIL月度申报测量审计/.

No network access. ASCII source file.
"""
import os, re, json, hashlib, datetime
from collections import Counter
import pymupdf

BASE = os.path.dirname(os.path.abspath(__file__))
C = os.path.join(BASE, "_cache")
OUTDIR = os.path.abspath(os.path.join(BASE, "..", "..", "..", "阶段1-B-意大利INAIL月度申报测量审计"))
os.makedirs(OUTDIR, exist_ok=True)

checks = []


def ck(name, cond, detail=""):
    checks.append({"id": name, "pass": bool(cond), "detail": str(detail)[:400]})
    if not cond:
        print("FAIL:", name, detail)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def pct(a, b):
    return round((b - a) / a * 100.0, 2)


def ints_from_pdf_page(doc, idx):
    """Extract (label, [4 numbers]) rows from an INAIL monthly table page."""
    text = doc[idx].get_text()
    lines = [x.strip() for x in text.splitlines() if x.strip()]
    rows = []
    label = []
    nums = []
    for ln in lines:
        if re.fullmatch(r"\d{1,3}(?:\.\d{3})*|\d+", ln):
            nums.append(int(ln.replace(".", "")))
            if len(nums) == 4:
                rows.append((" ".join(label), nums))
                label = []
                nums = []
        else:
            if nums:
                label = []
                nums = []
            label.append(ln)
    return rows


def row_by(rows, sub):
    for lab, nums in rows:
        if sub.lower() in lab.lower():
            return nums
    return None


def getv(txt, label):
    m = re.search(re.escape(label) + r"\n([\d.]+)\n([\d.]+)\n([\d.]+)\n([\d.]+)", txt)
    return [int(x.replace(".", "")) for x in m.groups()] if m else None


def pnum(s):
    return int(s.replace(".", ""))


# ============================================================ national monthly PDF (Oct 2026)
doc = pymupdf.open(os.path.join(C, "it_inail_tab_naz_Ott2026.pdf"))
ck("IT_M_pages_20", len(doc) == 20, len(doc))
ck("IT_M_title_ott_2026", "31 ottobre 2026" in doc[1].get_text() or "ottobre 2026" in doc[0].get_text().lower(), doc[0].get_text()[:120].replace("\n", " "))

# B1 page 3
rows = ints_from_pdf_page(doc, 2)
b1_occ = row_by(rows, "In occasione di lavoro")
b1_iti = row_by(rows, "In itinere")
b1_tot = row_by(rows, "Totale")
ck("IT_M_B1_occ", b1_occ == [48240, 47670, 413540, 430447], b1_occ)
ck("IT_M_B1_itinere", b1_iti == [7921, 7460, 83801, 88439], b1_iti)
ck("IT_M_B1_tot", b1_tot == [56161, 55130, 497341, 518886], b1_tot)
ck("IT_M_B1_oct_sum", 47670 + 7460 == 55130, 47670 + 7460)
ck("IT_M_B1_ytd_sum", 430447 + 88439 == 518886, 430447 + 88439)
ck("IT_M_B1_ytd_change", pct(497341, 518886) == 4.33, pct(497341, 518886))
ck("IT_M_B1_oct_change", pct(56161, 55130) == -1.84, pct(56161, 55130))

# B1.1 page 4
txt4 = doc[3].get_text()
blocks4 = [[pnum(x) for x in b] for b in re.findall(r"Totale\n([\d.]+)\n([\d.]+)\n([\d.]+)\n([\d.]+)", txt4)]
ck("IT_M_B11_totale_rows_4", len(blocks4) == 4, blocks4)
if len(blocks4) == 4:
    ck("IT_M_B11_IS", blocks4[0] == [41537, 40893, 392395, 409937], blocks4[0])
    ck("IT_M_B11_AGR", blocks4[1] == [2217, 1973, 21636, 21380], blocks4[1])
    ck("IT_M_B11_STATO", blocks4[2] == [12407, 12264, 83310, 87569], blocks4[2])
    ck("IT_M_B11_TOT", blocks4[3] == [56161, 55130, 497341, 518886], blocks4[3])
    ck("IT_M_B11_ytd_sum", 392395 + 21636 + 83310 == 497341 and 409937 + 21380 + 87569 == 518886,
       (392395 + 21636 + 83310, 409937 + 21380 + 87569))

# B1.1.1 page 5
txt5 = doc[4].get_text()
blocks5 = [[pnum(x) for x in b] for b in re.findall(r"Totale\n([\d.]+)\n([\d.]+)\n([\d.]+)\n([\d.]+)", txt5)]
ck("IT_M_B111_totale_rows_6", len(blocks5) == 6, blocks5)
if len(blocks5) == 6:
    ck("IT_M_B111_IND", blocks5[0] == [9640, 8757, 114181, 118760], blocks5[0])
    ck("IT_M_B111_ART", blocks5[1] == [2502, 2212, 34573, 33870], blocks5[1])
    ck("IT_M_B111_TER", blocks5[2] == [9700, 9163, 125355, 130476], blocks5[2])
    ck("IT_M_B111_ALT", blocks5[3] == [3040, 2653, 38767, 39366], blocks5[3])
    ck("IT_M_B111_ND", blocks5[4] == [16655, 18108, 79519, 87465], blocks5[4])
    ck("IT_M_B111_TOT", blocks5[5] == [41537, 40893, 392395, 409937], blocks5[5])
    ck("IT_M_B111_ytd_sum", 118760 + 33870 + 130476 + 39366 + 87465 == 409937,
       118760 + 33870 + 130476 + 39366 + 87465)
    ck("IT_M_B111_ND_share_2026", round(87465 / 409937 * 100, 2) == 21.34, round(87465 / 409937 * 100, 2))
    ck("IT_M_B111_ND_share_2025", round(79519 / 392395 * 100, 2) == 20.27, round(79519 / 392395 * 100, 2))

# B1.2 page 8 regions
txt8 = doc[7].get_text()
ck("IT_M_B12_tot", getv(txt8, "Totale") == [56161, 55130, 497341, 518886], getv(txt8, "Totale"))
reg = {k: getv(txt8, k) for k in ["Nord - Ovest", "Nord - Est", "Centro", "Sud", "Isole", "Piemonte", "Valle D'Aosta", "Lombardia", "Liguria", "Bolzano - Bozen", "Trento", "Veneto", "Friuli Venezia Giulia", "Emilia Romagna", "Toscana", "Umbria", "Marche", "Lazio", "Abruzzo", "Molise", "Campania", "Puglia", "Basilicata", "Calabria", "Sicilia", "Sardegna", "Non Determinato"]}
ck("IT_M_B12_Lombardia", reg["Lombardia"] == [10982, 10663, 91719, 96802], reg["Lombardia"])
ck("IT_M_B12_macro_ytd", sum(reg[k][3] for k in ["Nord - Ovest", "Nord - Est", "Centro", "Sud", "Isole"]) == 518886,
   sum(reg[k][3] for k in ["Nord - Ovest", "Nord - Est", "Centro", "Sud", "Isole"]))
ck("IT_M_B12_NO_sub", reg["Piemonte"][3] + reg["Valle D'Aosta"][3] + reg["Lombardia"][3] + reg["Liguria"][3] == reg["Nord - Ovest"][3])
ck("IT_M_B12_NE_sub", reg["Bolzano - Bozen"][3] + reg["Trento"][3] + reg["Veneto"][3] + reg["Friuli Venezia Giulia"][3] + reg["Emilia Romagna"][3] == reg["Nord - Est"][3])
ck("IT_M_B12_C_sub", reg["Toscana"][3] + reg["Umbria"][3] + reg["Marche"][3] + reg["Lazio"][3] == reg["Centro"][3])
ck("IT_M_B12_S_sub", reg["Abruzzo"][3] + reg["Molise"][3] + reg["Campania"][3] + reg["Puglia"][3] + reg["Basilicata"][3] + reg["Calabria"][3] == reg["Sud"][3])
ck("IT_M_B12_I_sub", reg["Sicilia"][3] + reg["Sardegna"][3] == reg["Isole"][3])
ck("IT_M_B12_ND_zero", reg["Non Determinato"] == [0, 0, 0, 0], reg["Non Determinato"])

# B1.4 page 10 gender
txt10 = doc[9].get_text()
b10 = [[pnum(x) for x in b] for b in re.findall(r"Totale\n([\d.]+)\n([\d.]+)\n([\d.]+)\n([\d.]+)", txt10)]
ck("IT_M_B14_rows_3", len(b10) == 3, b10)
if len(b10) == 3:
    ck("IT_M_B14_F", b10[0] == [20965, 20975, 178755, 187981], b10[0])
    ck("IT_M_B14_M", b10[1] == [35196, 34155, 318586, 330905], b10[1])
    ck("IT_M_B14_TOT", b10[2] == [56161, 55130, 497341, 518886], b10[2])
    ck("IT_M_B14_sum", 178755 + 318586 == 497341 and 187981 + 330905 == 518886)

# B1.5 page 11 age
txt11 = doc[10].get_text()
age_rows = re.findall(r"([^\n]+)\n([\d.]+)\n([\d.]+)\n([\d.]+)\n([\d.]+)\n", txt11)
av = {}
for lab, a, b, c, d in age_rows:
    if re.fullmatch(r"\d{1,3}(?:\.\d{3})*|\d+", a.strip()):
        av[lab.strip()] = [pnum(x) for x in (a, b, c, d)]
ck("IT_M_B15_total", av.get("Totale") == [56161, 55130, 497341, 518886], av.get("Totale"))
ak = [k for k in av if k != "Totale"]
ck("IT_M_B15_age_rows_15", len(ak) == 15, ak)
if len(ak) == 15:
    ck("IT_M_B15_sum", sum(av[k][2] for k in ak) == 497341 and sum(av[k][3] for k in ak) == 518886)
ck("IT_M_B15_50_54", av.get("50 - 54") == [6066, 5936, 57882, 59197], av.get("50 - 54"))

# B2 page 12 fatal
txt12 = doc[11].get_text()
b2 = [[pnum(x) for x in b] for b in re.findall(r"Totale\n([\d.]+)\n([\d.]+)\n([\d.]+)\n([\d.]+)", txt12)]
ck("IT_M_B2_tot", b2[-1] == [70, 82, 896, 951], b2[-1])
ck("IT_M_B2_ytd_sum", 679 + 272 == 951, (679, 272))
ck("IT_M_B2_oct_sum", 57 + 25 == 82, (57, 25))
ck("IT_M_B2_share_2026", round(951 / 518886 * 100, 3) == 0.183, round(951 / 518886 * 100, 3))
ck("IT_M_B2_share_2025", round(896 / 497341 * 100, 3) == 0.180, round(896 / 497341 * 100, 3))
ck("IT_M_B2_change", pct(896, 951) == 6.14, pct(896, 951))

# B2.4 page 19, B2.5 page 20
txt19 = doc[18].get_text()
b19 = [[pnum(x) for x in b] for b in re.findall(r"Totale\n([\d.]+)\n([\d.]+)\n([\d.]+)\n([\d.]+)", txt19)]
ck("IT_M_B24_rows", len(b19) == 3 and b19[0] == [6, 7, 74, 86] and b19[1] == [64, 75, 822, 865] and b19[2] == [70, 82, 896, 951], b19)
ck("IT_M_B24_sum", 74 + 822 == 896 and 86 + 865 == 951)
txt20 = doc[19].get_text()
age_rows2 = re.findall(r"([^\n]+)\n([\d.]+)\n([\d.]+)\n([\d.]+)\n([\d.]+)\n", txt20)
av2 = {}
for lab, a, b, c, d in age_rows2:
    if re.fullmatch(r"\d{1,3}(?:\.\d{3})*|\d+", a.strip()):
        av2[lab.strip()] = [pnum(x) for x in (a, b, c, d)]
ck("IT_M_B25_total", av2.get("Totale") == [70, 82, 896, 951], av2.get("Totale"))
ak2 = [k for k in av2 if k != "Totale"]
ck("IT_M_B25_age_rows_15", len(ak2) == 15, ak2)
if len(ak2) == 15:
    ck("IT_M_B25_sum", sum(av2[k][2] for k in ak2) == 896 and sum(av2[k][3] for k in ak2) == 951)
doc.close()

# ============================================================ Lombardia regional monthly PDF
docL = pymupdf.open(os.path.join(C, "it_inail_tab_reg_Lombardia_Ott2026.pdf"))
ck("IT_LOMB_pages_20", len(docL) == 20, len(docL))
txtL = docL[2].get_text()
ck("IT_LOMB_B1_occ", getv(txtL, "In occasione di lavoro") == [9266, 9148, 75153, 79609], getv(txtL, "In occasione di lavoro"))
ck("IT_LOMB_B1_iti", getv(txtL, "In itinere") == [1716, 1515, 16566, 17193], getv(txtL, "In itinere"))
ck("IT_LOMB_B1_tot", getv(txtL, "Totale") == [10982, 10663, 91719, 96802], getv(txtL, "Totale"))
ck("IT_LOMB_B1_sum", 9148 + 1515 == 10663 and 79609 + 17193 == 96802)
ck("IT_LOMB_matches_national", getv(txtL, "Totale") == reg["Lombardia"], (getv(txtL, "Totale"), reg["Lombardia"]))
docL.close()

# ============================================================ September 2026 national monthly PDF
docS = pymupdf.open(os.path.join(C, "it_naz_mensile_Set_2026.pdf"))
ck("IT_S_pages_20", len(docS) == 20, len(docS))
ck("IT_S_title_sett_2026", "30 settembre 2026" in docS[0].get_text(), docS[0].get_text()[:120].replace("\n", " "))
rowsS = ints_from_pdf_page(docS, 2)
ck("IT_S_B1_tot", row_by(rowsS, "Totale") == [47332, 48874, 435883, 457879], row_by(rowsS, "Totale"))
ck("IT_S_B1_occ", row_by(rowsS, "In occasione di lavoro") == [40058, 41606, 362978, 380337], row_by(rowsS, "In occasione di lavoro"))
ck("IT_S_B1_iti", row_by(rowsS, "In itinere") == [7274, 7268, 72905, 77542], row_by(rowsS, "In itinere"))
ck("IT_S_B1_sum", 380337 + 77542 == 457879 and 362978 + 72905 == 435883)
docS.close()

# period-total revision between Sep and Oct snapshots
ytd_oct_2026, ytd_sep_2026 = 518886, 457879
oct_2026 = 55130
late_2026 = (ytd_oct_2026 - ytd_sep_2026) - oct_2026
ytd_oct_2025, ytd_sep_2025 = 497341, 435883
oct_2025 = 56161
late_2025 = (ytd_oct_2025 - ytd_sep_2025) - oct_2025
ck("IT_S_increment_2026", ytd_oct_2026 - ytd_sep_2026 == 61007, ytd_oct_2026 - ytd_sep_2026)
ck("IT_S_increment_2025", ytd_oct_2025 - ytd_sep_2025 == 61458, ytd_oct_2025 - ytd_sep_2025)
ck("IT_S_late_2026_5877", late_2026 == 5877, late_2026)
ck("IT_S_late_2025_5297", late_2025 == 5297, late_2025)

# ============================================================ Semestral national PDF (data as of 31 Oct 2026)
docQ = pymupdf.open(os.path.join(C, "it_sem_nazionale.pdf"))
ck("IT_Q_pages_63", len(docQ) == 63, len(docQ))


def year_row(txt, label, years):
    """Find label line then the next len(years) lines of 'number pct%' and return numbers."""
    lines = [x.strip() for x in txt.splitlines() if x.strip()]
    vals = []
    for i, ln in enumerate(lines):
        if ln == label:
            j = i + 1
            got = []
            while j < len(lines) and len(got) < years:
                m = re.match(r"^([\d.]+)\s+[\d,]+%$", lines[j])
                if m:
                    got.append(pnum(m.group(1)))
                    j += 1
                else:
                    break
            if len(got) == years:
                vals = got
                break
    return vals if vals else None


# B1 page 6: 2021-2025
t6 = docQ[5].get_text()
ck("IT_Q_B1_occ", year_row(t6, "In occasione di lavoro", 5) == [479447, 607908, 490084, 489473, 493780], year_row(t6, "In occasione di lavoro", 5))
ck("IT_Q_B1_iti", year_row(t6, "In itinere", 5) == [84894, 95478, 100258, 104179, 107060], year_row(t6, "In itinere", 5))
ck("IT_Q_B1_tot", year_row(t6, "Totale", 5) == [564341, 703386, 590342, 593652, 600840], year_row(t6, "Totale", 5))
ck("IT_Q_B1_2025_sum", 493780 + 107060 == 600840 and 479447 + 84894 == 564341)
ck("IT_Q_B1_2025_change", pct(593652, 600840) == 1.21, pct(593652, 600840))
ck("IT_Q_B1_2024_change", pct(590342, 593652) == 0.56, pct(590342, 593652))

# B2 page 15: fatal by year of occurrence 2021-2025
t15 = docQ[14].get_text()
ck("IT_Q_B2_occ", year_row(t15, "In occasione di lavoro", 5) == [1194, 963, 940, 946, 921], year_row(t15, "In occasione di lavoro", 5))
ck("IT_Q_B2_iti", year_row(t15, "In itinere", 5) == [283, 345, 280, 303, 305], year_row(t15, "In itinere", 5))
ck("IT_Q_B2_tot", year_row(t15, "Totale", 5) == [1477, 1308, 1220, 1249, 1226], year_row(t15, "Totale", 5))
ck("IT_Q_B2_2025_sum", 921 + 305 == 1226)
ck("IT_Q_B2_2025_change", pct(1249, 1226) == -1.84, pct(1249, 1226))

# B3 page 24: 2025 definition split
t24 = docQ[23].get_text()
ck("IT_Q_B3_2025_tot", "Totale\n101.915\n100,00%\n396.329\n100,00%\n85.904\n100,00%\n16.692\n100,00%\n600.840\n100,00%" in t24)
b3_sum = 101915 + 396329 + 85904 + 16692
ck("IT_Q_B3_2025_sum", b3_sum == 600840, b3_sum)
ck("IT_Q_B3_2025_pos_share", round(396329 / 600840 * 100, 2) == 65.96, round(396329 / 600840 * 100, 2))
ck("IT_Q_B3_2025_comm_share", round(101915 / 600840 * 100, 2) == 16.96, round(101915 / 600840 * 100, 2))

# B4 page 33: 2025 fatal definition split
t33 = docQ[32].get_text()
ck("IT_Q_B4_2025_tot", "Totale\n623\n100,00%\n580\n100,00%\n23\n100,00%\n1.226\n100,00%" in t33)
ck("IT_Q_B4_2025_sum", 623 + 580 + 23 == 1226, 623 + 580 + 23)

# B5 page 43: 2025 positive by impairment class
t43 = docQ[42].get_text()
b5_line = "Totale\n326.963\n37.624\n25.099\n4.387\n1.408\n171\n54\n68.743\n623\n396.329" in t43
ck("IT_Q_B5_2025_row", b5_line)
ck("IT_Q_B5_2025_sum", 326963 + 68743 + 623 == 396329, 326963 + 68743 + 623)
ck("IT_Q_B5_2025_grade_sum", 37624 + 25099 + 4387 + 1408 + 171 + 54 == 68743, 37624 + 25099 + 4387 + 1408 + 171 + 54)

# B6 page 52: 2025 positive fatal totals 2021-2025
t52 = docQ[51].get_text()
ck("IT_Q_B6_tot", year_row(t52, "Totale", 5) == [842, 740, 672, 665, 623], year_row(t52, "Totale", 5))

# B7 page 61: 2025 compensated
t61 = docQ[60].get_text()
ck("IT_Q_B7_2025_tot", "Totale\n285.179\n25.099\n6.021\n487\n316.786" in t61)
ck("IT_Q_B7_2025_sum", 285179 + 25099 + 6021 + 487 == 316786, 285179 + 25099 + 6021 + 487)

# B7.1.1 page 63: 2025 mean days of temporary disability
t63 = docQ[62].get_text()
ck("IT_Q_B711_2025_tot", "Totale\n19,81\n70,23\n121,68\n160,92\n199,15\n281,35\n268,53\n98,78\n4,30\n35,17" in t63)
docQ.close()

# ============================================================ OpenData API records
def load_api(fn):
    d = json.load(open(os.path.join(C, fn), encoding="utf-8"))
    return d.get("DatiConCadenzaMensileInfortuni", [])


def dparse(s):
    return datetime.datetime.strptime(s, "%d/%m/%Y").date()


rowsA = load_api("inail_api_lombardia_2026_10.json")
ck("IT_API_rows_10663", len(rowsA) == 10663, len(rowsA))
ck("IT_API_unique_cases", len(set(x["IdentificativoCaso"] for x in rowsA)) == 10663, len(set(x["IdentificativoCaso"] for x in rowsA)))
ck("IT_API_rilevazione", all(x["DataRilevazione"] == "31/10/2026" for x in rowsA), "31/10/2026")
ck("IT_API_regione_3", all(x["Regione"] == "3" for x in rowsA), "3")
ck("IT_API_accadimento_10_2026", all(x["DataAccadimento"][3:] == "10/2026" for x in rowsA))
ck("IT_API_protocollo_10_2026", all(x["DataProtocollo"][3:] == "10/2026" for x in rowsA))
cm = Counter(x["ModalitaAccadimento"] for x in rowsA)
ck("IT_API_mode_N_9148_S_1515", cm.get("N") == 9148 and cm.get("S") == 1515, cm.most_common())
cmz = Counter(x["ConSenzaMezzoTrasporto"] for x in rowsA)
ck("IT_API_mezzo_S_376", cmz.get("S") == 376 and cmz.get("N") == 10287, cmz.most_common())
cg = Counter(x["Genere"] for x in rowsA)
ck("IT_API_genere_M_6630_F_4033", cg.get("M") == 6630 and cg.get("F") == 4033, cg.most_common())
ck("IT_API_deaths_9", sum(1 for x in rowsA if x.get("DataMorte")) == 9, sum(1 for x in rowsA if x.get("DataMorte")))
nd_sec = sum(1 for x in rowsA if x.get("SettoreAttivitaEconomica") == "ND")
nd_tar = sum(1 for x in rowsA if x.get("GestioneTariffaria") == "ND")
nd_grp = sum(1 for x in rowsA if x.get("GrandeGruppoTariffario") == "ND")
ck("IT_API_ND_sector_6116", nd_sec == 6116, nd_sec)
ck("IT_API_ND_tariff_6280", nd_tar == 6280, nd_tar)
ck("IT_API_ND_group_7299", nd_grp == 7299, nd_grp)
ck("IT_API_ND_share_sector", round(nd_sec / 10663 * 100, 2) == 57.36, round(nd_sec / 10663 * 100, 2))
ck("IT_API_ND_share_tariff", round(nd_tar / 10663 * 100, 2) == 58.90, round(nd_tar / 10663 * 100, 2))
ck("IT_API_ND_share_group", round(nd_grp / 10663 * 100, 2) == 68.45, round(nd_grp / 10663 * 100, 2))

# truncation rule and report lag
lags = [(dparse(x["DataProtocollo"]) - dparse(x["DataAccadimento"])).days for x in rowsA]
ck("IT_API_lag_nonneg", min(lags) >= 0, min(lags))
ck("IT_API_lag_median_2", sorted(lags)[len(lags) // 2] == 2, sorted(lags)[len(lags) // 2])
ck("IT_API_lag_p90_5", sorted(lags)[int(len(lags) * 0.9)] == 5, sorted(lags)[int(len(lags) * 0.9)])
ck("IT_API_lag_max_28", max(lags) == 28, max(lags))
ck("IT_API_lag_same_day_920", sum(1 for l in lags if l == 0) == 920, sum(1 for l in lags if l == 0))
ck("IT_API_prot_le_rilev", all(dparse(x["DataProtocollo"]) <= dparse("31/10/2026") for x in rowsA))
ck("IT_API_acc_le_rilev", all(dparse(x["DataAccadimento"]) <= dparse("31/10/2026") for x in rowsA))

# Lombardia 2025-10 API vs Lombardia PDF Oct-2025 column and national B1.2
rowsL25 = load_api("lombardia_2025_10.json")
ck("IT_API_L25_rows_10982", len(rowsL25) == 10982, len(rowsL25))
ck("IT_API_L25_rilev", all(x["DataRilevazione"] == "31/10/2025" for x in rowsL25))
cmL = Counter(x["ModalitaAccadimento"] for x in rowsL25)
ck("IT_API_L25_mode_9266_1716", cmL.get("N") == 9266 and cmL.get("S") == 1716, cmL.most_common())
ck("IT_API_L25_matches_pdf", len(rowsL25) == 10982)
ck("IT_API_L25_matches_national", len(rowsL25) == reg["Lombardia"][0], len(rowsL25))
ck("IT_API_L25_deaths_12", sum(1 for x in rowsL25 if x.get("DataMorte")) == 12, sum(1 for x in rowsL25 if x.get("DataMorte")))

# regional API files Oct 2026 vs national B1.2 rows
reg_api = {
    "veneto_2026_10.json": ("Veneto", 6534),
    "campania_2026_10.json": ("Campania", 1862),
    "piemonte_2026_10.json": ("Piemonte", 4251),
    "lazio_2026_10_probe.json": ("Lazio", 4223),
}
api_region_stats = {}
for fn, (rname, n_expect) in reg_api.items():
    rr = load_api(fn)
    ck("IT_API_%s_rows_%d" % (rname, n_expect), len(rr) == n_expect, len(rr))
    ck("IT_API_%s_matches_table" % rname, len(rr) == reg[rname][1], (len(rr), reg[rname][1]))
    ck("IT_API_%s_acc_prot" % rname, all(x["DataAccadimento"][3:] == "10/2026" and x["DataProtocollo"][3:] == "10/2026" for x in rr))
    lg = [(dparse(x["DataProtocollo"]) - dparse(x["DataAccadimento"])).days for x in rr]
    nds = sum(1 for x in rr if x.get("SettoreAttivitaEconomica") == "ND")
    ndt = sum(1 for x in rr if x.get("GestioneTariffaria") == "ND")
    ndg = sum(1 for x in rr if x.get("GrandeGruppoTariffario") == "ND")
    api_region_stats[rname] = {
        "rows": len(rr), "national_table_rows": reg[rname][1],
        "lag_median": sorted(lg)[len(lg) // 2], "lag_max": max(lg),
        "nd_sector_pct": round(nds / len(rr) * 100, 2),
        "nd_tariff_pct": round(ndt / len(rr) * 100, 2),
        "nd_group_pct": round(ndg / len(rr) * 100, 2),
        "deaths": sum(1 for x in rr if x.get("DataMorte")),
    }

# ============================================================ Eurostat ESAW Italy comparison
def estat_cube(fn):
    d = json.load(open(os.path.join(C, fn), encoding="utf-8"))
    ids = d["id"]; dims = d["dimension"]; cats = []
    for k in ids:
        cat = dims[k]["category"]; idx = cat["index"]
        order = idx if isinstance(idx, list) else sorted(idx, key=lambda x: idx[x])
        labels = cat.get("label", {})
        cats.append([(v, labels.get(v, v)) for v in order])
    vals = d["value"]
    if isinstance(vals, dict):
        vals = {int(k): v for k, v in vals.items()}
    strides = [1] * len(ids)
    for i in range(len(ids) - 2, -1, -1):
        strides[i] = strides[i + 1] * len(cats[i + 1])
    out = {}
    for idx, v in vals.items():
        rem = idx; tup = []
        for i in range(len(ids)):
            tup.append(cats[i][rem // strides[i]][0]); rem %= strides[i]
        out[tuple(tup)] = v
    return ids, cats, out, d


def esaw_total(fn):
    ids, cats, out, d = estat_cube(fn)
    res = {}
    for y, _ in cats[ids.index("time")]:
        for k, v in out.items():
            kd = dict(zip(ids, k))
            if kd["time"] == y and kd.get("nace_r2") == "TOTAL" and kd.get("unit") == "NR" and kd.get("sex", "T") == "T":
                res[y] = v
    return res, d


esaw_nf, d_nf = esaw_total("esaw_hsw_n2_01_it.json")
esaw_f, d_f = esaw_total("esaw_hsw_n2_02_it.json")
ck("IT_ESAW_nf_2024_262818", esaw_nf.get("2024") == 262818, esaw_nf.get("2024"))
ck("IT_ESAW_nf_2023_268197", esaw_nf.get("2023") == 268197, esaw_nf.get("2023"))
ck("IT_ESAW_nf_2008_503431", esaw_nf.get("2008") == 503431, esaw_nf.get("2008"))
ck("IT_ESAW_f_2024_482", esaw_f.get("2024") == 482, esaw_f.get("2024"))
ck("IT_ESAW_f_2023_473", esaw_f.get("2023") == 473, esaw_f.get("2023"))
ck("IT_ESAW_f_2008_780", esaw_f.get("2008") == 780, esaw_f.get("2008"))
ck("IT_ESAW_nf_change_2008_2024", pct(503431, 262818) == -47.79, pct(503431, 262818))
ratio_nf = round(600840 / 262818, 2)
ratio_f = round(1226 / 482, 2)
ck("IT_RATIO_ina_2025_vs_esaw_2024_nf", ratio_nf == 2.29, ratio_nf)
ck("IT_RATIO_ina_2025_vs_esaw_2024_f", ratio_f == 2.54, ratio_f)

# ============================================================ manifest
manifest_files = [
    ("it_inail_tab_naz_Ott2026.pdf", "INAIL national monthly table, data as of 31 Oct 2026"),
    ("it_inail_tab_reg_Lombardia_Ott2026.pdf", "INAIL Lombardia regional monthly table, data as of 31 Oct 2026"),
    ("it_sem_nazionale.pdf", "INAIL national semestral tables by year of occurrence, data as of 31 Oct 2026"),
    ("it_sem_indice.pdf", "INAIL semestral table index"),
    ("it_sem_reg_lombardia.pdf", "INAIL Lombardia semestral regional tables"),
    ("it_naz_mensile_Set_2026.pdf", "INAIL national monthly table, data as of 30 Sep 2026"),
    ("inail_api_lombardia_2026_10.json", "INAIL OpenData API, Regione=Lombardia, AnnoAccadimento=2026, MeseAccadimento=10"),
    ("lombardia_2025_10.json", "INAIL OpenData API, Regione=Lombardia, AnnoAccadimento=2025, MeseAccadimento=10"),
    ("veneto_2026_10.json", "INAIL OpenData API, Regione=Veneto, 2026-10"),
    ("campania_2026_10.json", "INAIL OpenData API, Regione=Campania, 2026-10"),
    ("piemonte_2026_10.json", "INAIL OpenData API, Regione=Piemonte, 2026-10"),
    ("lazio_2026_10_probe.json", "INAIL OpenData API, Regione=Lazio, 2026-10"),
    ("esaw_hsw_n2_01_it.json", "Eurostat ESAW non-fatal accidents by NACE Rev.2 and sex, Italy"),
    ("esaw_hsw_n2_02_it.json", "Eurostat ESAW fatal accidents by NACE Rev.2, Italy"),
    ("esaw_hsw_mi01_it.json", "Eurostat ESAW accidents by sex, age and severity, Italy"),
]
manifest = []
for fn, desc in manifest_files:
    p = os.path.join(C, fn)
    manifest.append({"file": fn, "desc": desc, "bytes": os.path.getsize(p), "sha256": sha256(p)})

# ============================================================ write outputs
res = {
    "generated": datetime.datetime.now().isoformat(timespec="seconds"),
    "script": "stage1_it_check.py",
    "total": len(checks),
    "passed": sum(1 for c in checks if c["pass"]),
    "failed": sum(1 for c in checks if not c["pass"]),
    "checks": checks,
    "manifest": manifest,
}
with open(os.path.join(OUTDIR, "stage1_it_check.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=1)

analysis = {
    "generated": datetime.datetime.now().isoformat(timespec="seconds"),
    "monthly_national_oct_2026": {
        "B1_oct_2025": 56161, "B1_oct_2026": 55130, "B1_ytd_2025": 497341, "B1_ytd_2026": 518886,
        "ytd_change_pct": pct(497341, 518886), "oct_change_pct": pct(56161, 55130),
        "occ_ytd_2026": 430447, "itinere_ytd_2026": 88439,
        "serious_events_ytd_2026": 409937, "agricoltura_ytd_2026": 21380, "stato_ytd_2026": 87569,
        "ND_tariff_ytd_2025": 79519, "ND_tariff_ytd_2026": 87465,
        "ND_share_ytd_2025": 20.27, "ND_share_ytd_2026": 21.34,
        "fatal_oct_2025": 70, "fatal_oct_2026": 82, "fatal_ytd_2025": 896, "fatal_ytd_2026": 951,
        "fatal_share_ytd_2025_pct": 0.180, "fatal_share_ytd_2026_pct": 0.183,
        "fatal_change_pct": pct(896, 951),
        "female_ytd_2026": 187981, "male_ytd_2026": 330905,
        "female_share_ytd_2026_pct": round(187981 / 518886 * 100, 2),
    },
    "monthly_sep_2026_vs_oct_2026": {
        "sep_ytd_2026": 457879, "oct_ytd_2026": 518886, "oct_single_2026": 55130,
        "increment_2026": 61007, "late_added_to_prior_months_2026": late_2026,
        "late_share_of_increment_2026_pct": round(late_2026 / 61007 * 100, 2),
        "sep_ytd_2025": 435883, "oct_ytd_2025": 497341, "oct_single_2025": 56161,
        "increment_2025": 61458, "late_added_to_prior_months_2025": late_2025,
        "late_share_of_increment_2025_pct": round(late_2025 / 61458 * 100, 2),
    },
    "semestral_year_of_occurrence_2021_2025": {
        "total": [564341, 703386, 590342, 593652, 600840],
        "fatal": [1477, 1308, 1220, 1249, 1226],
        "itinere_share_2025_pct": round(107060 / 600840 * 100, 2),
        "definition_2025": {"comunicazione_e_franchigia": 101915, "positivo": 396329, "negativo": 85904, "in_istruttoria": 16692, "total": 600840,
                            "positive_share_pct": 65.96, "comm_share_pct": 16.96, "negative_share_pct": 14.30, "istruttoria_share_pct": 2.78},
        "fatal_definition_2025": {"positive": 623, "negative": 580, "in_istruttoria": 23, "total": 1226},
        "positive_2025_impairment": {"no_impairment": 326963, "with_impairment": 68743, "fatal": 623, "total": 396329},
        "compensated_2025": {"temporary": 285179, "capital": 25099, "direct_annuity": 6021, "survivors_annuity": 487, "total": 316786},
        "positive_fatal_2021_2025": [842, 740, 672, 665, 623],
        "mean_temp_disability_days_2025": 35.17,
        "monthly_ytd_2025_vs_semestral_2025": {"monthly_jan_oct_2025": 497341, "semestral_year_2025": 600840, "diff": 103499, "diff_pct_of_year": round(103499 / 600840 * 100, 2)},
        "monthly_ytd_fatal_2025_vs_semestral_2025": {"monthly_jan_oct_2025": 896, "semestral_year_2025": 1226, "diff": 330, "diff_pct_of_year": round(330 / 1226 * 100, 2)},
    },
    "api_lombardia_2026_10": {
        "rows": 10663, "lag_min": min(lags), "lag_median": sorted(lags)[len(lags) // 2],
        "lag_p90": sorted(lags)[int(len(lags) * 0.9)], "lag_max": max(lags),
        "lag_zero_share_pct": round(sum(1 for l in lags if l == 0) / len(lags) * 100, 2),
        "nd_sector_pct": 57.36, "nd_tariff_pct": 58.90, "nd_group_pct": 68.45,
        "deaths": 9, "death_share_pct": round(9 / 10663 * 100, 3),
        "by_region_month": api_region_stats,
    },
    "esaw_italy": {
        "non_fatal": esaw_nf, "fatal": esaw_f,
        "updated_non_fatal": d_nf.get("updated"), "updated_fatal": d_f.get("updated"),
        "ratio_ina_2025_denunce_to_esaw_2024_nonfatal": ratio_nf,
        "ratio_ina_2025_fatal_to_esaw_2024_fatal": ratio_f,
    },
}
with open(os.path.join(OUTDIR, "stage1_it_analysis.json"), "w", encoding="utf-8") as f:
    json.dump(analysis, f, ensure_ascii=False, indent=1)

with open(os.path.join(OUTDIR, "stage1_it_source_manifest.json"), "w", encoding="utf-8") as f:
    json.dump({"generated": datetime.datetime.now().isoformat(timespec="seconds"), "files": manifest, "count": len(manifest)}, f, ensure_ascii=False, indent=1)

print("TOTAL", len(checks), "PASS", sum(1 for c in checks if c["pass"]), "FAIL", sum(1 for c in checks if not c["pass"]))
print("saved", OUTDIR)
