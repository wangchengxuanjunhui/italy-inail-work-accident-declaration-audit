# -*- coding: utf-8 -*-
import sys
import time
from pathlib import Path

sys.path.insert(0, r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round029_italy\stage3")
from eh_sys import Sess

PKG = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-B-意大利INAIL月度申报测量审计\投稿包_EH_v0.4")
ITEMS = [
    (3, "Table_1_EH_v0.4.docx", "Table 1. Monthly work accident declarations, January to October, 2025 and 2026"),
    (3, "Table_2_EH_v0.4.docx", "Table 2. Snapshot revision decomposition and reporting lag distribution, 2025 and 2026"),
    (3, "Table_3_EH_v0.4.docx", "Table 3. Non-determinate classification shares by management branch and region, 2025 and 2026"),
    (3, "Table_4_EH_v0.4.docx", "Table 4. Semestral approval funnel in 2025 and Eurostat ESAW series for Italy"),
    (4, "Figures/Figure1_Italy_revisions_lags_truncation.tif", "Figure 1. Monthly work accident declarations and snapshot revisions, 2025-2026"),
    (4, "Figures/Figure2_Italy_nd_funnel_esaw.tif", "Figure 2. Non-determinate classification, approval funnel and Eurostat ESAW comparison"),
]

s = Sess()
p = s.page()
p.bring_to_front()
all_dialogs = []
p.on("dialog", lambda d: (all_dialogs.append(d.message), d.accept()))

for opt, rel, desc in ITEMS:
    path = PKG / rel
    assert path.exists(), path
    p.goto("https://submit.e-epih.org/regist/regist.php?step=73&number=20260972", wait_until="load")
    time.sleep(1.2)
    b = p.locator('select[name="filedesc"]').first.bounding_box()
    p.mouse.click(b["x"] + b["width"] / 2, b["y"] + b["height"] / 2)
    time.sleep(0.25)
    p.keyboard.press("Home")
    for _ in range(opt - 1):
        p.keyboard.press("ArrowDown")
        time.sleep(0.12)
    p.keyboard.press("Enter")
    time.sleep(0.4)
    val = p.evaluate("() => document.querySelector('select[name=filedesc]').value")
    vis = p.evaluate("() => getComputedStyle(document.getElementById('file_desc_row')).display")
    print("category", val, "desc row display", vis, flush=True)
    if vis != "none":
        cb = p.locator('input[name="cnt"]').first.bounding_box()
        p.mouse.click(cb["x"] + cb["width"] / 2, cb["y"] + cb["height"] / 2)
        p.keyboard.press("Control+A")
        p.keyboard.type(desc, delay=2)
        time.sleep(0.2)
    p.set_input_files('input[name="userfile"]', str(path))
    time.sleep(0.3)
    bb = p.locator('input[type="image"]').first.bounding_box()
    n0 = len(all_dialogs)
    p.mouse.click(bb["x"] + bb["width"] / 2, bb["y"] + bb["height"] / 2)
    time.sleep(5.5)
    txt = p.inner_text("body")
    print("UPLOAD", opt, rel, "dialogs", all_dialogs[n0:], "rows", txt.count("A_epih_"), flush=True)

print("final rows text")
for line in p.inner_text("body").splitlines():
    if "A_epih_" in line or "Table" in line[:40] or "Figure" in line[:40]:
        print("  |", line.strip()[:160])
s.shot(p, "r16_after_tablefig.png")
s.close()
