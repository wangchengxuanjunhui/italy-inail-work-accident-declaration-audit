# -*- coding: utf-8 -*-
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round029_italy\stage3")
from eh_sys import Sess

PKG = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-B-意大利INAIL月度申报测量审计\投稿包_EH_v0.4")
ITEMS = [
    (2, "Main_Manuscript_EH_v0.4.docx"),
    (3, "Table_1_EH_v0.4.docx"),
    (3, "Table_2_EH_v0.4.docx"),
    (3, "Table_3_EH_v0.4.docx"),
    (3, "Table_4_EH_v0.4.docx"),
    (4, "Figures/Figure1_Italy_revisions_lags_truncation.tif"),
    (4, "Figures/Figure2_Italy_nd_funnel_esaw.tif"),
    (5, "STROBE_Checklist_EH_v4.docx"),
    (5, "Supplementary_Tables_S1_S7_EH_v0.4.docx"),
]

s = Sess()
p = s.page()
p.bring_to_front()
all_dialogs = []
p.on("dialog", lambda d: (all_dialogs.append(d.message), d.accept()))
print("start URL", p.url, flush=True)

for opt, rel in ITEMS:
    path = PKG / rel
    assert path.exists(), path
    p.goto(p.url.split("?")[0] + "?step=73&number=20260972", wait_until="load")
    time.sleep(1.2)
    b = p.locator('select[name="filedesc"]').first.bounding_box()
    p.mouse.click(b["x"] + b["width"] / 2, b["y"] + b["height"] / 2)
    time.sleep(0.25)
    p.keyboard.press("Home")
    for _ in range(opt - 1):
        p.keyboard.press("ArrowDown")
        time.sleep(0.12)
    p.keyboard.press("Enter")
    time.sleep(0.3)
    val = p.evaluate("() => document.querySelector('select[name=filedesc]').value")
    p.set_input_files('input[name="userfile"]', str(path))
    time.sleep(0.3)
    bb = p.locator('input[type="image"]').first.bounding_box()
    n0 = len(all_dialogs)
    p.mouse.click(bb["x"] + bb["width"] / 2, bb["y"] + bb["height"] / 2)
    time.sleep(5)
    txt = p.inner_text("body")
    newd = all_dialogs[n0:]
    print("UPLOAD", opt, rel, "val", val, "dialogs", newd, "size", path.stat().st_size, flush=True)
    print("   listed:", rel.split("/")[-1][:25] in txt or path.name[:15] in txt, "rows:", txt.count("A_epih_"), flush=True)

print("final text", p.inner_text("body")[:2000])
s.shot(p, "r15_after_all_uploads.png")
s.close()
