# -*- coding: utf-8 -*-
"""Parse all pages of INAIL national monthly PDF (Oct 2026) into rows and print summary."""
import os, re, json
import fitz

BASE = os.path.dirname(os.path.abspath(__file__))
C = os.path.join(BASE, "_cache")


def parse_page_rows(page):
    """Return list of (label, [4 ints]) from a monthly table page text."""
    text = page.get_text()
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


doc = fitz.open(os.path.join(C, "it_inail_tab_naz_Ott2026.pdf"))
for i in range(2, 20):
    rows = parse_page_rows(doc[i])
    first = doc[i].get_text().splitlines()[0][:80]
    print("=" * 10, "page", i + 1, first, "rows", len(rows))
    for lab, nums in rows:
        print("   ", lab[:60], "|", nums)
doc.close()
