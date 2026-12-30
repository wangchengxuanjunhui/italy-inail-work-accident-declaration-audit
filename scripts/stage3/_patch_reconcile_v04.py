# -*- coding: utf-8 -*-
"""Patch copied reconcile_stage3_v04_numbers_it.py from the v0.3 text to v0.4."""
import pathlib

b = pathlib.Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round029_italy\stage3")
p = b / "reconcile_stage3_v04_numbers_it.py"
t = p.read_text(encoding="utf-8")

reps = [
    ("Manuscript_draft_v0.3.md", "Manuscript_draft_v0.4.md"),
    ("stage3_v03_numbers_reconciliation.json", "stage3_v04_numbers_reconciliation.json"),
    ("Numbers_traceability_stage3_v03_Italy.md", "Numbers_traceability_stage3_v04_Italy.md"),
    ("Italy stage-3 v0.3 manuscript", "Italy stage-3 v0.4 manuscript"),
    ('"Abstract 249 words, Key Message 93, main text 3487/3434 within limits",\n        abs_words == 249 and km_words == 93 and len(seg.split()) == 3487 and len(no_head.split()) == 3434,',
     '"Abstract 249 words, Key Message 93, main text 3493/3440 within limits",\n        abs_words == 249 and km_words == 93 and len(seg.split()) == 3493 and len(no_head.split()) == 3440,'),
    ('Title_Page_EH_v0.3.md', 'Title_Page_EH_v0.4.md'),
    ('STROBE_checklist_en_v3_Italy.md', 'STROBE_checklist_en_v4_Italy.md'),
    ('main text 3,487 words', 'main text 3,493 words'),
]
for a, c in reps:
    assert a in t, a[:50]
    t = t.replace(a, c)

k_block = '''    # ---------- K. Gate B v2 revisions (v0.4) ----------
    add("K_v04_revisions", "Table 2 note January-August layer sign corrected",
        "The January-August layer is archive records declared in October with accident months January-August minus the January-August snapshot increment." in tables_md
        and "The January-August layer is the January-August snapshot increment minus" not in tables_md)
    add("K_v04_revisions", "residual layer arithmetic with corrected direction 292-202=90 and 244-168=76",
        sr["2026"]["jan_aug_zip_backfill"] - sr["2026"]["jan_aug_snapshot_increment"] == 90
        and sr["2025"]["jan_aug_zip_backfill"] - sr["2025"]["jan_aug_snapshot_increment"] == 76
        and sr["2026"]["sep_diff"] + (sr["2026"]["jan_aug_zip_backfill"] - sr["2026"]["jan_aug_snapshot_increment"]) == sr["2026"]["zip_minus_snapshot"]
        and sr["2025"]["sep_diff"] + (sr["2025"]["jan_aug_zip_backfill"] - sr["2025"]["jan_aug_snapshot_increment"]) == sr["2025"]["zip_minus_snapshot"])
    add("K_v04_revisions", "pending fatal sentence clarified and old ambiguous phrase removed",
        "the 2025 fatal count also included 23 pending cases that may later be recognised" in body
        and "the 2025 count includes 23 pending fatal cases" not in md)
    add("K_v04_revisions", "lag sensitivity sentence narrowed",
        "left the median, percentiles and maximum unchanged" in body
        and "changed none of these summary values" not in md)
    add("K_v04_revisions", "published rates promise removed from Methods A6",
        "and published rates for Italy" not in body and "female shares for Italy in 2008-2024" in body)
    add("K_v04_revisions", "API period and region coverage justification present in Methods",
        "The API returned data only for October 2026 and October 2025; the six extracts covered Lombardy in both months and Veneto, Campania, Piemonte and Lazio in 2026, spanning northern, central and southern Italy." in body)
    add("K_v04_revisions", "ND pending classification softened with test caveat",
        "may reflect pending classification" in body
        and "although ND status was not cross-tabulated with pending cases" in body)
    add("K_v04_revisions", "API ND sentence softened and R1-R8 cross-reference and scope sentence present",
        "should likewise be read with the management branch and extraction month in mind" in body
        and "reported in the corresponding Results sections" in body
        and "The same checks apply to other administrative injury series." in body)
    add("K_v04_revisions", "STROBE v4 header matches v0.4 hash",
        (S3 / "STROBE_checklist_en_v4_Italy.md").exists()
        and "Manuscript_draft_v0.4.md (293 lines, SHA-256 " + hashlib.sha256(md_path.read_bytes()).hexdigest() + ")" in
        (S3 / "STROBE_checklist_en_v4_Italy.md").read_text(encoding="utf-8"))
    add("K_v04_revisions", "Title Page v0.4 metrics match v0.4 word counts",
        (S3 / "Title_Page_EH_v0.4.md").exists()
        and "main text 3,493 words" in (S3 / "Title_Page_EH_v0.4.md").read_text(encoding="utf-8")
        and "STROBE_checklist_en_v4_Italy.md" in (S3 / "Title_Page_EH_v0.4.md").read_text(encoding="utf-8"))

    passed = sum(1 for c in checks if c["ok"])'''
old = '    passed = sum(1 for c in checks if c["ok"])'
assert t.count(old) == 1
t = t.replace(old, k_block)
p.write_text(t, encoding="utf-8", newline="\n")
print("patched", len(t))
