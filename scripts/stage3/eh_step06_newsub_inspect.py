# -*- coding: utf-8 -*-
import sys

sys.path.insert(0, r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round029_italy\stage3")
from eh_sys import Sess

s = Sess()
p = s.page()
print("URL", p.url)
print("---CLICKABLES---")
for a in p.evaluate("""() => [...document.querySelectorAll('a,area,img,input[type=image],input[type=button],input[type=submit],button')].map(e => {
    const r = e.getBoundingClientRect();
    return {tag: e.tagName, t: (e.innerText || e.value || e.title || e.alt || '').trim().slice(0, 50),
            href: e.getAttribute('href'), src: (e.getAttribute('src')||'').slice(0,80),
            onclick: (e.getAttribute('onclick')||'').slice(0,100),
            w: Math.round(r.width), hh: Math.round(r.height), x: Math.round(r.x), y: Math.round(r.y)};
}).filter(o => o.w > 0)"""):
    print(a)
open(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round029_italy\stage3\eh_sub\author_center.html", "w", encoding="utf-8").write(p.content())
s.close()
