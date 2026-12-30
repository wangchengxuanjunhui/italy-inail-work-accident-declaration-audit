# -*- coding: utf-8 -*-
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round029_italy\stage3")
from eh_sys import Sess

D = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-B-意大利INAIL月度申报测量审计")
md = (D / "Cover_Letter_EH_v0.4.md").read_text(encoding="utf-8")
lines = []
for ln in md.splitlines():
    s = ln.strip()
    if not s or s.startswith("# Cover letter"):
        continue
    s = s.replace("**", "")
    lines.append(s)
cover = "\n\n".join(lines)
print("cover chars", len(cover), "non-ascii", sorted({c for c in cover if ord(c) > 127}))
print("dialogs init")

s = Sess()
p = s.page()
p.bring_to_front()
dialogs = []
p.on("dialog", lambda d: (dialogs.append(d.message), d.accept()))
print("URL", p.url)


def box(sel):
    loc = p.locator(sel).first
    loc.scroll_into_view_if_needed()
    return loc.bounding_box()


def click_sel(sel, wait=0.2):
    b = box(sel)
    p.mouse.click(b["x"] + b["width"] / 2, b["y"] + b["height"] / 2)
    time.sleep(wait)


# cover letter textarea
b = box('textarea[name="edit_content"]')
p.mouse.click(b["x"] + b["width"] / 2, b["y"] + b["height"] / 2)
time.sleep(0.2)
p.keyboard.insert_text(cover)
time.sleep(0.3)
print("cover value len", p.evaluate("() => document.querySelector('textarea[name=edit_content]').value.length"))

# a Research Grant No, b IRB No, c COI No
for name in ("ad_cnt3", "ad_cnt4", "ad_cnt5"):
    click_sel(f'input[name="{name}"][value="N"]')

reason = ("Not applicable. This study analysed aggregate and anonymous, publicly available official "
          "statistics and did not involve human participants or individual-level identifiable data. "
          "Ethics approval was not required.")
b = box('textarea[name="ad_cnt4_txt"]')
p.mouse.click(b["x"] + b["width"] / 2, b["y"] + b["height"] / 2)
p.keyboard.insert_text(reason)
time.sleep(0.3)
print("reason len", p.evaluate("() => document.querySelector('textarea[name=ad_cnt4_txt]').value.length"))
print("checked", p.evaluate("""() => ['ad_cnt3','ad_cnt4','ad_cnt5'].map(n => {
  const e = [...document.querySelectorAll('input[name="'+n+'"]')].find(x => x.checked);
  return n + '=' + (e ? e.value : 'none');
})"""))
print("dialogs", dialogs)
s.shot(p, "r18_step5_filled.png")

# click Next submit
b = box('input[name="nextstep"]')
print("next box", b)
p.mouse.click(b["x"] + b["width"] / 2, b["y"] + b["height"] / 2)
time.sleep(5)
print("URL after", p.url)
print("TEXT", s.text(p)[:3000])
print("dialogs after", dialogs)
s.shot(p, "r19_step6.png")
s.close()
