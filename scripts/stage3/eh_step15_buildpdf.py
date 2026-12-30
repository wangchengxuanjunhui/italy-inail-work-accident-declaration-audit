# -*- coding: utf-8 -*-
import sys
import time

sys.path.insert(0, r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round029_italy\stage3")
from eh_sys import Sess

s = Sess()
p = s.page()
p.bring_to_front()
dialogs = []
p.on("dialog", lambda d: (dialogs.append(d.message), d.accept()))
print("URL", p.url, flush=True)
loc = p.locator('input[value=">> Build PDF"]').first
loc.scroll_into_view_if_needed()
time.sleep(0.5)
b = loc.bounding_box()
print("build btn", b, flush=True)
p.mouse.click(b["x"] + b["width"] / 2, b["y"] + b["height"] / 2)
for i in range(30):
    time.sleep(3)
    txt = p.inner_text("body")
    if dialogs:
        print("dialogs", dialogs, flush=True)
    if "Build PDF" in txt:
        print(i, "still has build", len(txt), flush=True)
    else:
        print("CHANGED at", i * 3, flush=True)
        break
print("URL after", p.url, flush=True)
print("TEXT", p.inner_text("body")[:3000], flush=True)
s.shot(p, "r17_after_buildpdf.png")
s.close()
