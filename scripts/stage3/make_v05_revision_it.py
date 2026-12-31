# -*- coding: utf-8 -*-
"""Build v0.5 revision files for the Italy INAIL Epidemiology and Health
manuscript after the 31 December 2026 editorial letter "Manuscript Revision
and re-registration" (no split tables; one table number per individual table;
items above the 7 tables-and-figures limit may go to supplementary material).

Reads the frozen v0.4 sources and writes new v0.5 files only. No value or
claim in the manuscript is changed; only table numbering, table placement
and the corresponding in-text references change.

Outputs (in 论文流水线/阶段3-B-意大利INAIL月度申报测量审计):
  Manuscript_draft_v0.5.md
  STROBE_checklist_en_v5_Italy.md
  Supplementary_Tables_S1_S9_Italy.md
  Title_Page_EH_v0.6.md
  Cover_Letter_EH_v0.5.md
  _src/round029_italy/stage3/make_v05_revision_it_result.json (in HERE)
"""
import hashlib
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2] / "阶段3-B-意大利INAIL月度申报测量审计"


def sha256_text(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def rep_once(text: str, old: str, new: str, label: str) -> str:
    n = text.count(old)
    if n != 1:
        raise SystemExit(f"replacement {label!r}: expected 1 match, got {n}")
    return text.replace(old, new)


def rep_n(text: str, old: str, new: str, n_expected: int, label: str) -> str:
    n = text.count(old)
    if n != n_expected:
        raise SystemExit(f"replacement {label!r}: expected {n_expected} matches, got {n}")
    return text.replace(old, new)


def main():
    src_md = ROOT / "Manuscript_draft_v0.4.md"
    lines = src_md.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 293, len(lines)

    # ---------------- manuscript v0.5 ----------------
    pre = "\n".join(lines[:164]) + "\n"
    # in-text table renumbering and supplementary references (all within L1-164)
    pre = rep_once(pre, "the snapshot identity in Table 2 Panel A does not depend on this",
                   "the snapshot identity in Table 2 does not depend on this", "L43")
    pre = rep_once(pre, "(Table 2, panel A)", "(Table 2)", "L77")
    pre = rep_once(pre, "(Table 4, panel B; Figure 2D)", "(Supplementary Table S6; Figure 2D)", "L99a")
    pre = rep_once(pre, "(the 2020 value of 42.05% is an outlier; Table 4)",
                   "(the 2020 value of 42.05% is an outlier; Supplementary Table S6)", "L99b")
    pre = rep_once(pre, "(Table 4, panel A)", "(Table 5)", "L95")
    # renumber from the highest old number downward so newly created references are not re-renumbered
    pre = rep_once(pre, "(Table 3)", "(Table 4)", "L89")
    pre = rep_once(pre, "(Table 2, panel B)", "(Table 3)", "L83")
    pre = rep_once(pre, "(Figure 2B)", "(Figure 2B; Supplementary Table S9)", "L91")
    pre = rep_n(pre, "Supplementary Table S7", "Supplementary Table S8", 2, "S7->S8")

    t1 = lines[164:184]
    t2old = lines[184:219]
    t3old = lines[219:248]
    t4old = lines[248:284]
    figs = lines[284:]
    assert t1[0] == "## Tables" and t1[2].startswith("### Table 1.")
    assert t2old[0].startswith("### Table 2.") and t2old[2] == "**Panel A. Snapshot revision decomposition**"
    assert t2old[17] == "**Panel B. Reporting lag distribution**"
    assert t3old[0].startswith("### Table 3.") and t3old[2] == "**Panel A. National level and management branches**"
    assert t3old[17] == "**Panel B. Regional distribution, 2026**"
    assert t4old[0].startswith("### Table 4.") and t4old[2] == "**Panel A. 2025 semestral declarations by year of occurrence**"
    assert t4old[24] == "**Panel B. Eurostat ESAW, Italy, selected years**"
    assert figs[0] == "### Figure legends"

    table1 = t1[0:]            # "## Tables", blank, Table 1 heading, 13 table lines, blank, note, blank
    table2A = t2old[4:16]
    table2B = t2old[19:32]
    table3A = t3old[4:16]
    table3B = t3old[19:26]
    table4A = t4old[4:23]
    note2old = t2old[33]
    note3old = t3old[27]
    note4old = t4old[34]

    assert note2old.startswith("Note: Panel A: backfill to January-September")
    assert " Panel B: lag is the protocol date minus the accident date in days." in note2old
    note2_a, note2_b = note2old.split(" Panel B: ", 1)
    assert note2_b == "lag is the protocol date minus the accident date in days."
    note2 = note2_a.replace("Note: Panel A: ", "Note: ", 1)
    note2 = "Note: B" + note2[len("Note: b"):]
    note3 = "Note: Lag is the protocol date minus the accident date in days."

    # split Table 3 note into Table 4 note and Supplementary Table S9 note
    frag_g = "Within Gestione I, the accident-month sector ND share in 2026 rose from 15.94% in January to 43.83% in October (October 2025: 39.74%)."
    frag_region = "The sector ND share rose in 13 regions and fell in 7 between 2025 and 2026."
    frag_med = ("Panel B medians are across the 20 regions (mean of the two middle order statistics), "
                "while the last two rows are pooled shares after excluding Lombardy, or Lombardy, "
                "Emilia Romagna and Veneto, from the national total. "
                "The 2025 sector ND median was 37.03% and the 2025 pooled shares were 37.09% (all), "
                "37.39% (excluding Lombardy) and 38.32% (excluding the top three regions). "
                + frag_region + " " + frag_g)
    assert frag_med in note3old, note3old
    note4 = note3old.replace(frag_med, frag_g)
    note4 = note4.replace("Panel B medians", "Medians")
    assert "Panel B" not in note4 and frag_g in note4
    note_s9 = ("Note: Medians are across the 20 regions (mean of the two middle order statistics), "
               "while the last two rows are pooled shares after excluding Lombardy, or Lombardy, "
               "Emilia Romagna and Veneto, from the national total. "
               "The 2025 sector ND median was 37.03% and the 2025 pooled shares were 37.09% (all), "
               "37.39% (excluding Lombardy) and 38.32% (excluding the top three regions). "
               + frag_region)
    assert "Gestione I = Industria e Servizi" in note4

    # split Table 4 note into Table 5 note and Supplementary Table S6 note
    assert note4old.startswith("Note: Panel A: values from INAIL semestral tables")
    assert " Panel B: Eurostat ESAW tables" in note4old
    note5_a, esaw_b = note4old.split(" Panel B: ", 1)
    note5 = note5_a.replace("Note: Panel A: ", "Note: ", 1)
    note5 = "Note: V" + note5[len("Note: v"):]
    esaw_b = esaw_b.replace("Full annual series are in Supplementary Table S5.", "").strip()
    assert "Full annual series" not in esaw_b
    note_s6 = "Note: " + esaw_b
    assert note_s6.startswith("Note: Eurostat ESAW tables")

    new_tables = [
        "### Table 2. Snapshot revision decomposition between the September and October snapshots, 2025 and 2026",
        "",
        *table2A,
        "",
        note2,
        "",
        "### Table 3. Reporting lag distribution, 2025 and 2026",
        "",
        *table2B,
        "",
        note3,
        "",
        "### Table 4. Non-determinate classification shares by management branch, 2025 and 2026",
        "",
        *table3A,
        "",
        note4,
        "",
        "### Table 5. 2025 semestral approval funnel by year of occurrence",
        "",
        *table4A,
        "",
        note5,
        "",
    ]
    figs_new = list(figs)
    figs_text = "\n".join(figs_new)
    assert "Supplementary Table S5" not in figs_text

    md_v05 = pre + "\n".join(table1) + "\n" + "\n".join(new_tables) + "\n" + figs_text + "\n"
    # no split-table markers remain anywhere in the manuscript
    for bad in ("Table 1A", "Table 1B", "Table 2A", "Table 2B", "Table 3A", "Table 3B",
                "Table 4A", "Table 4B", "Table 5A", "Table 5B", "Table 2, panel", "Table 2, Panel",
                "Table 3, panel", "Table 4, panel", "**Panel "):
        if bad in md_v05:
            raise SystemExit(f"forbidden marker after revision: {bad!r}")
    # exact section checks
    tab_nums = re.findall(r"^### Table (\d+)\.", md_v05, re.M)
    assert tab_nums == ["1", "2", "3", "4", "5"], tab_nums
    assert "### Figure legends" in md_v05
    assert md_v05.count("## Tables") == 1
    # no reference to removed content
    assert "Table 2, panel A" not in md_v05 and "Table 2, panel B" not in md_v05
    assert "Table 3, panel A" not in md_v05 and "Table 4, panel A" not in md_v05
    assert "Table 4, panel B" not in md_v05
    assert "Supplementary Table S6" in md_v05 and "Supplementary Table S8" in md_v05
    assert "Supplementary Table S9" in md_v05

    md_path = ROOT / "Manuscript_draft_v0.5.md"
    md_path.write_text(md_v05, encoding="utf-8", newline="\n")
    md05_lines = md_v05.splitlines()
    line_no = {l: i + 1 for i, l in enumerate(md05_lines)}
    t_start = line_no["## Tables"]
    fig_start = line_no["### Figure legends"]
    tab_note_end = fig_start - 1
    while md05_lines[tab_note_end - 1].strip() == "":
        tab_note_end -= 1
    tab_range = f"{t_start}-{tab_note_end}"
    fig_range = f"{fig_start}-{len(md05_lines)}"

    # ---------------- supplementary v0.5 (S1-S9, no letter suffixes) ----------------
    sup_old = (ROOT / "Supplementary_Tables_S1_S7_Italy.md").read_text(encoding="utf-8")
    sup = sup_old
    sup = rep_once(sup, "# Supplementary Tables S1-S7: Italian work accident declaration measurement audit, 2025-2026",
                   "# Supplementary Tables S1-S9: Italian work accident declaration measurement audit, 2025-2026",
                   "sup title")
    old_lead = ("> Companion to Manuscript_draft_v0.1.md (Epidemiology and Health, Original Article). "
                "All values are derived from the 36 frozen source files listed in S7. Generated on 30 December 2026 by "
                "`_src/round029_italy/stage3/build_supplementary_it.py`.")
    new_lead = ("> Companion to Manuscript_draft_v0.5.md (Epidemiology and Health, Original Article). "
                "All values are derived from the 36 frozen source files listed in S8. Tables S1-S7 were generated on "
                "30 December 2026 by `_src/round029_italy/stage3/build_supplementary_it.py` and renumbered without "
                "letter suffixes on 31 December 2026; Table S9 was added on 31 December 2026 from the same frozen panel.")
    sup = rep_once(sup, old_lead, new_lead, "sup lead")
    # renumber headings from highest to lowest to avoid collisions
    for old, new, lab in (
        ("## Table S7. Frozen source files (36 files)", "## Table S8. Frozen source files (36 files)", "S7->S8"),
        ("## Table S6. Regional monthly panel, 20 regions, 2025 and 2026", "## Table S7. Regional monthly panel, 20 regions, 2025 and 2026", "S6->S7"),
        ("## Table S5. Eurostat ESAW panel for Italy, 2008-2024", "## Table S6. Eurostat ESAW panel for Italy, 2008-2024", "S5->S6"),
        ("## Table S4. Semestral approval funnel panel, 2021-2025", "## Table S5. Semestral approval funnel panel, 2021-2025", "S4->S5"),
        ("## Table S3. Non-determinate (ND) structure panel", "## Table S4. Non-determinate (ND) structure panel", "S3->S4"),
        ("## Table S2b. Snapshot month decomposition panel", "## Table S3. Snapshot month decomposition panel", "S2b->S3"),
        ("## Table S2a. Snapshot revision panel, 2025 and 2026", "## Table S2. Snapshot revision panel, 2025 and 2026", "S2a->S2"),
    ):
        sup = rep_once(sup, old, new, lab)
    if re.search(r"Table S\d+[a-z]\.", sup):
        raise SystemExit("letter-suffixed supplementary table still present")
    # append S6 note (Eurostat definitions / ratio / outlier, moved from old Table 4 Panel B note)
    s7_marker = "## Table S7. Regional monthly panel, 20 regions, 2025 and 2026"
    assert s7_marker in sup
    sup = sup.replace(s7_marker, note_s6 + "\n\n" + s7_marker, 1)
    # append S9 (regional distribution summary, moved from old Table 3 Panel B)
    s9_block = (
        "## Table S9. Regional distribution summary, 2026\n\n"
        + "\n".join(table3B) + "\n\n" + note_s9 + "\n"
    )
    sup = sup.rstrip("\n") + "\n\n" + s9_block
    for bad in ("Table S2a", "Table S2b"):
        if bad in sup:
            raise SystemExit(f"stale supplementary label {bad}")
    sup_path = ROOT / "Supplementary_Tables_S1_S9_Italy.md"
    sup_path.write_text(sup, encoding="utf-8", newline="\n")

    # ---------------- STROBE v5 ----------------
    st_old = (ROOT / "STROBE_checklist_en_v4_Italy.md").read_text(encoding="utf-8")
    st = st_old
    old_hdr = ("> Manuscript: Manuscript_draft_v0.4.md (293 lines, SHA-256 "
               "8c8dba4fa8da79b2989e37ba96c31b8bf2e3b896477ea94ea8cf41bbf2cd3548). Line numbers refer to that file. Date: 30 December 2026.")
    if old_hdr not in st:
        raise SystemExit("STROBE header mismatch")
    new_hdr = (f"> Manuscript: Manuscript_draft_v0.5.md ({len(md05_lines)} lines, SHA-256 {sha256_text(md_v05)}). "
               "Line numbers refer to that file. Date: 31 December 2026.")
    st = st.replace(old_hdr, new_hdr, 1)
    st = rep_once(st, "Structured abstract 235 words (limit 250)", "Structured abstract 249 words (limit 250)", "strobe abs")
    st = rep_n(st, "Tables 1-4", "Tables 1-5", 3, "strobe tables 1-4")
    st = rep_once(st, "Tables 2-3", "Tables 2-4", "strobe tables 2-3")
    st = rep_once(st, "Table 3 note", "Table 4 note", "strobe table3 note")
    st = rep_once(st, "NA cells marked in Table 3", "NA cells marked in Table 4", "strobe NA table3")
    st = rep_once(st, "Supplementary Tables S1-S7", "Supplementary Tables S1-S9", "strobe supp S1-S7")
    st = rep_once(st, "37; 69-73; 165-282", f"37; 69-73; {tab_range}", "strobe table range")
    st = rep_once(st, "Figure legends (lines 285-293)", f"Figure legends (lines {fig_range})", "strobe fig range")
    for bad in ("Tables 1-4", "Tables 2-3", "Table 3 note", "S1-S7", "Manuscript_draft_v0.4.md"):
        if bad in st:
            raise SystemExit(f"stale STROBE marker {bad}")
    st_path = ROOT / "STROBE_checklist_en_v5_Italy.md"
    st_path.write_text(st, encoding="utf-8", newline="\n")

    # ---------------- Title Page v0.6 ----------------
    tp_old = (ROOT / "Title_Page_EH_v0.5.md").read_text(encoding="utf-8")
    tp = tp_old
    tp = rep_once(tp, "4 tables and 2 figures (combined limit 7)", "5 tables and 2 figures (combined limit 7)", "tp tables")
    tp = rep_once(tp, "Supplementary Tables S1-S7", "Supplementary Tables S1-S9", "tp supp")
    tp = rep_once(tp, "Supplementary Table S7", "Supplementary Table S8", "tp S7")
    tp = rep_once(tp, "STROBE_checklist_en_v4_Italy.md", "STROBE_checklist_en_v5_Italy.md", "tp strobe")
    tp = rep_once(tp, "main text 3,493 words", "main text 3,488 words", "tp words")
    tp_path = ROOT / "Title_Page_EH_v0.6.md"
    tp_path.write_text(tp, encoding="utf-8", newline="\n")

    # ---------------- Cover Letter v0.5 ----------------
    cl_old = (ROOT / "Cover_Letter_EH_v0.4.md").read_text(encoding="utf-8")
    cl = cl_old
    cl = rep_once(cl, "30 December 2026", "31 December 2026", "cl date")
    cl = rep_once(cl, "**Re: Original Article (methods paper) submission, \"Snapshot revisions, reporting lags and classification gaps in Italian work accident declarations, 2025-2026: a measurement audit\"**",
                  "**Re: Revised submission (re-registration of manuscript 20260972), Original Article (methods paper), \"Snapshot revisions, reporting lags and classification gaps in Italian work accident declarations, 2025-2026: a measurement audit\"**",
                  "cl re")
    cl = rep_once(cl,
                  "I am submitting the manuscript \"Snapshot revisions, reporting lags and classification gaps in Italian work accident declarations, 2025-2026: a measurement audit\" for consideration as an Original Article (methods paper) in Epidemiology and Health.",
                  "I am re-submitting, as a revised re-registration of manuscript 20260972, the manuscript \"Snapshot revisions, reporting lags and classification gaps in Italian work accident declarations, 2025-2026: a measurement audit\" for consideration as an Original Article (methods paper) in Epidemiology and Health.",
                  "cl first")
    anchor = "**Why the article is a valuable addition.**"
    rev_par = ("**Revision for re-registration.** This revised manuscript responds to the editorial letter of 31 December 2026 "
               "(Manuscript Revision and re-registration). Following the journal rule that split tables are not permitted and that "
               "each individual table must carry a single table number, the former Table 2 Panel A and Panel B are now Table 2 and "
               "Table 3, the former Table 3 Panel A is now Table 4, and the former Table 4 Panel A is now Table 5. The former "
               "Table 3 Panel B is supplied as Supplementary Table S9, and the former Table 4 Panel B is covered by Supplementary "
               "Table S6, which lists the full 2008-2024 Eurostat ESAW series. The main text therefore contains five single-numbered "
               "tables and two figures, seven tables and figures in total within the journal limit, and no table or figure number "
               "carries a letter suffix. No number, analysis, conclusion, authorship or disclosure changed; the two items moved to "
               "the supplementary material are unchanged in content.\n")
    if anchor not in cl:
        raise SystemExit("cover anchor missing")
    cl = cl.replace(anchor, rev_par + "\n" + anchor, 1)
    cl = rep_once(cl,
                  "**Previous interactions with the journal and submission details.** This is the first submission of this work to Epidemiology and Health, and there have been no previous interactions about this manuscript.",
                  "**Previous interactions with the journal and submission details.** This manuscript was first submitted as manuscript 20260972 on 30 December 2026 and was returned for revision and re-registration on 31 December 2026 with no peer review. This revised submission follows that editorial letter; no other previous interactions about this manuscript have occurred.",
                  "cl prev")
    cl = rep_n(cl, "Supplementary Tables S1-S7", "Supplementary Tables S1-S9", 2, "cl supp")
    cl = rep_once(cl, "4 tables and 2 figures (combined limit 7)", "5 tables and 2 figures (combined limit 7)", "cl tables")
    cl = rep_once(cl, "main text of 3,493 words", "main text of 3,488 words", "cl words")
    cl_path = ROOT / "Cover_Letter_EH_v0.5.md"
    cl_path.write_text(cl, encoding="utf-8", newline="\n")

    # ---------------- summary JSON ----------------
    def wc(seg: str) -> int:
        return len(seg.split())
    intro_pos = md_v05.index("## Introduction")
    ack_pos = md_v05.index("## Acknowledgements")
    seg = md_v05[intro_pos:ack_pos]
    seg_r = re.search(r"## Introduction\b(.*?)\n## Acknowledgements\b", md_v05, re.S).group(1)
    no_head = re.sub(r"(?m)^#{1,4} .*$", "", seg)
    abs_pos = md_v05.index("## Abstract")
    abstract = md_v05[abs_pos:intro_pos]
    abs_text = " ".join(re.findall(r"^\*\*(?:Objectives|Methods|Results|Conclusions)\*\*\s*(.+)$", abstract, re.M))
    km = re.search(r"## Key Message\s*\n(.*?)\n## Introduction", md_v05, re.S).group(1)
    tab_note_end_line = tab_note_end
    summary = {
        "generated": "2026-12-31",
        "reason": "Editorial letter 2026-12-31 [Epidemiology and Health] Manuscript Revision and re-registration: no split tables; single table number per individual table; excess tables/figures may go to supplementary material",
        "sources_v04": {
            "Manuscript_draft_v0.4.md": sha256_file(src_md),
            "STROBE_checklist_en_v4_Italy.md": sha256_file(ROOT / "STROBE_checklist_en_v4_Italy.md"),
            "Supplementary_Tables_S1_S7_Italy.md": sha256_file(ROOT / "Supplementary_Tables_S1_S7_Italy.md"),
            "Title_Page_EH_v0.5.md": sha256_file(ROOT / "Title_Page_EH_v0.5.md"),
            "Cover_Letter_EH_v0.4.md": sha256_file(ROOT / "Cover_Letter_EH_v0.4.md"),
        },
        "outputs": {
            "Manuscript_draft_v0.5.md": {"lines": len(md05_lines), "bytes": md05_bytes(md_v05), "sha256": sha256_text(md_v05),
                                         "abstract_words": len(abs_text.split()), "key_message_words": len(km.split()),
                                         "main_text_words_incl_headings": wc(seg_r), "main_text_words_excl_headings": wc(no_head),
                                         "tables": tab_nums, "figures": ["1", "2"],
                                         "tables_section_lines": tab_range, "figure_legends_lines": fig_range},
            "STROBE_checklist_en_v5_Italy.md": {"lines": len(st.splitlines()), "bytes": md05_bytes(st), "sha256": sha256_text(st)},
            "Supplementary_Tables_S1_S9_Italy.md": {"lines": len(sup.splitlines()), "bytes": md05_bytes(sup), "sha256": sha256_text(sup),
                                                     "tables": re.findall(r"^## Table (S\d+)\.", sup, re.M)},
            "Title_Page_EH_v0.6.md": {"lines": len(tp.splitlines()), "bytes": md05_bytes(tp), "sha256": sha256_text(tp)},
            "Cover_Letter_EH_v0.5.md": {"lines": len(cl.splitlines()), "bytes": md05_bytes(cl), "sha256": sha256_text(cl)},
        },
    }
    (HERE / "make_v05_revision_it_result.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(summary["outputs"], ensure_ascii=False, indent=1))
    return 0


def md05_bytes(s: str) -> int:
    return len(s.encode("utf-8"))


if __name__ == "__main__":
    sys.exit(main())
