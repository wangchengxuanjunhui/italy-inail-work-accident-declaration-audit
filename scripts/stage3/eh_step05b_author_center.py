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

# close any visible layer popup
c = p.evaluate("""() => {
  const els = [...document.querySelectorAll('[onclick*="closeLayout"]')];
  for (const e of els) {
    const r = e.getBoundingClientRect();
    if (r.width > 0 && r.height > 0 && (e.innerText||'').includes('Close')) {
      return {x: r.x + r.width/2, y: r.y + r.height/2, t: e.innerText.trim()};
    }
  }
  return null;
}""")
print("close control", c)
if c:
    p.mouse.click(c["x"], c["y"])
    time.sleep(0.8)

r = p.evaluate("""() => {
  const e = [...document.querySelectorAll('a')].find(x => (x.getAttribute('href')||'').includes('s_login.php'));
  if (!e) return null; const b = e.getBoundingClientRect();
  return {x: b.x + b.width/2, y: b.y + b.height/2, href: e.getAttribute('href'),
          top: document.elementFromPoint(b.x + b.width/2, b.y + b.height/2).tagName};
}""")
print("author center link", r)
if r:
    p.mouse.click(r["x"], r["y"])
    time.sleep(4)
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
s.shot(p, "r07_author_center.png")
s.close()
