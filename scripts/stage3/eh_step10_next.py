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
print("URL", p.url)
r = p.evaluate("""() => {
  const els = [...document.querySelectorAll('input[type=button],input[type=submit],button')];
  const e = els.find(x => (x.innerText || x.value || '').trim() === 'Next' && x.getBoundingClientRect().width > 0);
  if (!e) return null; const b = e.getBoundingClientRect();
  return {x: b.x + b.width/2, y: b.y + b.height/2, name: e.name, onclick: (e.getAttribute('onclick')||'').slice(0,200)};
}""")
print("next", r)
if r:
    p.mouse.click(r["x"], r["y"])
    time.sleep(5)
print("URL after", p.url)
print("TEXT", s.text(p)[:4000])
print("dialogs", dialogs)
s.shot(p, "r12_next.png")
s.close()
