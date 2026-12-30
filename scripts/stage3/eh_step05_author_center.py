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
r = p.evaluate("""() => {
  const e = [...document.querySelectorAll('a')].find(x => (x.getAttribute('href')||'').includes('s_login.php'));
  if (!e) return null; const b = e.getBoundingClientRect();
  return {x: b.x + b.width/2, y: b.y + b.height/2, href: e.getAttribute('href')};
}""")
print("author center link", r)
if r:
    p.mouse.click(r["x"], r["y"])
    time.sleep(3.5)
print("URL", p.url)
print("TEXT", s.text(p)[:2500])
print("---LINKS---")
for a in p.evaluate("""() => [...document.querySelectorAll('a')].map(e => {
    const r = e.getBoundingClientRect();
    return {t: (e.innerText || e.title || '').trim().replace(/\\s+/g, ' ').slice(0, 60),
            h: e.getAttribute('href'), w: Math.round(r.width), hh: Math.round(r.height),
            x: Math.round(r.x), y: Math.round(r.y)};
}).filter(o => o.w > 0)"""):
    print(a)
print("dialogs", dialogs)
s.shot(p, "r06_author_center.png")
s.close()
