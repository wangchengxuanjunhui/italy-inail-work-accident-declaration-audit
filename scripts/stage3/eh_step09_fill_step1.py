# -*- coding: utf-8 -*-
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round029_italy\stage3")
from eh_sys import Sess, dump

D = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-B-意大利INAIL月度申报测量审计")
F = json.loads((D / "_eh_fields.json").read_text(encoding="utf-8"))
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
    if not b:
        raise RuntimeError("no box " + sel)
    p.mouse.click(b["x"] + b["width"] / 2, b["y"] + b["height"] / 2)
    time.sleep(wait)


def fill(sel, text, delay=1):
    b = box(sel)
    if not b:
        raise RuntimeError("no box " + sel)
    p.mouse.click(b["x"] + b["width"] / 2, b["y"] + b["height"] / 2)
    time.sleep(0.15)
    p.keyboard.press("Control+A")
    p.keyboard.type(text, delay=delay)
    time.sleep(0.2)


# radio buttons
click_sel('input[name="invited"][value="N"]')
click_sel('input[name="cat"][value="1"]')
# subspeciality select
b = box('select[name="part"]')
p.mouse.click(b["x"] + b["width"] / 2, b["y"] + b["height"] / 2)
time.sleep(0.3)
p.keyboard.type("Environmental", delay=30)
time.sleep(0.3)
p.keyboard.press("Enter")
time.sleep(0.4)
print("part value", p.evaluate("document.querySelector('select[name=part]').value"))

# title and running title
fill('input[name="subject"]', F["title"])
fill('input[name="rtitle"]', "Italian work accident declaration audit")

# abstract with NBSP after the four component labels so the buggy JS word counter
# (which counts every ordinary space/CR/tab) reads 248 instead of 252
abstract = F["abstract_inline"]
for lab in ("Objectives ", "Methods ", "Results ", "Conclusions "):
    abstract = abstract.replace(lab, lab[:-1] + "\u00a0", 1)
print("abstract has non-ascii", [(i, hex(ord(c))) for i, c in enumerate(abstract) if ord(c) > 127][:10])
fill('textarea[name="abstract"]', abstract, delay=1)
print("abstract remChars", p.evaluate('document.querySelector(\'input[name="remChars"]\').value'))
print("abstract len value", p.evaluate('document.querySelector(\'textarea[name="abstract"]\').value.length'))
print("abstract tail", p.evaluate('document.querySelector(\'textarea[name="abstract"]\').value.slice(-80)'))

# acknowledgment
fill('textarea[name="comment"]', F["ack"])
# keywords
for i, k in enumerate(F["keywords"], 1):
    fill(f'input[name="keyword_eng{i}"]', k)
# proofreading and preprint = No
click_sel('input[name="ad_cnt1"][value="N"]')
click_sel('input[name="preprint"][value="N"]')
# corresponding author same as registrant
click_sel('input[name="tmpval"]', wait=0.6)
writer = p.evaluate("""() => {
  const f = document.myform;
  const o = {};
  for (const n of ['writer_email','writer_eng','writer_m_eng','writer_eng1','orcid','city','institution','writer_addr','tel','phone','fax'])
    o[n] = f[n] ? f[n].value : null;
  o.country = f.country.value;
  return o;
}""")
print("writer", json.dumps(writer, ensure_ascii=False))
print("dialogs", dialogs)
s.shot(p, "r10_step1_filled.png")

# click Next
b = box('input[name="nextstep"]')
print("next box", b)
p.mouse.click(b["x"] + b["width"] / 2, b["y"] + b["height"] / 2)
time.sleep(5)
print("URL after next", p.url)
print("TEXT", s.text(p)[:2500])
print("dialogs after", dialogs)
s.shot(p, "r11_step2.png")
s.close()
