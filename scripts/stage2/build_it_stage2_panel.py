# -*- coding: utf-8 -*-
"""Stage-2 panel builder for the Italy INAIL monthly work-accident reporting measurement audit.

Offline script: reads the 15 frozen stage-1 caches and the 20 regional CSV ZIPs
from stage 2, writes 7 derived CSV panels, stage2_it_results.json and
stage2_it_check.json into 论文流水线/阶段2-B-意大利INAIL月度申报测量审计/.
ASCII source file.
"""
import os, re, io, csv, json, time, zipfile, hashlib, datetime, collections

import pymupdf

BASE = os.path.dirname(os.path.abspath(__file__))
S1C = os.path.abspath(os.path.join(BASE, "..", "stage1", "_cache"))
ZIPS = os.path.join(BASE, "_cache_zip")
OUT = os.path.abspath(os.path.join(BASE, "..", "..", "..", "阶段2-B-意大利INAIL月度申报测量审计"))
os.makedirs(OUT, exist_ok=True)

checks = []


def ck(cid, cond, detail=""):
    checks.append({"id": cid, "pass": bool(cond), "detail": str(detail)[:400]})
    if not cond:
        print("FAIL:", cid, str(detail)[:200])


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()


def pct(a, b):
    return round((b - a) / a * 100.0, 2)


def share(num, den):
    return round(num / den * 100.0, 2) if den else None


def pnum(s):
    return int(s.replace(".", ""))


def parse_rows(page):
    """Parse (label, [4 numbers]) rows from an INAIL monthly table page."""
    lines = [x.strip() for x in page.get_text().splitlines() if x.strip()]
    rows = []
    label = []
    nums = []
    for ln in lines:
        if re.fullmatch(r"\d{1,3}(?:\.\d{3})*|\d+", ln):
            nums.append(pnum(ln))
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


def getv(txt, label):
    m = re.search(re.escape(label) + r"\n([\d.]+)\n([\d.]+)\n([\d.]+)\n([\d.]+)", txt)
    return [pnum(x) for x in m.groups()] if m else None


def split_blocks(rows):
    """Split 7-row modality blocks (6 leaves + Totale) plus optional grand Totale."""
    blocks = []
    cur = []
    grand = None
    for lab, nums in rows:
        if not cur and lab.strip() == "Totale":
            grand = nums
            continue
        cur.append((lab, nums))
        if lab.strip() == "Totale":
            if len(cur) == 7:
                blocks.append(cur)
                cur = []
            else:
                cur = []
    return blocks, grand


def check_modality(tid, rows, expected=None):
    blocks, grand = split_blocks(rows)
    ck("M_%s_blocks_ge1" % tid, len(blocks) >= 1, len(blocks))
    for bi, b in enumerate(blocks):
        for ci in range(4):
            ck("M_%s_b%d_c%d_occ" % (tid, bi + 1, ci), b[0][1][ci] == b[1][1][ci] + b[2][1][ci], b[0][1])
            ck("M_%s_b%d_c%d_iti" % (tid, bi + 1, ci), b[3][1][ci] == b[4][1][ci] + b[5][1][ci], b[3][1])
            ck("M_%s_b%d_c%d_tot" % (tid, bi + 1, ci), b[6][1][ci] == b[0][1][ci] + b[3][1][ci], b[6][1])
    if grand is not None:
        for ci in range(4):
            s = sum(b[6][1][ci] for b in blocks)
            ck("M_%s_grandsum_c%d" % (tid, ci), s == grand[ci], (s, grand[ci]))
        total = grand
    else:
        total = blocks[0][6][1]
    if expected is not None:
        ck("M_%s_total_expected" % tid, total == expected, total)
    return blocks, grand, total


# ============================================================ 0. source manifest hashes
MAN = json.load(open(os.path.join(OUT, "stage2_it_source_manifest.json"), encoding="utf-8"))
ck("SRC_manifest_count_36", len(MAN["files"]) == 36, len(MAN["files"]))
ck("SRC_manifest_stage1_15", MAN.get("count_stage1") == 15, MAN.get("count_stage1"))
ck("SRC_manifest_stage2_21", MAN.get("count_stage2") == 21, MAN.get("count_stage2"))
for item in MAN["files"]:
    p = os.path.abspath(os.path.join(OUT, item["path"]))
    ok = os.path.exists(p) and sha256(p) == item["sha256"] and os.path.getsize(p) == item["bytes"]
    ck("SRC_hash_" + item["file"], ok, item["file"])
ck("SRC_stage1_hashes_match", bool(MAN.get("stage1_hashes_all_match")), MAN.get("stage1_hashes_all_match"))

# ============================================================ 1. national monthly PDF (31 Oct 2026)
doc = pymupdf.open(os.path.join(S1C, "it_inail_tab_naz_Ott2026.pdf"))
ck("M_pages_20", len(doc) == 20, len(doc))
ck("M_title_ott_2026", "31 ottobre 2026" in doc[0].get_text(), doc[0].get_text()[:80].replace("\n", " "))
P = [parse_rows(doc[i]) for i in range(20)]
tids = []
for i in range(20):
    m = re.match(r"Tabella\s+(B[0-9.]+)", doc[i].get_text().strip().splitlines()[0])
    tids.append(m.group(1) if m else None)
expected_tids = ["B1", "B1.1", "B1.1.1", "B1.1.2", "B1.1.3", "B1.2", "B1.3", "B1.4", "B1.5",
                 "B2", "B2.1", "B2.1.1", "B2.1.2", "B2.1.3", "B2.2", "B2.3", "B2.4", "B2.5"]
ck("M_table_ids", tids[2:] == expected_tids and tids[0] is None and tids[1] is None, tids)
T1 = [56161, 55130, 497341, 518886]
T2_expected = [70, 82, 896, 951]

b1_blocks, _, _ = check_modality("B1", P[2], T1)
b11_blocks, _, _ = check_modality("B1.1", P[3], T1)
b111_blocks, _, _ = check_modality("B1.1.1", P[4], None)
# B1.1.1 grand total equals B1.1 Industria e Servizi total
b111_grand = [sum(b[6][1][ci] for b in b111_blocks) for ci in range(4)]
ck("M_B111_total_eq_B11_IS", b111_grand == b11_blocks[0][6][1], (b111_grand, b11_blocks[0][6][1]))
ck("M_B111_ND_2025_79519", b111_blocks[4][6][1][2] == 79519, b111_blocks[4][6][1])
ck("M_B111_ND_2026_87465", b111_blocks[4][6][1][3] == 87465, b111_blocks[4][6][1])
ck("M_B111_ND_share_2025_20_27", share(79519, 392395) == 20.27, share(79519, 392395))
ck("M_B111_ND_share_2026_21_34", share(87465, 409937) == 21.34, share(87465, 409937))
# B1.1.2 sector leaf sum = total; total equals B1.1 IS Occ
r6 = P[5]
tot6 = r6[-1][1]
ck("M_B112_tot_label", r6[-1][0].strip() == "Totale", r6[-1][0])
leaf6 = [nums for lab, nums in r6[:-1] if "Totale" not in lab]
ck("M_B112_leaf_rows_45", len(leaf6) == 45, len(leaf6))
for ci in range(4):
    s = sum(x[ci] for x in leaf6)
    ck("M_B112_sum_c%d" % ci, s == tot6[ci], (s, tot6[ci]))
    ck("M_B112_eq_B11_occ_c%d" % ci, tot6[ci] == b11_blocks[0][0][1][ci], (tot6[ci], b11_blocks[0][0][1][ci]))
# B1.1.3 tariff-group blocks (11 detail + Totale each), plus Non determinata + grand
def parse_group_blocks(rows):
    blocks = []
    cur = []
    left = []
    for row in rows:
        lab, nums = row
        if lab.strip() == "Totale":
            if len(cur) == 11:
                blocks.append((cur, nums))
                cur = []
            else:
                left.append(row)
        elif len(blocks) == 4:
            left.append(row)
        else:
            cur.append(row)
    return blocks, left


r7 = P[6]
gblocks7, left7 = parse_group_blocks(r7)
ck("M_B113_group_blocks_4", len(gblocks7) == 4, len(gblocks7))
for bi, (det, tot) in enumerate(gblocks7):
    for ci in range(4):
        s = sum(x[1][ci] for x in det)
        ck("M_B113_b%d_sum_c%d" % (bi + 1, ci), s == tot[ci], (s, tot[ci]))
nd7 = [x for x in left7 if x[0].strip() != "Totale"]
grand7 = [x[1] for x in left7 if x[0].strip() == "Totale"]
ck("M_B113_left_nd_1", len(nd7) == 1, len(nd7))
ck("M_B113_grand_1", len(grand7) == 1, len(grand7))
if len(nd7) == 1 and len(grand7) == 1:
    for ci in range(4):
        s = sum(b[1][ci] for b in gblocks7) + nd7[0][1][ci]
        ck("M_B113_grandsum_c%d" % ci, s == grand7[0][ci], (s, grand7[0][ci]))
        ck("M_B113_eq_B112_c%d" % ci, grand7[0][ci] == tot6[ci], (grand7[0][ci], tot6[ci]))

txt8 = doc[7].get_text()
reg_names = ["Nord - Ovest", "Piemonte", "Valle D'Aosta", "Lombardia", "Liguria",
             "Nord - Est", "Bolzano - Bozen", "Trento", "Veneto", "Friuli Venezia Giulia", "Emilia Romagna",
             "Centro", "Toscana", "Umbria", "Marche", "Lazio",
             "Sud", "Abruzzo", "Molise", "Campania", "Puglia", "Basilicata", "Calabria",
             "Isole", "Sicilia", "Sardegna", "Non Determinato", "Totale"]
nat_b12 = {k: getv(txt8, k) for k in reg_names}
ck("M_B12_all_rows_parsed", all(nat_b12[k] for k in reg_names), [k for k in reg_names if not nat_b12[k]])
ck("M_B12_total", nat_b12["Totale"] == T1, nat_b12["Totale"])
sub = {
    "Nord - Ovest": ["Piemonte", "Valle D'Aosta", "Lombardia", "Liguria"],
    "Nord - Est": ["Bolzano - Bozen", "Trento", "Veneto", "Friuli Venezia Giulia", "Emilia Romagna"],
    "Centro": ["Toscana", "Umbria", "Marche", "Lazio"],
    "Sud": ["Abruzzo", "Molise", "Campania", "Puglia", "Basilicata", "Calabria"],
    "Isole": ["Sicilia", "Sardegna"],
}
for macro, kids in sub.items():
    for ci in range(4):
        s = sum(nat_b12[k][ci] for k in kids)
        ck("M_B12_%s_sub_c%d" % (macro.replace(" ", "_"), ci), s == nat_b12[macro][ci], (s, nat_b12[macro][ci]))
for ci in range(4):
    s = sum(nat_b12[k][ci] for k in sub)
    ck("M_B12_macro_sum_c%d" % ci, s == T1[ci], (s, T1[ci]))
ck("M_B12_ND_zero", nat_b12["Non Determinato"] == [0, 0, 0, 0], nat_b12["Non Determinato"])
ck("M_B12_Lombardia_exp", nat_b12["Lombardia"] == [10982, 10663, 91719, 96802], nat_b12["Lombardia"])

ck("M_B13_total", P[8][-1][1] == T1, P[8][-1][1])
b14_blocks, _, _ = check_modality("B1.4", P[9], T1)
for ci in range(4):
    ck("M_B14_F_plus_M_c%d" % ci, b14_blocks[0][6][1][ci] + b14_blocks[1][6][1][ci] == T1[ci],
       (b14_blocks[0][6][1][ci], b14_blocks[1][6][1][ci]))
r11 = P[10]
ck("M_B15_rows_16", len(r11) == 16, len(r11))
ck("M_B15_total", r11[-1][1] == T1, r11[-1][1])
for ci in range(4):
    s = sum(x[1][ci] for x in r11[:-1])
    ck("M_B15_sum_c%d" % ci, s == T1[ci], (s, T1[ci]))

b2_blocks, _, _ = check_modality("B2", P[11], T2_expected)
b21_blocks, _, _ = check_modality("B2.1", P[12], T2_expected)
b211_blocks, _, _ = check_modality("B2.1.1", P[13], None)
b211_grand = [sum(b[6][1][ci] for b in b211_blocks) for ci in range(4)]
ck("M_B211_total_eq_B21_IS", b211_grand == b21_blocks[0][6][1], (b211_grand, b21_blocks[0][6][1]))
r15 = P[14]
tot15 = r15[-1][1]
leaf15 = [nums for lab, nums in r15[:-1] if "Totale" not in lab]
ck("M_B212_leaf_rows_45", len(leaf15) == 45, len(leaf15))
for ci in range(4):
    s = sum(x[ci] for x in leaf15)
    ck("M_B212_sum_c%d" % ci, s == tot15[ci], (s, tot15[ci]))
    ck("M_B212_eq_B21_occ_c%d" % ci, tot15[ci] == b21_blocks[0][0][1][ci], (tot15[ci], b21_blocks[0][0][1][ci]))
gblocks16, left16 = parse_group_blocks(P[15])
ck("M_B213_group_blocks_4", len(gblocks16) == 4, len(gblocks16))
for bi, (det, tot) in enumerate(gblocks16):
    for ci in range(4):
        s = sum(x[1][ci] for x in det)
        ck("M_B213_b%d_sum_c%d" % (bi + 1, ci), s == tot[ci], (s, tot[ci]))
nd16 = [x for x in left16 if x[0].strip() != "Totale"]
grand16 = [x[1] for x in left16 if x[0].strip() == "Totale"]
ck("M_B213_left_nd_1", len(nd16) == 1, len(nd16))
ck("M_B213_grand_1", len(grand16) == 1, len(grand16))
if len(nd16) == 1 and len(grand16) == 1:
    for ci in range(4):
        s = sum(b[1][ci] for b in gblocks16) + nd16[0][1][ci]
        ck("M_B213_grandsum_c%d" % ci, s == grand16[0][ci], (s, grand16[0][ci]))
        ck("M_B213_eq_B212_c%d" % ci, grand16[0][ci] == tot15[ci], (grand16[0][ci], tot15[ci]))

txt17 = doc[16].get_text()
nat_b22 = {k: getv(txt17, k) for k in reg_names}
ck("M_B22_all_rows_parsed", all(nat_b22[k] for k in reg_names), [k for k in reg_names if not nat_b22[k]])
ck("M_B22_total", nat_b22["Totale"] == T2_expected, nat_b22["Totale"])
for macro, kids in sub.items():
    for ci in range(4):
        s = sum(nat_b22[k][ci] for k in kids)
        ck("M_B22_%s_sub_c%d" % (macro.replace(" ", "_"), ci), s == nat_b22[macro][ci], (s, nat_b22[macro][ci]))
for ci in range(4):
    s = sum(nat_b22[k][ci] for k in sub)
    ck("M_B22_macro_sum_c%d" % ci, s == T2_expected[ci], (s, T2_expected[ci]))
ck("M_B22_ND_zero", nat_b22["Non Determinato"] == [0, 0, 0, 0], nat_b22["Non Determinato"])
ck("M_B23_total", P[17][-1][1] == T2_expected, P[17][-1][1])
b24_blocks, _, _ = check_modality("B2.4", P[18], T2_expected)
for ci in range(4):
    ck("M_B24_F_plus_M_c%d" % ci, b24_blocks[0][6][1][ci] + b24_blocks[1][6][1][ci] == T2_expected[ci],
       (b24_blocks[0][6][1][ci], b24_blocks[1][6][1][ci]))
r20 = P[19]
ck("M_B25_rows_16", len(r20) == 16, len(r20))
ck("M_B25_total", r20[-1][1] == T2_expected, r20[-1][1])
for ci in range(4):
    s = sum(x[1][ci] for x in r20[:-1])
    ck("M_B25_sum_c%d" % ci, s == T2_expected[ci], (s, T2_expected[ci]))
doc.close()

# ============================================================ 2. September 2026 national monthly PDF
docS = pymupdf.open(os.path.join(S1C, "it_naz_mensile_Set_2026.pdf"))
ck("S_pages_20", len(docS) == 20, len(docS))
ck("S_title_sett_2026", "30 settembre 2026" in docS[0].get_text(), docS[0].get_text()[:80].replace("\n", " "))
srows = parse_rows(docS[2])
sblocks, _, stotal = check_modality("S_B1", srows, [47332, 48874, 435883, 457879])
s_occ = sblocks[0][0][1]
s_iti = sblocks[0][3][1]
ck("S_B1_occ_exp", s_occ == [40058, 41606, 362978, 380337], s_occ)
ck("S_B1_iti_exp", s_iti == [7274, 7268, 72905, 77542], s_iti)
docS.close()

# ============================================================ 3. Lombardia regional monthly PDF
docL = pymupdf.open(os.path.join(S1C, "it_inail_tab_reg_Lombardia_Ott2026.pdf"))
ck("L_pages_20", len(docL) == 20, len(docL))
lrows = parse_rows(docL[2])
lblocks, _, ltotal = check_modality("L_B1", lrows, [10982, 10663, 91719, 96802])
ck("L_B1_eq_national_B12", ltotal == nat_b12["Lombardia"], (ltotal, nat_b12["Lombardia"]))
l11rows = parse_rows(docL[3])
l11blocks, _, l11total = check_modality("L_B11", l11rows, None)
ck("L_B11_total_eq_B1", l11total == [10982, 10663, 91719, 96802], l11total)
docL.close()

# ============================================================ 4. Semestral national PDF
docQ = pymupdf.open(os.path.join(S1C, "it_sem_nazionale.pdf"))
ck("Q_pages_63", len(docQ) == 63, len(docQ))


def year_row(txt, label, years, start=0):
    lines = [x.strip() for x in txt.splitlines() if x.strip()]
    for i in range(start, len(lines)):
        ln = lines[i]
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
                return got
    return None


YEARS = ["2021", "2022", "2023", "2024", "2025"]
t6 = docQ[5].get_text()
q_b1_occ = year_row(t6, "In occasione di lavoro", 5)
q_b1_iti = year_row(t6, "In itinere", 5)
q_b1_tot = year_row(t6, "Totale", 5)
ck("Q_B1_occ", q_b1_occ == [479447, 607908, 490084, 489473, 493780], q_b1_occ)
ck("Q_B1_iti", q_b1_iti == [84894, 95478, 100258, 104179, 107060], q_b1_iti)
ck("Q_B1_tot", q_b1_tot == [564341, 703386, 590342, 593652, 600840], q_b1_tot)
for i in range(5):
    ck("Q_B1_sum_y%d" % (i + 1), q_b1_occ[i] + q_b1_iti[i] == q_b1_tot[i], (q_b1_occ[i], q_b1_iti[i], q_b1_tot[i]))
t15 = docQ[14].get_text()
q_b2_occ = year_row(t15, "In occasione di lavoro", 5)
q_b2_iti = year_row(t15, "In itinere", 5)
q_b2_tot = year_row(t15, "Totale", 5)
ck("Q_B2_occ", q_b2_occ == [1194, 963, 940, 946, 921], q_b2_occ)
ck("Q_B2_iti", q_b2_iti == [283, 345, 280, 303, 305], q_b2_iti)
ck("Q_B2_tot", q_b2_tot == [1477, 1308, 1220, 1249, 1226], q_b2_tot)
for i in range(5):
    ck("Q_B2_sum_y%d" % (i + 1), q_b2_occ[i] + q_b2_iti[i] == q_b2_tot[i], (q_b2_occ[i], q_b2_iti[i], q_b2_tot[i]))
ck("Q_B1_2025_change", pct(593652, 600840) == 1.21, pct(593652, 600840))
ck("Q_B2_2025_change", pct(1249, 1226) == -1.84, pct(1249, 1226))

t24 = docQ[23].get_text()
m3 = re.search(r"Totale\n([\d.]+)\n100,00%\n([\d.]+)\n100,00%\n([\d.]+)\n100,00%\n([\d.]+)\n100,00%\n([\d.]+)\n100,00%", t24)
ck("Q_B3_parsed", bool(m3), None)
b3_vals = [pnum(x) for x in m3.groups()] if m3 else []
b3 = dict(zip(["comunicazione_e_franchigia", "positivo", "negativo", "in_istruttoria", "totale"], b3_vals))
ck("Q_B3_2025_vals", b3_vals == [101915, 396329, 85904, 16692, 600840], b3_vals)
ck("Q_B3_sum", sum(b3_vals[:4]) == b3_vals[4], sum(b3_vals[:4]))
ck("Q_B3_pos_share", share(396329, 600840) == 65.96, share(396329, 600840))
ck("Q_B3_comm_share", share(101915, 600840) == 16.96, share(101915, 600840))
ck("Q_B3_neg_share", share(85904, 600840) == 14.30, share(85904, 600840))
ck("Q_B3_istr_share", share(16692, 600840) == 2.78, share(16692, 600840))

t33 = docQ[32].get_text()
m4 = re.search(r"Totale\n([\d.]+)\n100,00%\n([\d.]+)\n100,00%\n([\d.]+)\n100,00%\n([\d.]+)\n100,00%", t33)
ck("Q_B4_parsed", bool(m4), None)
b4_vals = [pnum(x) for x in m4.groups()] if m4 else []
b4 = dict(zip(["positivo", "negativo", "in_istruttoria", "totale"], b4_vals))
ck("Q_B4_2025_vals", b4_vals == [623, 580, 23, 1226], b4_vals)
ck("Q_B4_sum", sum(b4_vals[:3]) == b4_vals[3], sum(b4_vals[:3]))


def first_totale_block(page, n):
    lines = [x.strip() for x in page.get_text().splitlines() if x.strip()]
    for i, ln in enumerate(lines):
        if ln == "Totale" and i + n < len(lines):
            got = []
            ok = True
            for j in range(1, n + 1):
                s = lines[i + j].replace(".", "").replace(",", ".")
                if s == "-":
                    got.append(None)
                elif re.fullmatch(r"\d+(?:\.\d+)?", s):
                    got.append(float(s) if ("." in s) else int(s))
                else:
                    ok = False
                    break
            if ok and len(got) == n:
                return got
    return None


b5_vals = first_totale_block(docQ[42], 10)
ck("Q_B5_parsed", bool(b5_vals), b5_vals)
ck("Q_B5_2025_vals", b5_vals == [326963, 37624, 25099, 4387, 1408, 171, 54, 68743, 623, 396329], b5_vals)
if b5_vals:
    ck("Q_B5_sum", b5_vals[0] + b5_vals[7] + b5_vals[8] == b5_vals[9], (b5_vals[0], b5_vals[7], b5_vals[8], b5_vals[9]))
    ck("Q_B5_grade_sum", sum(b5_vals[1:7]) == b5_vals[7], sum(b5_vals[1:7]))
    ck("Q_B5_noimp_share", share(b5_vals[0], b5_vals[9]) == 82.50, share(b5_vals[0], b5_vals[9]))
t52 = docQ[51].get_text()
q_b6_tot = year_row(t52, "Totale", 5)
ck("Q_B6_tot", q_b6_tot == [842, 740, 672, 665, 623], q_b6_tot)
ck("Q_B6_change", pct(842, 623) == -26.01, pct(842, 623))

b7_vals = first_totale_block(docQ[60], 5)
ck("Q_B7_parsed", bool(b7_vals), b7_vals)
ck("Q_B7_2025_vals", b7_vals == [285179, 25099, 6021, 487, 316786], b7_vals)
if b7_vals:
    ck("Q_B7_sum", sum(b7_vals[:4]) == b7_vals[4], sum(b7_vals[:4]))
    ck("Q_B7_share_total", share(b7_vals[4], 600840) == 52.72, share(b7_vals[4], 600840))
    ck("Q_B7_temp_share", share(b7_vals[0], b7_vals[4]) == 90.02, share(b7_vals[0], b7_vals[4]))

b711_vals = first_totale_block(docQ[62], 10)
ck("Q_B711_parsed", bool(b711_vals), b711_vals)
ck("Q_B711_2025_vals", b711_vals == [19.81, 70.23, 121.68, 160.92, 199.15, 281.35, 268.53, 98.78, 4.30, 35.17], b711_vals)
if b711_vals:
    ck("Q_B711_total_35_17", b711_vals[9] == 35.17, b711_vals[9])
docQ.close()

# ============================================================ 5. Eurostat ESAW Italy
def estat_cube(fn):
    d = json.load(open(os.path.join(S1C, fn), encoding="utf-8"))
    ids = d["id"]
    dims = d["dimension"]
    cats = []
    for k in ids:
        cat = dims[k]["category"]
        cat["index"]
        idx = cat["index"]
        order = idx if isinstance(idx, list) else sorted(idx, key=lambda x: idx[x])
        cats.append(order)
    vals = d["value"]
    if isinstance(vals, dict):
        vals = {int(k): v for k, v in vals.items()}
    strides = [1] * len(ids)
    for i in range(len(ids) - 2, -1, -1):
        strides[i] = strides[i + 1] * len(cats[i + 1])
    out = {}
    for idx, v in vals.items():
        rem = idx
        tup = []
        for i in range(len(ids)):
            tup.append(cats[i][rem // strides[i]])
            rem %= strides[i]
        out[tuple(tup)] = v
    return ids, cats, out, d


ids_nf, cats_nf, o_nf, d_nf = estat_cube("esaw_hsw_n2_01_it.json")
ids_f, cats_f, o_f, d_f = estat_cube("esaw_hsw_n2_02_it.json")
ids_mi, cats_mi, o_mi, d_mi = estat_cube("esaw_hsw_mi01_it.json")
esaw_years = ["%d" % y for y in range(2008, 2025)]
esaw_rows = []
for y in esaw_years:
    nf_t = o_nf.get(("A", "NR", "TOTAL", "T", "IT", y))
    nf_m = o_nf.get(("A", "NR", "TOTAL", "M", "IT", y))
    nf_f = o_nf.get(("A", "NR", "TOTAL", "F", "IT", y))
    ft = o_f.get(("A", "NR", "TOTAL", "IT", y))
    dg_t = o_mi.get(("A", "NR", "TOTAL", "T", "D_GE4", "A_C-N", "IT", y))
    dg_f = o_mi.get(("A", "NR", "TOTAL", "F", "D_GE4", "A_C-N", "IT", y))
    fat_mi = o_mi.get(("A", "NR", "TOTAL", "T", "FAT", "A_C-N", "IT", y))
    rt = o_nf.get(("A", "RT_INC", "TOTAL", "T", "IT", y))
    esaw_rows.append({"year": y, "non_fatal_total": nf_t, "non_fatal_male": nf_m, "non_fatal_female": nf_f,
                      "female_share_pct": share(nf_f, nf_t), "fatal_total": ft,
                      "serious_dge4_total": dg_t, "serious_dge4_female": dg_f,
                      "serious_dge4_female_share_pct": share(dg_f, dg_t),
                      "serious_fat_mi01_total": fat_mi, "non_fatal_rt_inc_published": rt})
ck("E_nf_2024_262818", o_nf.get(("A", "NR", "TOTAL", "T", "IT", "2024")) == 262818, o_nf.get(("A", "NR", "TOTAL", "T", "IT", "2024")))
ck("E_f_2024_482", o_f.get(("A", "NR", "TOTAL", "IT", "2024")) == 482, o_f.get(("A", "NR", "TOTAL", "IT", "2024")))
ck("E_nf_2008_503431", o_nf.get(("A", "NR", "TOTAL", "T", "IT", "2008")) == 503431, o_nf.get(("A", "NR", "TOTAL", "T", "IT", "2008")))
ck("E_f_2008_780", o_f.get(("A", "NR", "TOTAL", "IT", "2008")) == 780, o_f.get(("A", "NR", "TOTAL", "IT", "2008")))
ck("E_nf_change_2008_2024", pct(503431, 262818) == -47.79, pct(503431, 262818))
ck("E_f_change_2008_2024", pct(780, 482) == -38.21, pct(780, 482))
ck("E_nf_sex_sum_2024", 190048 + 72770 == 262818, (190048, 72770))
ck("E_female_share_2024", share(72770, 262818) == 27.69, share(72770, 262818))
ck("E_female_share_2008", share(113484, 503431) == 22.54, share(113484, 503431))
ck("E_dge4_2024_217466", o_mi.get(("A", "NR", "TOTAL", "T", "D_GE4", "A_C-N", "IT", "2024")) == 217466,
   o_mi.get(("A", "NR", "TOTAL", "T", "D_GE4", "A_C-N", "IT", "2024")))
ck("E_mi_fat_2024_453", o_mi.get(("A", "NR", "TOTAL", "T", "FAT", "A_C-N", "IT", "2024")) == 453,
   o_mi.get(("A", "NR", "TOTAL", "T", "FAT", "A_C-N", "IT", "2024")))
ck("E_updated_nf", d_nf.get("updated") == "2026-10-21T23:00:00+0200", d_nf.get("updated"))
ck("E_updated_mi", d_mi.get("updated") == "2026-09-25T11:00:00+0200", d_mi.get("updated"))
RATIO_NF = round(600840 / 262818, 2)
RATIO_F = round(1226 / 482, 2)
ck("E_ratio_nf_2_29", RATIO_NF == 2.29, RATIO_NF)
ck("E_ratio_f_2_54", RATIO_F == 2.54, RATIO_F)

# ============================================================ 6. Regional CSV ZIPs
SLUG2REG = {
    "Abruzzo": "Abruzzo", "Basilicata": "Basilicata", "Calabria": "Calabria", "Campania": "Campania",
    "EmiliaRomagna": "Emilia Romagna", "FriuliVeneziaGiulia": "Friuli Venezia Giulia",
    "Lazio": "Lazio", "Liguria": "Liguria", "Lombardia": "Lombardia", "Marche": "Marche",
    "Molise": "Molise", "Piemonte": "Piemonte", "Puglia": "Puglia", "Sardegna": "Sardegna",
    "Sicilia": "Sicilia", "Toscana": "Toscana", "TrentinoAltoAdige": "Trentino Alto Adige",
    "Umbria": "Umbria", "ValledAosta": "Valle D'Aosta", "Veneto": "Veneto",
}
zip_files = sorted(f for f in os.listdir(ZIPS) if f.endswith(".zip"))
zip_regions = [f for f in zip_files if "Altro" not in f]
ck("Z_zips_total_21", len(zip_files) == 21, len(zip_files))
ck("Z_zips_regional_20", len(zip_regions) == 20, len(zip_regions))
ck("Z_altro_zero_rows", sum(1 for _ in csv.reader(io.StringIO(
    zipfile.ZipFile(os.path.join(ZIPS, "DatiConCadenzaMensileInfortuniAltro_csv.zip")).read(
        [n for n in zipfile.ZipFile(os.path.join(ZIPS, "DatiConCadenzaMensileInfortuniAltro_csv.zip")).namelist() if n.lower().endswith(".csv")][0]).decode("utf-8", "ignore")), delimiter=";")) <= 1)

YEARS2 = ["2025", "2026"]
MP = {}
for y in YEARS2:
    MP[y] = {m: collections.Counter() for m in range(1, 11)}
lags_month = {y: {m: [] for m in range(1, 11)} for y in YEARS2}
region_stats = {r: {y: collections.Counter() for y in YEARS2} for r in SLUG2REG.values()}
region_lags = {r: {y: [] for y in YEARS2} for r in SLUG2REG.values()}
backfill_by_month = {y: collections.Counter() for y in YEARS2}
proto_oct_acc_month = {y: collections.Counter() for y in YEARS2}
gest_stats = {y: collections.defaultdict(collections.Counter) for y in YEARS2}
ind_first = {y: collections.defaultdict(collections.Counter) for y in YEARS2}
rilev_values = collections.Counter()
age_blank = collections.Counter()
proto_after_rilev = collections.Counter()
rows_yr = collections.Counter()
region_oct_mode = {r: {y: collections.Counter() for y in YEARS2} for r in SLUG2REG.values()}
region_oct_sex = {r: {y: collections.Counter() for y in YEARS2} for r in SLUG2REG.values()}
region_oct_deaths = {r: {y: 0 for y in YEARS2} for r in SLUG2REG.values()}

for fn in zip_regions:
    slug = fn.replace("DatiConCadenzaMensileInfortuni", "").replace("_csv.zip", "")
    reg = SLUG2REG[slug]
    zf = zipfile.ZipFile(os.path.join(ZIPS, fn))
    csvn = [n for n in zf.namelist() if n.lower().endswith(".csv")][0]
    txt = zf.read(csvn).decode("utf-8", "ignore")
    rdr = csv.DictReader(io.StringIO(txt), delimiter=";")
    for r in rdr:
        riv = r["DataRilevazione"]
        rilev_values[riv] += 1
        yr = "2025" if riv == "31/10/2025" else "2026"
        acc = datetime.datetime.strptime(r["DataAccadimento"], "%d/%m/%Y").date()
        pro = datetime.datetime.strptime(r["DataProtocollo"], "%d/%m/%Y").date()
        am = acc.month
        rows_yr[yr] += 1
        c = MP[yr][am]
        c["n"] += 1
        lag = (pro - acc).days
        lags_month[yr][am].append(lag)
        region_lags[reg][yr].append(lag)
        inmonth = (pro.year == acc.year and pro.month == acc.month)
        late = (pro.year, pro.month) > (acc.year, acc.month)
        if inmonth:
            c["inmonth"] += 1
        if late:
            c["late"] += 1
        if r.get("DataMorte"):
            c["death"] += 1
        sex = r.get("Genere", "")
        c["sex_" + sex] += 1
        mode = r.get("ModalitaAccadimento", "")
        c["mode_" + mode] += 1
        sec = r.get("SettoreAttivitaEconomica", "")
        tar = r.get("GestioneTariffaria", "")
        grp = r.get("GrandeGruppoTariffario", "")
        g = r.get("Gestione", "")
        for field, key in ((sec, "nd_sec"), (tar, "nd_tar"), (grp, "nd_grp")):
            if field == "ND":
                c[key] += 1
        if g == "I":
            c["n_I"] += 1
            if sec == "ND":
                c["nd_sec_I"] += 1
            if tar == "ND":
                c["nd_tar_I"] += 1
            if grp == "ND":
                c["nd_grp_I"] += 1
            for field, key in ((sec, "nd_sec"), (tar, "nd_tar"), (grp, "nd_grp")):
                if field == "ND":
                    c["ndI_" + key] += 1
        gc = gest_stats[yr][g if g else "BLANK"]
        gc["n"] += 1
        if sec == "ND":
            gc["nd_sec"] += 1
        if tar == "ND":
            gc["nd_tar"] += 1
        if grp == "ND":
            gc["nd_grp"] += 1
        if sex == "F":
            gc["female"] += 1
        elif sex == "M":
            gc["male"] += 1
        if mode == "N":
            gc["mode_N"] += 1
        elif mode == "S":
            gc["mode_S"] += 1
        if r.get("DataMorte"):
            gc["death"] += 1
        first = "ND" if sec == "ND" else (sec.strip()[:1] if sec.strip() else "BLANK")
        ic = ind_first[yr][first]
        ic["n"] += 1
        if tar == "ND":
            ic["nd_tar"] += 1
        if grp == "ND":
            ic["nd_grp"] += 1
        # region-level
        rc = region_stats[reg][yr]
        rc["n"] += 1
        if acc.year == int(yr) and am == 10:
            rc["oct"] += 1
            region_oct_mode[reg][yr][mode] += 1
            region_oct_sex[reg][yr][sex] += 1
            if r.get("DataMorte"):
                region_oct_deaths[reg][yr] += 1
        if late:
            rc["late"] += 1
        if inmonth:
            rc["inmonth"] += 1
        if r.get("DataMorte"):
            rc["death"] += 1
        rc["sex_" + sex] += 1
        rc["mode_" + mode] += 1
        if g == "I":
            rc["gest_I"] += 1
            rc["n_I"] += 1
            if sec == "ND":
                rc["nd_sec_I"] += 1
            if tar == "ND":
                rc["nd_tar_I"] += 1
            if grp == "ND":
                rc["nd_grp_I"] += 1
        for field, key in ((sec, "nd_sec"), (tar, "nd_tar"), (grp, "nd_grp")):
            if field == "ND":
                rc[key] += 1
        # snapshot / backfill paths: protocol in October of the extraction year
        if pro.year == int(yr) and pro.month == 10:
            proto_oct_acc_month[yr][am] += 1
            if am <= 9 and acc.year == int(yr):
                backfill_by_month[yr][am] += 1
        if not (r.get("Eta") or "").strip():
            age_blank[yr] += 1
        rilev_end = datetime.date(2026, 10, 31) if yr == "2026" else datetime.date(2025, 10, 31)
        if pro > rilev_end:
            proto_after_rilev[yr] += 1

ck("Z_rilev_values_two", set(rilev_values.keys()) == {"31/10/2025", "31/10/2026"}, dict(rilev_values))
ck("Z_rows_2026_518886", rows_yr["2026"] == 518886, rows_yr["2026"])
ck("Z_rows_2025_497341", rows_yr["2025"] == 497341, rows_yr["2025"])
ck("Z_rows_total_1016227", rows_yr["2025"] + rows_yr["2026"] == 1016227, rows_yr["2025"] + rows_yr["2026"])
ck("Z_proto_after_rilev_zero", sum(proto_after_rilev.values()) == 0, dict(proto_after_rilev))
ck("Z_age_blank_zero", sum(age_blank.values()) == 0, dict(age_blank))

# month sums expected from national B1? monthly totals are derived from ZIP; compare year sums and selected cross-level.
expect_month = {
    "2025": {1: 46691, 2: 48182, 3: 53885, 4: 48519, 5: 57001, 6: 50119, 7: 49735, 8: 34587, 9: 52461, 10: 56161},
    "2026": {1: 47428, 2: 50573, 3: 58356, 4: 53847, 5: 58137, 6: 52245, 7: 51841, 8: 36780, 9: 54549, 10: 55130},
}
for y in YEARS2:
    for m in range(1, 11):
        ck("Z_month_%s_%02d" % (y, m), MP[y][m]["n"] == expect_month[y][m], MP[y][m]["n"])
    ck("Z_ytd_%s" % y, sum(MP[y][m]["n"] for m in range(1, 11)) == (518886 if y == "2026" else 497341))
    ck("Z_oct_%s" % y, MP[y][10]["n"] == (55130 if y == "2026" else 56161), MP[y][10]["n"])

# cross-level: sex and mode from ZIP vs national table
for y, idx in (("2025", 2), ("2026", 3)):
    f = sum(MP[y][m]["sex_F"] for m in range(1, 11))
    m_ = sum(MP[y][m]["sex_M"] for m in range(1, 11))
    ck("Z_sex_%s" % y, [f, m_] == [b14_blocks[0][6][1][idx], b14_blocks[1][6][1][idx]], (f, m_))
    n = sum(MP[y][m]["mode_N"] for m in range(1, 11))
    s = sum(MP[y][m]["mode_S"] for m in range(1, 11))
    ck("Z_mode_%s" % y, [n, s] == [b1_blocks[0][0][1][idx], b1_blocks[0][3][1][idx]], (n, s))
    dth = sum(MP[y][m]["death"] for m in range(1, 11))
    ck("Z_deaths_%s" % y, dth == (951 if y == "2026" else 896), dth)

# regional four-column equality vs national B1.2
zip_four = {}
for reg in SLUG2REG.values():
    r25 = region_stats[reg]["2025"]
    r26 = region_stats[reg]["2026"]
    zip_four[reg] = [r25["oct"], r26["oct"], r25["n"], r26["n"]]
    if reg == "Trentino Alto Adige":
        natrow = [nat_b12["Bolzano - Bozen"][i] + nat_b12["Trento"][i] for i in range(4)]
    else:
        natrow = nat_b12[reg]
    for ci in range(4):
        ck("Z_region_%s_c%d" % (reg.replace(" ", "_").replace("'", ""), ci),
           zip_four[reg][ci] == natrow[ci], (zip_four[reg][ci], natrow[ci]))
ck("Z_Lombardia_pdf_eq_zip", ltotal == zip_four["Lombardia"], (ltotal, zip_four["Lombardia"]))
for ci in range(4):
    ck("Z_Lombardia_zip_vs_nat_c%d" % ci, zip_four["Lombardia"][ci] == nat_b12["Lombardia"][ci])

# ============================================================ 7. API files vs ZIP Oct by region
def load_api(fn):
    d = json.load(open(os.path.join(S1C, fn), encoding="utf-8"))
    return d.get("DatiConCadenzaMensileInfortuni", [])


api_specs = [
    ("inail_api_lombardia_2026_10.json", "Lombardia", "2026"),
    ("veneto_2026_10.json", "Veneto", "2026"),
    ("campania_2026_10.json", "Campania", "2026"),
    ("piemonte_2026_10.json", "Piemonte", "2026"),
    ("lazio_2026_10_probe.json", "Lazio", "2026"),
    ("lombardia_2025_10.json", "Lombardia", "2025"),
]
api_stats = {}
for fn, reg, yr in api_specs:
    rows = load_api(fn)
    modes = collections.Counter(x.get("ModalitaAccadimento") for x in rows)
    sexes = collections.Counter(x.get("Genere") for x in rows)
    ck("API_%s_%s_rows_eq_zip" % (reg, yr), len(rows) == sum(region_oct_mode[reg][yr].values()),
       (len(rows), sum(region_oct_mode[reg][yr].values())))
    ck("API_%s_%s_mode_eq_zip" % (reg, yr),
       [modes.get("N", 0), modes.get("S", 0)] == [region_oct_mode[reg][yr]["N"], region_oct_mode[reg][yr]["S"]],
       (dict(modes), dict(region_oct_mode[reg][yr])))
    ck("API_%s_%s_sex_eq_zip" % (reg, yr),
       [sexes.get("F", 0), sexes.get("M", 0)] == [region_oct_sex[reg][yr]["F"], region_oct_sex[reg][yr]["M"]],
       (dict(sexes), dict(region_oct_sex[reg][yr])))
    ck("API_%s_%s_deaths_eq_zip" % (reg, yr),
       sum(1 for x in rows if x.get("DataMorte")) == region_oct_deaths[reg][yr],
       (sum(1 for x in rows if x.get("DataMorte")), region_oct_deaths[reg][yr]))
    lags = [(datetime.datetime.strptime(x["DataProtocollo"], "%d/%m/%Y").date() -
             datetime.datetime.strptime(x["DataAccadimento"], "%d/%m/%Y").date()).days for x in rows]
    sl = sorted(lags)
    api_stats["%s_%s" % (reg, yr)] = {
        "rows": len(rows), "mode_N": modes.get("N", 0), "mode_S": modes.get("S", 0),
        "sex_F": sexes.get("F", 0), "sex_M": sexes.get("M", 0),
        "lag_min": min(lags), "lag_median": sl[len(sl) // 2], "lag_p90": sl[int(len(sl) * 0.9)], "lag_max": max(lags),
        "deaths": sum(1 for x in rows if x.get("DataMorte")),
        "nd_sector": sum(1 for x in rows if x.get("SettoreAttivitaEconomica") == "ND"),
        "nd_tariff": sum(1 for x in rows if x.get("GestioneTariffaria") == "ND"),
        "nd_group": sum(1 for x in rows if x.get("GrandeGruppoTariffario") == "ND"),
    }
# Lombardia API 2025-10 vs Lombardia 2025 Oct total in national B1.2
ck("API_Lombardia_2025_eq_B12_oct2025", len(load_api("lombardia_2025_10.json")) == nat_b12["Lombardia"][0],
   len(load_api("lombardia_2025_10.json")))
ck("API_Lombardia_2026_eq_B12_oct2026", len(load_api("inail_api_lombardia_2026_10.json")) == nat_b12["Lombardia"][1],
   len(load_api("inail_api_lombardia_2026_10.json")))
for fn, reg, yr in api_specs[:5]:
    rows = load_api(fn)
    ck("API_%s_%s_rows_eq_B12_oct2026" % (reg, yr), len(rows) == nat_b12[reg][1], (len(rows), nat_b12[reg][1]))

# ============================================================ 8. snapshot decomposition and lag statistics
snapshot = {}
for y in YEARS2:
    sep_ytd = stotal[2] if y == "2025" else stotal[3]
    oct_ytd = T1[2] if y == "2025" else T1[3]
    oct_single = MP[y][10]["n"]
    sep_single_snap = stotal[0] if y == "2025" else stotal[1]
    increment = oct_ytd - sep_ytd
    snap_backfill = increment - oct_single
    sep_month_total = MP[y][9]["n"]
    sep_inmonth = MP[y][9]["inmonth"]
    sep_late_oct = sep_month_total - sep_inmonth
    zip_backfill = sum(backfill_by_month[y].values())
    zip_jan_aug = zip_backfill - sep_late_oct
    oct_snapshot_jan_sep = oct_ytd - oct_single
    snap_jan_aug_inc = (oct_snapshot_jan_sep - sep_month_total) - (sep_ytd - sep_single_snap)
    diff_total = zip_backfill - snap_backfill
    diff_sep = sep_late_oct - (sep_month_total - sep_single_snap)
    diff_jan_aug = zip_jan_aug - snap_jan_aug_inc
    snapshot[y] = {
        "sep_snapshot_ytd": sep_ytd, "oct_snapshot_ytd": oct_ytd, "ytd_increment": increment,
        "oct_single_month": oct_single, "backfill_to_prior_months": snap_backfill,
        "backfill_share_of_increment_pct": share(snap_backfill, increment),
        "zip_backfill_jan_sep_protocol_oct": zip_backfill, "zip_minus_snapshot": diff_total,
        "sep_single_snapshot": sep_single_snap, "sep_single_zip_inmonth": sep_inmonth,
        "sep_diff": diff_sep, "sep_month_total": sep_month_total,
        "sep_late_to_oct_zip": sep_late_oct, "sep_late_to_oct_snapshot": sep_month_total - sep_single_snap,
        "jan_aug_snapshot_increment": snap_jan_aug_inc, "jan_aug_zip_backfill": zip_jan_aug,
        "jan_aug_diff": diff_jan_aug,
        "zip_backfill_by_accident_month": {("%02d" % m): backfill_by_month[y][m] for m in range(1, 10)},
        "zip_protocol_oct_by_accident_month": {("%02d" % m): proto_oct_acc_month[y][m] for m in range(1, 11)},
        "oct_snapshot_jan_sep": oct_snapshot_jan_sep,
    }
    ck("SN_%s_increment" % y, increment == (61007 if y == "2026" else 61458), increment)
    ck("SN_%s_backfill" % y, snap_backfill == (5877 if y == "2026" else 5297), snap_backfill)
    ck("SN_%s_zip_backfill" % y, zip_backfill == (6064 if y == "2026" else 5464), zip_backfill)
    ck("SN_%s_diff" % y, diff_total == (187 if y == "2026" else 167), diff_total)
    ck("SN_%s_diff_identity" % y, diff_sep + diff_jan_aug == diff_total, (diff_sep, diff_jan_aug, diff_total))
    ck("SN_%s_sep_diff" % y, diff_sep == (97 if y == "2026" else 91), diff_sep)
    ck("SN_%s_jan_aug_diff" % y, diff_jan_aug == (90 if y == "2026" else 76), diff_jan_aug)
    ck("SN_%s_zip_backfill_plus_oct" % y, zip_backfill + oct_single == proto_oct_acc_month[y][10] + zip_backfill,
       (zip_backfill, oct_single))
    ck("SN_%s_jan_aug_inc" % y, snap_jan_aug_inc == (202 if y == "2026" else 168), snap_jan_aug_inc)

# lag stats helpers
def lag_stats(vals):
    s = sorted(vals)
    n = len(s)
    return {
        "n": n, "min": s[0], "median": s[n // 2], "p90": s[int(n * 0.9)], "p99": s[int(n * 0.99)], "max": s[-1],
        "neg": sum(1 for x in s if x < 0), "zero": sum(1 for x in s if x == 0),
        "same_day_share_pct": share(sum(1 for x in s if x == 0), n),
        "gt365": sum(1 for x in s if x > 365),
    }


lag_overall = {}
lag_monthly = {}
lag_region = {}
lag_clean = {}
for y in YEARS2:
    allv = []
    lag_monthly[y] = {}
    for m in range(1, 11):
        v = lags_month[y][m]
        allv.extend(v)
        st = lag_stats(v)
        st["inmonth"] = MP[y][m]["inmonth"]
        st["late"] = MP[y][m]["late"]
        st["inmonth_share_pct"] = share(MP[y][m]["inmonth"], MP[y][m]["n"])
        st["late_share_pct"] = share(MP[y][m]["late"], MP[y][m]["n"])
        lag_monthly[y]["%02d" % m] = st
    lag_overall[y] = lag_stats(allv)
    lag_overall[y]["inmonth"] = sum(MP[y][m]["inmonth"] for m in range(1, 11))
    lag_overall[y]["late"] = sum(MP[y][m]["late"] for m in range(1, 11))
    lag_overall[y]["inmonth_share_pct"] = share(lag_overall[y]["inmonth"], lag_overall[y]["n"])
    lag_overall[y]["late_share_pct"] = share(lag_overall[y]["late"], lag_overall[y]["n"])
    clean = [x for x in allv if 0 <= x <= 365]
    lag_clean[y] = lag_stats(clean)
    lag_clean[y]["late_share_pct"] = share(lag_overall[y]["late"], len(clean))

for reg in SLUG2REG.values():
    lag_region[reg] = {}
    for y in YEARS2:
        st = lag_stats(region_lags[reg][y])
        st["late"] = region_stats[reg][y]["late"]
        st["late_share_pct"] = share(region_stats[reg][y]["late"], region_stats[reg][y]["n"])
        lag_region[reg][y] = st

for y in YEARS2:
    lo = lag_overall[y]
    ck("LAG_%s_min" % y, lo["min"] == (-1389 if y == "2025" else -364), lo["min"])
    ck("LAG_%s_median_2" % y, lo["median"] == 2, lo["median"])
    ck("LAG_%s_p90_6" % y, lo["p90"] == 6, lo["p90"])
    ck("LAG_%s_max" % y, lo["max"] == (293 if y == "2025" else 296), lo["max"])
    ck("LAG_%s_neg" % y, lo["neg"] == (6 if y == "2025" else 7), lo["neg"])
    ck("LAG_%s_zero" % y, lo["zero"] == (33008 if y == "2025" else 33522), lo["zero"])
    ck("LAG_%s_gt365_0" % y, lo["gt365"] == 0, lo["gt365"])
    ck("LAG_%s_clean_median" % y, lag_clean[y]["median"] == 2, lag_clean[y]["median"])
    ck("LAG_%s_clean_p90" % y, lag_clean[y]["p90"] == 6, lag_clean[y]["p90"])

# ND statistics
nd_nat = {}
for y, idx in (("2025", 2), ("2026", 3)):
    tot = rows_yr[y]
    nI = sum(MP[y][m]["n_I"] for m in range(1, 11))
    nd_nat[y] = {
        "rows": tot, "rows_gestione_I": nI,
        "sector_nd": sum(MP[y][m]["nd_sec"] for m in range(1, 11)),
        "tariff_nd": sum(MP[y][m]["nd_tar"] for m in range(1, 11)),
        "group_nd": sum(MP[y][m]["nd_grp"] for m in range(1, 11)),
        "sector_nd_I": sum(MP[y][m]["nd_sec_I"] for m in range(1, 11)),
        "tariff_nd_I": sum(MP[y][m]["nd_tar_I"] for m in range(1, 11)),
        "group_nd_I": sum(MP[y][m]["nd_grp_I"] for m in range(1, 11)),
    }
    d = nd_nat[y]
    d["sector_nd_pct"] = share(d["sector_nd"], tot)
    d["tariff_nd_pct"] = share(d["tariff_nd"], tot)
    d["group_nd_pct"] = share(d["group_nd"], tot)
    d["sector_nd_I_pct"] = share(d["sector_nd_I"], nI)
    d["tariff_nd_I_pct"] = share(d["tariff_nd_I"], nI)
    d["group_nd_I_pct"] = share(d["group_nd_I"], nI)
    d["table_ND_tariff"] = b111_blocks[4][6][1][idx]
    d["table_ND_share_pct"] = share(d["table_ND_tariff"], [392395, 409937][idx - 2])
    ck("ND_%s_table_eq_case_I_tariff" % y, d["tariff_nd_I"] == d["table_ND_tariff"], (d["tariff_nd_I"], d["table_ND_tariff"]))
    ck("ND_%s_case_I_tariff_share_eq_table" % y, d["tariff_nd_I_pct"] == d["table_ND_share_pct"], (d["tariff_nd_I_pct"], d["table_ND_share_pct"]))
    ck("ND_%s_overall_sector_pct" % y, d["sector_nd_pct"] == (37.09 if y == "2025" else 37.84), d["sector_nd_pct"])
ck("ND_2026_sector_counts", nd_nat["2026"]["sector_nd"] == 196328 and nd_nat["2026"]["tariff_nd"] == 196414 and nd_nat["2026"]["group_nd"] == 219278, nd_nat["2026"])
ck("ND_2025_counts", nd_nat["2025"]["sector_nd"] == 184460 and nd_nat["2025"]["tariff_nd"] == 184465 and nd_nat["2025"]["group_nd"] == 205480, nd_nat["2025"])

reg_nd = {}
for reg in SLUG2REG.values():
    reg_nd[reg] = {}
    for y in YEARS2:
        rc = region_stats[reg][y]
        n = rc["n"]
        nI = rc["n_I"]
        reg_nd[reg][y] = {
            "n": n, "oct": rc["oct"], "gest_I": rc["gest_I"], "late": rc["late"],
            "late_share_pct": share(rc["late"], n), "deaths": rc["death"],
            "sector_nd": rc["nd_sec"], "sector_nd_pct": share(rc["nd_sec"], n),
            "tariff_nd": rc["nd_tar"], "tariff_nd_pct": share(rc["nd_tar"], n),
            "group_nd": rc["nd_grp"], "group_nd_pct": share(rc["nd_grp"], n),
            "sector_nd_I_pct": share(rc["nd_sec_I"], nI), "tariff_nd_I_pct": share(rc["nd_tar_I"], nI),
            "group_nd_I_pct": share(rc["nd_grp_I"], nI),
            "female": rc["sex_F"], "male": rc["sex_M"], "female_share_pct": share(rc["sex_F"], n),
            "mode_N": rc["mode_N"], "mode_S": rc["mode_S"],
            "lag_median": lag_region[reg][y]["median"], "lag_p90": lag_region[reg][y]["p90"],
        }

# region ordering and robustness R2
reg_sorted_sector = sorted(SLUG2REG.values(), key=lambda r: reg_nd[r]["2026"]["sector_nd_pct"], reverse=True)
reg_sorted_tariff = sorted(SLUG2REG.values(), key=lambda r: reg_nd[r]["2026"]["tariff_nd_pct"], reverse=True)
def weighted_nd(regs, y, field):
    num = sum(region_stats[r][y][field] for r in regs)
    den = sum(region_stats[r][y]["n"] for r in regs)
    return {"num": num, "den": den, "pct": share(num, den)}
top3 = ["Lombardia", "Emilia Romagna", "Veneto"]
allregs = list(SLUG2REG.values())
robust = {}
for y in YEARS2:
    r2 = {
        "all_20_sector_nd_pct": weighted_nd(allregs, y, "nd_sec"),
        "excl_lombardia_sector_nd_pct": weighted_nd([r for r in allregs if r != "Lombardia"], y, "nd_sec"),
        "excl_top3_sector_nd_pct": weighted_nd([r for r in allregs if r not in top3], y, "nd_sec"),
        "all_20_tariff_nd_pct": weighted_nd(allregs, y, "nd_tar"),
        "excl_lombardia_tariff_nd_pct": weighted_nd([r for r in allregs if r != "Lombardia"], y, "nd_tar"),
        "median_region_sector_nd_pct": sorted(reg_nd[r][y]["sector_nd_pct"] for r in allregs)[10],
        "median_region_late_pct": sorted(reg_nd[r][y]["late_share_pct"] for r in allregs)[10],
        "all_20_late_pct": share(sum(region_stats[r][y]["late"] for r in allregs), sum(region_stats[r][y]["n"] for r in allregs)),
        "excl_lombardia_late_pct": weighted_nd([r for r in allregs if r != "Lombardia"], y, "late")["pct"],
        "excl_top3_late_pct": weighted_nd([r for r in allregs if r not in top3], y, "late")["pct"],
        "region_sector_nd_min": min((reg_nd[r][y]["sector_nd_pct"], r) for r in allregs),
        "region_sector_nd_max": max((reg_nd[r][y]["sector_nd_pct"], r) for r in allregs),
        "region_tariff_nd_min": min((reg_nd[r][y]["tariff_nd_pct"], r) for r in allregs),
        "region_tariff_nd_max": max((reg_nd[r][y]["tariff_nd_pct"], r) for r in allregs),
    }
    robust["R2_" + y] = r2
# direction 2025 -> 2026 at region level
up = sum(1 for r in allregs if reg_nd[r]["2026"]["sector_nd_pct"] > reg_nd[r]["2025"]["sector_nd_pct"])
down = sum(1 for r in allregs if reg_nd[r]["2026"]["sector_nd_pct"] < reg_nd[r]["2025"]["sector_nd_pct"])
same = 20 - up - down
ck("R2_region_direction_counts", up + down + same == 20, (up, down, same))
ck("R2_all_20_matches_nat_sector_2026", robust["R2_2026"]["all_20_sector_nd_pct"]["pct"] == nd_nat["2026"]["sector_nd_pct"], robust["R2_2026"]["all_20_sector_nd_pct"])
ck("R2_excl_lombardia_2026_38_12", robust["R2_2026"]["excl_lombardia_sector_nd_pct"]["pct"] == 38.12,
   robust["R2_2026"]["excl_lombardia_sector_nd_pct"])
ck("R2_excl_top3_2026_38_51", robust["R2_2026"]["excl_top3_sector_nd_pct"]["pct"] == 38.51,
   robust["R2_2026"]["excl_top3_sector_nd_pct"])
ck("R2_excl_lombardia_2025_37_39", robust["R2_2025"]["excl_lombardia_sector_nd_pct"]["pct"] == 37.39,
   robust["R2_2025"]["excl_lombardia_sector_nd_pct"])
ck("R2_excl_top3_2025_38_32", robust["R2_2025"]["excl_top3_sector_nd_pct"]["pct"] == 38.32,
   robust["R2_2025"]["excl_top3_sector_nd_pct"])

# ============================================================ 9. write 7 derived CSV panels
def write_csv(path, fieldnames, rows):
    with open(os.path.join(OUT, path), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in rows:
            w.writerow(r)


# panel 1 monthly
p1 = []
for y in YEARS2:
    for m in range(1, 11):
        c = MP[y][m]
        st = lag_monthly[y]["%02d" % m]
        p1.append({
            "year": y, "month": "%02d" % m, "accident_month_cases": c["n"], "in_month_protocol": c["inmonth"],
            "late_cases": c["late"], "late_share_pct": st["late_share_pct"], "deaths": c["death"],
            "sector_nd": c["nd_sec"], "sector_nd_pct": share(c["nd_sec"], c["n"]),
            "tariff_nd": c["nd_tar"], "tariff_nd_pct": share(c["nd_tar"], c["n"]),
            "group_nd": c["nd_grp"], "group_nd_pct": share(c["nd_grp"], c["n"]),
            "female": c["sex_F"], "male": c["sex_M"], "female_share_pct": share(c["sex_F"], c["n"]),
            "mode_work_N": c["mode_N"], "mode_commute_S": c["mode_S"],
            "lag_median": st["median"], "lag_p90": st["p90"], "lag_max": st["max"], "lag_neg": st["neg"],
        })
write_csv("it_monthly_panel_2025_2026.csv", list(p1[0].keys()), p1)

# panel 2 region
p2 = []
for reg in sorted(SLUG2REG.values()):
    for y in YEARS2:
        d = reg_nd[reg][y]
        p2.append({"region": reg, "year": y, "ytd_cases": d["n"], "oct_cases": d["oct"],
                   "share_of_national_pct": share(d["n"], rows_yr[y]),
                   "late_cases": d["late"], "late_share_pct": d["late_share_pct"], "deaths": d["deaths"],
                   "sector_nd": d["sector_nd"], "sector_nd_pct": d["sector_nd_pct"],
                   "tariff_nd": d["tariff_nd"], "tariff_nd_pct": d["tariff_nd_pct"],
                   "group_nd": d["group_nd"], "group_nd_pct": d["group_nd_pct"],
                   "gestione_I_rows": d["gest_I"], "gestione_I_sector_nd_pct": d["sector_nd_I_pct"],
                   "gestione_I_tariff_nd_pct": d["tariff_nd_I_pct"],
                   "gestione_I_group_nd_pct": d["group_nd_I_pct"],
                   "female": d["female"], "male": d["male"], "female_share_pct": d["female_share_pct"],
                   "lag_median": d["lag_median"], "lag_p90": d["lag_p90"]})
write_csv("it_region_panel_2025_2026.csv", list(p2[0].keys()), p2)

# panel 3 snapshot revision (5 rows per year)
p3 = []
for y in YEARS2:
    s = snapshot[y]
    for metric, value in [("sep_snapshot_ytd", s["sep_snapshot_ytd"]), ("oct_snapshot_ytd", s["oct_snapshot_ytd"]),
                          ("ytd_increment", s["ytd_increment"]), ("oct_single_month", s["oct_single_month"]),
                          ("backfill_to_prior_months", s["backfill_to_prior_months"])]:
        p3.append({"year": y, "metric": metric, "value": value,
                   "zip_estimate": s["zip_backfill_jan_sep_protocol_oct"] if metric == "backfill_to_prior_months" else "",
                   "zip_minus_snapshot": s["zip_minus_snapshot"] if metric == "backfill_to_prior_months" else "",
                   "note": ("zip backfill = accident Jan-Sep, protocol in October" if metric == "backfill_to_prior_months" else "")})
write_csv("it_snapshot_revision_panel.csv", list(p3[0].keys()), p3)

# panel 4 snapshot month decomposition
p4 = []
for y in YEARS2:
    s = snapshot[y]
    for m in range(1, 11):
        mm = "%02d" % m
        p4.append({"year": y, "month": mm, "zip_accident_month_cases": MP[y][m]["n"],
                   "zip_in_month_protocol": MP[y][m]["inmonth"],
                   "zip_late_cases": MP[y][m]["late"],
                   "zip_protocol_oct_from_accident_month": proto_oct_acc_month[y][m],
                   "zip_backfill_jan_sep_protocol_oct": backfill_by_month[y][m] if m <= 9 else 0,
                   "sep_snapshot_single_month": s["sep_single_snapshot"] if m == 9 else "",
                   "sep_zip_in_month_protocol": s["sep_single_zip_inmonth"] if m == 9 else "",
                   "sep_diff": s["sep_diff"] if m == 9 else "",
                   "note": ("1-8 snapshot increment total " + str(s["jan_aug_snapshot_increment"]) + "; jan-aug zip backfill " + str(s["jan_aug_zip_backfill"]) + "; jan-aug diff " + str(s["jan_aug_diff"])) if m == 1 else ""})
write_csv("it_snapshot_month_decomposition_panel.csv", list(p4[0].keys()), p4)

# panel 5 ND structure
p5 = []
for y in YEARS2:
    d = nd_nat[y]
    p5.append({"stratum_type": "national_all", "stratum": "all", "year": y, "n_rows": d["rows"],
               "nd_sector": d["sector_nd"], "nd_sector_pct": d["sector_nd_pct"],
               "nd_tariff": d["tariff_nd"], "nd_tariff_pct": d["tariff_nd_pct"],
               "nd_group": d["group_nd"], "nd_group_pct": d["group_nd_pct"],
               "share_of_national_pct": 100.0,
               "gestione_I_n": d["rows_gestione_I"], "gestione_I_nd_sector_pct": d["sector_nd_I_pct"],
               "gestione_I_nd_tariff_pct": d["tariff_nd_I_pct"], "gestione_I_nd_group_pct": d["group_nd_I_pct"]})
    for g, gc in sorted(gest_stats[y].items()):
        p5.append({"stratum_type": "gestione", "stratum": g, "year": y, "n_rows": gc["n"],
                   "nd_sector": gc["nd_sec"], "nd_sector_pct": share(gc["nd_sec"], gc["n"]),
                   "nd_tariff": gc["nd_tar"], "nd_tariff_pct": share(gc["nd_tar"], gc["n"]),
                   "nd_group": gc["nd_grp"], "nd_group_pct": share(gc["nd_grp"], gc["n"]),
                   "share_of_national_pct": share(gc["n"], rows_yr[y]),
                   "gestione_I_n": "", "gestione_I_nd_sector_pct": "", "gestione_I_nd_tariff_pct": "", "gestione_I_nd_group_pct": ""})
    for reg in sorted(SLUG2REG.values()):
        d2 = reg_nd[reg][y]
        p5.append({"stratum_type": "region", "stratum": reg, "year": y, "n_rows": d2["n"],
                   "nd_sector": d2["sector_nd"], "nd_sector_pct": d2["sector_nd_pct"],
                   "nd_tariff": d2["tariff_nd"], "nd_tariff_pct": d2["tariff_nd_pct"],
                   "nd_group": d2["group_nd"], "nd_group_pct": d2["group_nd_pct"],
                   "share_of_national_pct": share(d2["n"], rows_yr[y]),
                   "gestione_I_n": d2["gest_I"], "gestione_I_nd_sector_pct": d2["sector_nd_I_pct"],
                   "gestione_I_nd_tariff_pct": d2["tariff_nd_I_pct"],
                   "gestione_I_nd_group_pct": d2["group_nd_I_pct"]})
    for letter in sorted(ind_first[y].keys()):
        ic = ind_first[y][letter]
        p5.append({"stratum_type": "industry_first_char", "stratum": letter, "year": y, "n_rows": ic["n"],
                   "nd_sector": ic["n"] if letter == "ND" else 0,
                   "nd_sector_pct": 100.0 if letter == "ND" else 0.0,
                   "nd_tariff": ic["nd_tar"], "nd_tariff_pct": share(ic["nd_tar"], ic["n"]),
                   "nd_group": ic["nd_grp"], "nd_group_pct": share(ic["nd_grp"], ic["n"]),
                   "share_of_national_pct": share(ic["n"], rows_yr[y]),
                   "gestione_I_n": "", "gestione_I_nd_sector_pct": "", "gestione_I_nd_tariff_pct": "", "gestione_I_nd_group_pct": ""})
write_csv("it_nd_structure_panel.csv", list(p5[0].keys()), p5)

# panel 6 semestral funnel
p6 = []
for i, yy in enumerate(YEARS):
    p6.append({"section": "yearly_series", "metric": "total", "year": yy, "value": q_b1_tot[i], "share_pct": "", "source_table": "B1"})
    p6.append({"section": "yearly_series", "metric": "occasione_lavoro", "year": yy, "value": q_b1_occ[i], "share_pct": share(q_b1_occ[i], q_b1_tot[i]), "source_table": "B1"})
    p6.append({"section": "yearly_series", "metric": "itinere", "year": yy, "value": q_b1_iti[i], "share_pct": share(q_b1_iti[i], q_b1_tot[i]), "source_table": "B1"})
    p6.append({"section": "yearly_series", "metric": "fatal", "year": yy, "value": q_b2_tot[i], "share_pct": "", "source_table": "B2"})
for key in ["comunicazione_e_franchigia", "positivo", "negativo", "in_istruttoria", "totale"]:
    p6.append({"section": "definition_2025", "metric": key, "year": "2025", "value": b3[key],
               "share_pct": share(b3[key], b3["totale"]), "source_table": "B3"})
for key in ["positivo", "negativo", "in_istruttoria", "totale"]:
    p6.append({"section": "fatal_definition_2025", "metric": key, "year": "2025", "value": b4[key],
               "share_pct": share(b4[key], b4["totale"]), "source_table": "B4"})
if b5_vals:
    labels5 = ["no_impairment", "grade_1_5", "grade_6_15", "grade_16_25", "grade_26_50", "grade_51_85",
               "grade_86_100", "with_impairment", "fatal", "total"]
    for k, v in zip(labels5, b5_vals):
        p6.append({"section": "positive_impairment_2025", "metric": k, "year": "2025", "value": v,
                   "share_pct": share(v, b5_vals[9]), "source_table": "B5"})
for i, yy in enumerate(YEARS):
    p6.append({"section": "positive_fatal_series", "metric": "positive_fatal", "year": yy, "value": q_b6_tot[i],
               "share_pct": "", "source_table": "B6"})
if b7_vals:
    labels7 = ["temporary", "capital", "direct_annuity", "survivors_annuity", "total"]
    for k, v in zip(labels7, b7_vals):
        p6.append({"section": "compensated_2025", "metric": k, "year": "2025", "value": v,
                   "share_pct": share(v, 600840), "source_table": "B7"})
if b711_vals:
    labels711 = ["no_impairment", "grade_1_5", "grade_6_15", "grade_16_25", "grade_26_50", "grade_51_85",
                 "grade_86_100", "total", "fatal", "overall_total"]
    for k, v in zip(labels711, b711_vals):
        p6.append({"section": "mean_temp_disability_days_2025", "metric": k, "year": "2025", "value": v,
                   "share_pct": "", "source_table": "B7.1.1"})
p6.append({"section": "monthly_vs_semestral_2025", "metric": "monthly_jan_oct_total", "year": "2025", "value": 497341, "share_pct": "", "source_table": "B1 monthly"})
p6.append({"section": "monthly_vs_semestral_2025", "metric": "semestral_year_total", "year": "2025", "value": 600840, "share_pct": "", "source_table": "B1 semestral"})
p6.append({"section": "monthly_vs_semestral_2025", "metric": "total_gap", "year": "2025", "value": 103499, "share_pct": round(103499 / 600840 * 100, 2), "source_table": "derived"})
p6.append({"section": "monthly_vs_semestral_2025", "metric": "monthly_jan_oct_fatal", "year": "2025", "value": 896, "share_pct": "", "source_table": "B2 monthly"})
p6.append({"section": "monthly_vs_semestral_2025", "metric": "semestral_year_fatal", "year": "2025", "value": 1226, "share_pct": "", "source_table": "B2 semestral"})
p6.append({"section": "monthly_vs_semestral_2025", "metric": "fatal_gap", "year": "2025", "value": 330, "share_pct": round(330 / 1226 * 100, 2), "source_table": "derived"})
write_csv("it_semestral_funnel_panel.csv", list(p6[0].keys()), p6)

# panel 7 ESAW
p7 = []
for r in esaw_rows:
    row = dict(r)
    if r["year"] == "2024":
        row["inail2025_over_esaw2024_nonfatal_ratio"] = RATIO_NF
        row["inail2025_over_esaw2024_fatal_ratio"] = RATIO_F
    else:
        row["inail2025_over_esaw2024_nonfatal_ratio"] = ""
        row["inail2025_over_esaw2024_fatal_ratio"] = ""
    p7.append(row)
write_csv("it_esaw_panel_2008_2024.csv", list(p7[0].keys()), p7)

# ============================================================ 10. results JSON
results = {
    "generated": time.strftime("%Y-%m-%dT%H:%M:%S"),
    "candidate": "round-029 candidate 2: Italy INAIL monthly work-accident reporting measurement audit (extraction 31 Oct 2026)",
    "scripts": {"build": "build_it_stage2_panel.py"},
    "sources": {
        "manifest_file": "stage2_it_source_manifest.json", "n_files": len(MAN["files"]),
        "stage1_frozen": 15, "stage2_regional_zips": 21, "bytes_total": MAN.get("bytes_total"),
        "manifest_sha256": sha256(os.path.join(OUT, "stage2_it_source_manifest.json")),
    },
    "national_monthly_oct_2026": {
        "B1_total": T1, "B1_occ": b1_blocks[0][0][1], "B1_itinere": b1_blocks[0][3][1],
        "ytd_change_pct": pct(497341, 518886), "oct_change_pct": pct(56161, 55130),
        "B11_gestion_totals": {k: b11_blocks[i][6][1] for i, k in enumerate(["Industria e Servizi", "Agricoltura", "Per conto dello Stato"])},
        "B111_tariff_totals": {k: b111_blocks[i][6][1] for i, k in enumerate(["Industria", "Artigianato", "Terziario", "Altre Attivita", "Non determinata"])},
        "B111_ND_share_2025_pct": share(79519, 392395), "B111_ND_share_2026_pct": share(87465, 409937),
        "B12_regions": nat_b12, "B14_sex": {"F": b14_blocks[0][6][1], "M": b14_blocks[1][6][1], "Total": T1},
        "B15_age_rows": len(r11) - 1, "B2_total": T2_expected,
        "B21_gestion_totals": {k: b21_blocks[i][6][1] for i, k in enumerate(["Industria e Servizi", "Agricoltura", "Per conto dello Stato"])},
        "B211_tariff_totals": {k: b211_blocks[i][6][1] for i, k in enumerate(["Industria", "Artigianato", "Terziario", "Altre Attivita", "Non determinata"])},
        "B22_regions": nat_b22, "B24_sex": {"F": b24_blocks[0][6][1], "M": b24_blocks[1][6][1], "Total": T2_expected},
        "B25_age_rows": len(r20) - 1,
    },
    "september_2026_snapshot": {
        "B1_total": stotal, "B1_occ": s_occ, "B1_itinere": s_iti,
        "ytd_2026_457879": stotal[3], "sep_single_2026_48874": stotal[1],
        "ytd_2025_435883": stotal[2], "sep_single_2025_47332": stotal[0],
    },
    "lombardia_regional_pdf": {"B1_total": ltotal, "B11_total": l11total, "matches_national_B12": ltotal == nat_b12["Lombardia"]},
    "semestral": {
        "years": YEARS, "B1_occ": q_b1_occ, "B1_iti": q_b1_iti, "B1_tot": q_b1_tot,
        "B2_occ": q_b2_occ, "B2_iti": q_b2_iti, "B2_tot": q_b2_tot,
        "B3_2025": b3, "B4_2025": b4, "B5_2025": b5_vals, "B6_tot": q_b6_tot,
        "B7_2025": b7_vals, "B711_2025": b711_vals,
        "monthly_vs_semestral": {
            "monthly_jan_oct_2025": 497341, "semestral_year_2025": 600840, "total_gap": 103499,
            "total_gap_pct_of_year": share(103499, 600840), "expected_two_months_share_100140": 100140,
            "monthly_fatal_jan_oct_2025": 896, "semestral_fatal_2025": 1226, "fatal_gap": 330,
            "fatal_gap_pct_of_year": share(330, 1226),
            "monthly_2025_share_of_year_pct": share(497341, 600840), "fatal_monthly_share_of_year_pct": share(896, 1226),
        },
        "positive_fatal_change_2021_2025_pct": pct(842, 623),
    },
    "esaw": {"rows": esaw_rows, "ratio_nonfatal_ina2025_over_esaw2024": RATIO_NF,
             "ratio_fatal_ina2025_over_esaw2024": RATIO_F,
             "updated_nonfatal": d_nf.get("updated"), "updated_fatal": d_f.get("updated"), "updated_mi01": d_mi.get("updated"),
             "nonfatal_change_2008_2024_pct": pct(503431, 262818), "fatal_change_2008_2024_pct": pct(780, 482),
             "dge4_change_2008_2024_pct": pct(399689, 217466),
             "female_share_2008_pct": share(113484, 503431), "female_share_2024_pct": share(72770, 262818),
             "dge4_female_share_2024_pct": share(43421, 217466)},
    "monthly_series": {y: {"%02d" % m: {"cases": MP[y][m]["n"], "in_month": MP[y][m]["inmonth"],
                                          "late": MP[y][m]["late"], "deaths": MP[y][m]["death"],
                                          "sector_nd": MP[y][m]["nd_sec"],
                                          "female": MP[y][m]["sex_F"], "male": MP[y][m]["sex_M"],
                                          "mode_N": MP[y][m]["mode_N"], "mode_S": MP[y][m]["mode_S"]}
                             for m in range(1, 11)} for y in YEARS2},
    "snapshot_revision": snapshot,
    "lags": {"overall": lag_overall, "monthly": lag_monthly, "region": lag_region, "cleaned_0_365": lag_clean},
    "nd": {"national": nd_nat, "region": reg_nd,
           "industry_first_char": {y: {k: {"n": v["n"], "nd_tariff": v["nd_tar"], "nd_group": v["nd_grp"]} for k, v in sorted(ind_first[y].items())} for y in YEARS2},
           "gestione": {y: {k: {"n": v["n"], "nd_sector": v["nd_sec"], "nd_tariff": v["nd_tar"], "nd_group": v["nd_grp"]} for k, v in sorted(gest_stats[y].items())} for y in YEARS2}},
    "api": api_stats,
    "robustness": {
        "R1_backfill_two_paths": {y: {"snapshot_backfill": snapshot[y]["backfill_to_prior_months"],
                                       "zip_backfill": snapshot[y]["zip_backfill_jan_sep_protocol_oct"],
                                       "diff": snapshot[y]["zip_minus_snapshot"],
                                       "sep_diff": snapshot[y]["sep_diff"], "jan_aug_diff": snapshot[y]["jan_aug_diff"]} for y in YEARS2},
        "R2_region_stratification": robust,
        "R3_denominator_definitions": {y: nd_nat[y] for y in YEARS2},
        "R5_external_esaw": {"ratio_nonfatal": RATIO_NF, "ratio_fatal": RATIO_F,
                             "nonfatal_change_2008_2024_pct": pct(503431, 262818),
                             "fatal_change_2008_2024_pct": pct(780, 482),
                             "female_share_2008_2024": [share(113484, 503431), share(72770, 262818)]},
        "R6_date_anomaly_sensitivity": {y: {"overall": lag_overall[y], "cleaned_0_365": lag_clean[y]} for y in YEARS2},
        "R7_monthly_vs_case_filing": {y: {"sep_single_snapshot": snapshot[y]["sep_single_snapshot"],
                                          "sep_zip_inmonth": snapshot[y]["sep_single_zip_inmonth"],
                                          "sep_diff": snapshot[y]["sep_diff"],
                                          "oct_snapshot": snapshot[y]["oct_single_month"],
                                          "oct_zip": MP[y][10]["n"]} for y in YEARS2},
        "R8_death_monthly_vs_semestral": {
            "deaths_2026_ytd": sum(MP["2026"][m]["death"] for m in range(1, 11)),
            "deaths_2025_ytd": sum(MP["2025"][m]["death"] for m in range(1, 11)),
            "semestral_2025_fatal": 1226, "gap_2025": 330},
        "R4_year_replication": {
            "monthly_totals_2025": sum(MP["2025"][m]["n"] for m in range(1, 11)),
            "monthly_totals_2026": sum(MP["2026"][m]["n"] for m in range(1, 11)),
            "nd_sector_pct": [nd_nat["2025"]["sector_nd_pct"], nd_nat["2026"]["sector_nd_pct"]],
            "lag_median": [lag_overall["2025"]["median"], lag_overall["2026"]["median"]],
            "lag_p90": [lag_overall["2025"]["p90"], lag_overall["2026"]["p90"]],
            "region_nd_direction_up_down_same": [up, down, same],
        },
    },
    "region_rankings": {"sector_nd_2026": reg_sorted_sector, "tariff_nd_2026": reg_sorted_tariff},
    "checks": {"total": len(checks), "passed": sum(1 for c in checks if c["pass"]),
               "failed": sum(1 for c in checks if not c["pass"])},
}
if results["checks"]["failed"]:
    print("WARNING: some checks failed:", [c["id"] for c in checks if not c["pass"]][:20])

with open(os.path.join(OUT, "stage2_it_results.json"), "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=1)

check_obj = {
    "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
    "total": len(checks),
    "passed": sum(1 for c in checks if c["pass"]),
    "failed": sum(1 for c in checks if not c["pass"]),
    "assertions": checks,
}
with open(os.path.join(OUT, "stage2_it_check.json"), "w", encoding="utf-8") as f:
    json.dump(check_obj, f, ensure_ascii=False, indent=1)

print("TOTAL", len(checks), "PASS", check_obj["passed"], "FAIL", check_obj["failed"])
for fn in ["it_monthly_panel_2025_2026.csv", "it_region_panel_2025_2026.csv", "it_snapshot_revision_panel.csv",
           "it_snapshot_month_decomposition_panel.csv", "it_nd_structure_panel.csv",
           "it_semestral_funnel_panel.csv", "it_esaw_panel_2008_2024.csv",
           "stage2_it_results.json", "stage2_it_check.json"]:
    p = os.path.join(OUT, fn)
    print(fn, os.path.getsize(p), sha256(p)[:16])
