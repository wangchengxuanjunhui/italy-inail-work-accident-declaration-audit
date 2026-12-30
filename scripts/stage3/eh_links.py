# -*- coding: utf-8 -*-
import sys

sys.path.insert(0, r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round029_italy\stage3")
from eh_sys import Sess

s = Sess()
p = s.page()
print("URL", p.url)
print("TITLE", p.title())
print("TEXT", s.text(p)[:1500])
print("---LINKS---")
for a in p.evaluate("""() => [...document.querySelectorAll('a')].map(e => {
    const r = e.getBoundingClientRect();
    return {t: (e.innerText || e.title || '').trim().replace(/\\s+/g, ' ').slice(0, 50),
            h: e.getAttribute('href'), w: Math.round(r.width), hh: Math.round(r.height),
            x: Math.round(r.x), y: Math.round(r.y)};
}).filter(o => o.w > 0)"""):
    print(a)
s.close()
