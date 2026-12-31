# -*- coding: utf-8 -*-
"""Create reconcile_stage3_v05_numbers_it.py from the frozen v0.4 script by
targeted, asserted replacements (table renumbering after the 2026-12-31 E&H
editorial revision request)."""
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
src = (HERE / "reconcile_stage3_v04_numbers_it.py").read_text(encoding="utf-8")


def rep1(s, old, new, label, count=1):
    n = s.count(old)
    if n != count:
        raise SystemExit(f"{label}: expected {count}, got {n}")
    return s.replace(old, new)


s = src
s = rep1(s, '"""Numeric reconciliation for Italy stage-3 v0.1 E&H manuscript."""',
         '"""Numeric reconciliation for Italy stage-3 v0.5 E&H manuscript (revised 31 Dec 2026)."""', "docstring")
s = rep1(s, '    md_path = S3 / "Manuscript_draft_v0.4.md"\n    md = md_path.read_text(encoding="utf-8")',
         '    md_path = S3 / "Manuscript_draft_v0.5.md"\n    md = md_path.read_text(encoding="utf-8")\n'
         '    sup_md = (S3 / "Supplementary_Tables_S1_S9_Italy.md").read_text(encoding="utf-8")', "md path")
s = rep1(s,
         '    add("A_structure", "4 tables and 2 figures (6 <= 7 combined limit)",\n'
         '        tab_nums == ["1", "2", "3", "4"] and fig_cap_nums == ["1", "2"], (tab_nums, fig_cap_nums))',
         '    add("A_structure", "5 tables and 2 figures (7 <= 7 combined limit)",\n'
         '        tab_nums == ["1", "2", "3", "4", "5"] and fig_cap_nums == ["1", "2"], (tab_nums, fig_cap_nums))\n'
         '    add("A_structure", "no split-table or letter-suffixed table reference in main file",\n'
         '        not re.search(r"Table\\s*\\d+[A-Za-z]\\b", md) and "Panel A" not in body and "panel A" not in body\n'
         '        and "Panel B" not in body and "panel B" not in body)', "tables limit")
s = rep1(s,
         '    add("A_structure", "supplementary table S7 referenced", "Supplementary Table S7" in body)',
         '    add("A_structure", "supplementary tables S6, S8 and S9 referenced in body",\n'
         '        "Supplementary Table S6" in body and "Supplementary Table S8" in body and "Supplementary Table S9" in body)', "supp refs")

# ---------- D block: add t3 (lag) definition and switch lag loop to t3 ----------
s = rep1(s,
         '    # ---------- D. Table 2 snapshot + lags ----------\n'
         '    t2 = md[md.index("### Table 2."):md.index("### Table 3.")]',
         '    # ---------- D. Table 2 snapshot + Table 3 lags ----------\n'
         '    t2 = md[md.index("### Table 2."):md.index("### Table 3.")]\n'
         '    t3 = md[md.index("### Table 3."):md.index("### Table 4.")]', "t3 def")
# the lag loop is the second regex search using "t2, re.M" in the D block
old_search = '        mm = re.search(r"^\\|\\s*" + re.escape(label) + r"\\s*\\|\\s*([-\\d,\\.]+)\\s*\\|\\s*([-\\d,\\.]+)\\s*\\|", t2, re.M)'
assert s.count(old_search) == 2, s.count(old_search)
first = s.index(old_search)
second = s.index(old_search, first + 1)
s = s[:second] + old_search.replace(", t2, re.M)", ", t3, re.M)") + s[second + len(old_search):]
s = rep1(s, 'add("D_table2", "panel A snapshot rows match stage2 results", ok_snap, det[:280])',
         'add("D_table2", "Table 2 snapshot rows match stage2 results", ok_snap, det[:280])', "d snap label")
s = rep1(s, 'add("D_table2", "panel B lag rows match stage2 results", ok_lag, det[:280])',
         'add("D_table2", "Table 3 lag rows match stage2 results", ok_lag, det[:280])', "d lag label")

# ---------- E block: rename t3 -> t4 within E section, fix labels, add S9 checks ----------
e_start = s.index("    # ---------- E. Table 3 ND ----------")
f_start = s.index("    # ---------- F. Table 4 funnel + ESAW ----------")
e_block = s[e_start:f_start]
e_block = rep1(e_block, "    # ---------- E. Table 3 ND ----------\n    t3 = md[md.index(\"### Table 3.\"):md.index(\"### Table 4.\")]",
               "    # ---------- E. Table 4 ND ----------\n    t4 = md[md.index(\"### Table 4.\"):md.index(\"### Table 5.\")]", "e block header")
e_block = re.sub(r"\bt3\b", "t4", e_block)
e_block = rep1(e_block, 'add("E_table3", "panel A national/gestione rows match stage2 results", ok_nd, det[:280])',
               'add("E_table3", "Table 4 national/gestione rows match stage2 results", ok_nd, det[:280])', "e label")
extra_e = (
    '    add("E_table3", "Supplementary Table S9 holds regional distribution summary with min/max/median values",\n'
    '        "## Table S9. Regional distribution summary, 2026" in sup_md\n'
    '        and all(x in sup_md for x in ["25.34 (Valle D\'Aosta)", "48.25 (Basilicata)", "37.71", "31.70 (Campania)",\n'
    '                                       "49.37 (Trentino Alto Adige)", "37.33", "7.27 (Puglia)", "12.17 (Calabria)", "9.22",\n'
    '                                       "38.12", "38.51"]))\n'
)
marker = '    # API ND ranges\n'
if marker not in e_block:
    raise SystemExit("E API marker missing")
e_block = e_block.replace(marker, extra_e + marker, 1)
s = s[:e_start] + e_block + s[f_start:]

# ---------- F block: t4 -> t5, Table 5 slice, labels ----------
f_start = s.index("    # ---------- F. Table 4 funnel + ESAW ----------")
g_start = s.index("    # ---------- G. narrative numbers against results ----------")
f_block = s[f_start:g_start]
f_block = rep1(f_block, "    # ---------- F. Table 4 funnel + ESAW ----------\n    t4 = md[md.index(\"### Table 4.\"):]",
               "    # ---------- F. Table 5 funnel + ESAW ----------\n"
               "    t5 = md[md.index(\"### Table 5.\"):md.index(\"### Figure legends\")]", "f header")
f_block = re.sub(r"\bt4\b", "t5", f_block)
f_block = f_block.replace("F_table4", "F_table5")
f_block = rep1(f_block, 'add("F_table5", "panel A funnel rows match semestral panel", ok_f, det[:280])',
               'add("F_table5", "Table 5 funnel rows match semestral panel", ok_f, det[:280])', "f label")
extra_f = (
    '    add("F_table5", "Supplementary Table S6 contains full ESAW 2008-2024 series and note",\n'
    '        "## Table S6. Eurostat ESAW panel for Italy, 2008-2024" in sup_md\n'
    '        and "| 2024 | 262818 |" in sup_md and "| 2008 | 503431 |" in sup_md\n'
    '        and "all declarations, including commuting accidents and statistical notifications" in sup_md)\n'
)
marker = '    # ---------- G. narrative numbers against results ----------'
f_block = f_block + extra_f
s = s[:f_start] + f_block + s[g_start:]

# ---------- G ----------
s = rep1(s, 'add("G_text", "ND Gestione I detail values appear in Table 3",',
         'add("G_text", "ND Gestione I detail values appear in Table 4",', "g label")

# ---------- J block ----------
s = rep1(s,
         '    add("J_v03_revisions", "Table 3 note records Gestione I monthly ND and October 2025 value",\n'
         '        "The sector ND share rose in 13 regions and fell in 7 between 2025 and 2026. Within Gestione I, the accident-month sector ND share in 2026 rose from 15.94% in January to 43.83% in October (October 2025: 39.74%)." in tables_md)',
         '    add("J_v03_revisions", "Table 4 note records Gestione I monthly ND and October 2025 value",\n'
         '        "Within Gestione I, the accident-month sector ND share in 2026 rose from 15.94% in January to 43.83% in October (October 2025: 39.74%)." in tables_md)\n'
         '    add("J_v03_revisions", "Table S9 note records regional direction 13 up 7 down",\n'
         '        "The sector ND share rose in 13 regions and fell in 7 between 2025 and 2026." in sup_md)', "J gestione note")
s = rep1(s,
         'add("J_v03_revisions", "Abstract 249 words, Key Message 93, main text 3493/3440 within limits",\n'
         '        abs_words == 249 and km_words == 93 and len(seg.split()) == 3493 and len(no_head.split()) == 3440,',
         'add("J_v03_revisions", "Abstract 249 words, Key Message 93, main text 3488/3435 within limits",\n'
         '        abs_words == 249 and km_words == 93 and len(seg.split()) == 3488 and len(no_head.split()) == 3435,', "J wordcount")
s = rep1(s,
         '    add("J_v03_revisions", "Table 4 note ratio definitions and 2020 female-share outlier note present",\n'
         '        "all declarations, including commuting accidents and statistical notifications" in tables_md\n'
         '        and "order-of-magnitude comparisons rather than incidence ratios" in tables_md\n'
         '        and "The 2020 female share of 42.05% is an outlier relative to 27.03% in 2019 and 27.57% in 2023" in tables_md)',
         '    add("J_v03_revisions", "Supplementary Table S6 note ratio definitions and 2020 female-share outlier note present",\n'
         '        "all declarations, including commuting accidents and statistical notifications" in sup_md\n'
         '        and "order-of-magnitude comparisons rather than incidence ratios" in sup_md\n'
         '        and "The 2020 female share of 42.05% is an outlier relative to 27.03% in 2019 and 27.57% in 2023" in sup_md)', "J esaw note")
s = rep1(s,
         '    add("J_v03_revisions", "STROBE v3 present and header matches v0.3 hash",\n'
         '        (S3 / "STROBE_checklist_en_v4_Italy.md").exists()\n'
         '        and "Manuscript_draft_v0.4.md (293 lines, SHA-256 " + hashlib.sha256(md_path.read_bytes()).hexdigest() + ")" in\n'
         '        (S3 / "STROBE_checklist_en_v4_Italy.md").read_text(encoding="utf-8"))',
         '    add("J_v03_revisions", "STROBE v5 present and header matches v0.5 hash",\n'
         '        (S3 / "STROBE_checklist_en_v5_Italy.md").exists()\n'
         '        and "Manuscript_draft_v0.5.md (" + str(len(md.splitlines())) + " lines, SHA-256 " + hashlib.sha256(md_path.read_bytes()).hexdigest() + ")" in\n'
         '        (S3 / "STROBE_checklist_en_v5_Italy.md").read_text(encoding="utf-8"))', "J strobe v5")
s = rep1(s,
         '    add("J_v03_revisions", "Title Page v0.3 metrics match v0.3 word counts",\n'
         '        (S3 / "Title_Page_EH_v0.4.md").exists()\n'
         '        and "Structured abstract 249 words" in (S3 / "Title_Page_EH_v0.4.md").read_text(encoding="utf-8")\n'
         '        and "Key Message 93 words" in (S3 / "Title_Page_EH_v0.4.md").read_text(encoding="utf-8")\n'
         '        and "main text 3,493 words" in (S3 / "Title_Page_EH_v0.4.md").read_text(encoding="utf-8"))',
         '    add("J_v03_revisions", "Title Page v0.6 metrics match v0.5 word counts",\n'
         '        (S3 / "Title_Page_EH_v0.6.md").exists()\n'
         '        and "Structured abstract 249 words" in (S3 / "Title_Page_EH_v0.6.md").read_text(encoding="utf-8")\n'
         '        and "Key Message 93 words" in (S3 / "Title_Page_EH_v0.6.md").read_text(encoding="utf-8")\n'
         '        and "main text 3,488 words" in (S3 / "Title_Page_EH_v0.6.md").read_text(encoding="utf-8")\n'
         '        and "5 tables and 2 figures" in (S3 / "Title_Page_EH_v0.6.md").read_text(encoding="utf-8")\n'
         '        and "Supplementary Tables S1-S9" in (S3 / "Title_Page_EH_v0.6.md").read_text(encoding="utf-8"))', "J title v6")

# ---------- K block ----------
s = rep1(s,
         '    add("K_v04_revisions", "STROBE v4 header matches v0.4 hash",\n'
         '        (S3 / "STROBE_checklist_en_v4_Italy.md").exists()\n'
         '        and "Manuscript_draft_v0.4.md (293 lines, SHA-256 " + hashlib.sha256(md_path.read_bytes()).hexdigest() + ")" in\n'
         '        (S3 / "STROBE_checklist_en_v4_Italy.md").read_text(encoding="utf-8"))',
         '    add("K_v04_revisions", "STROBE v5 header matches v0.5 hash (v0.5 reissue)",\n'
         '        (S3 / "STROBE_checklist_en_v5_Italy.md").exists()\n'
         '        and "Manuscript_draft_v0.5.md (" + str(len(md.splitlines())) + " lines, SHA-256 " + hashlib.sha256(md_path.read_bytes()).hexdigest() + ")" in\n'
         '        (S3 / "STROBE_checklist_en_v5_Italy.md").read_text(encoding="utf-8"))', "K strobe v5")
s = rep1(s,
         '    add("K_v04_revisions", "Title Page v0.4 metrics match v0.4 word counts",\n'
         '        (S3 / "Title_Page_EH_v0.4.md").exists()\n'
         '        and "main text 3,493 words" in (S3 / "Title_Page_EH_v0.4.md").read_text(encoding="utf-8")\n'
         '        and "STROBE_checklist_en_v4_Italy.md" in (S3 / "Title_Page_EH_v0.4.md").read_text(encoding="utf-8"))',
         '    add("K_v04_revisions", "Title Page v0.6 metrics match v0.5 word counts (v0.5 reissue)",\n'
         '        (S3 / "Title_Page_EH_v0.6.md").exists()\n'
         '        and "main text 3,488 words" in (S3 / "Title_Page_EH_v0.6.md").read_text(encoding="utf-8")\n'
         '        and "STROBE_checklist_en_v5_Italy.md" in (S3 / "Title_Page_EH_v0.6.md").read_text(encoding="utf-8"))\n'
         '    add("K_v05_revisions", "editorial letter 2026-12-31 fix: five single-numbered tables, no split tables",\n'
         '        tab_nums == ["1", "2", "3", "4", "5"] and "Table 2, panel" not in md and "Table 4, panel" not in md\n'
         '        and "**Panel " not in md and "### Table 5. 2025 semestral approval funnel" in md)\n'
         '    add("K_v05_revisions", "former Table 3 Panel B moved to Supplementary Table S9 and former Table 4 Panel B covered by Supplementary Table S6",\n'
         '        "| Indicator | Lowest | Highest | Median or national |" in sup_md\n'
         '        and "## Table S9. Regional distribution summary, 2026" in sup_md\n'
         '        and "Supplementary Table S6; Figure 2D" in body\n'
         '        and "Supplementary Table S9" in body)', "K title v6")

# ---------- outputs ----------
s = rep1(s, '"datetime": "2026-12-30",', '"datetime": "2026-12-31",', "datetime")
s = rep1(s, 'stage3_v04_numbers_reconciliation.json', 'stage3_v05_numbers_reconciliation.json', "json out", count=2)
s = rep1(s, 'Numbers_traceability_stage3_v04_Italy.md', 'Numbers_traceability_stage3_v05_Italy.md', "md out")
s = rep1(s, 'lines = ["# Numeric traceability: Italy stage-3 v0.4 manuscript", "",', 'lines = ["# Numeric traceability: Italy stage-3 v0.5 manuscript", "",', "out title")
s = rep1(s, 'f"- Manuscript: `Manuscript_draft_v0.4.md` (SHA-256 `{summary[\'manuscript_sha256\'][:16]}…`)",', 'f"- Manuscript: `Manuscript_draft_v0.5.md` (SHA-256 `{summary[\'manuscript_sha256\'][:16]}…`)",', "out manuscript")
s = rep1(s, 'f"- Date: 2026-12-30",', 'f"- Date: 2026-12-31",', "out date")

out = HERE / "reconcile_stage3_v05_numbers_it.py"
out.write_text(s, encoding="utf-8")
print("written", out, len(s))
