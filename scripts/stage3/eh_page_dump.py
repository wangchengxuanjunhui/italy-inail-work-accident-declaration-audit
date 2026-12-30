# -*- coding: utf-8 -*-
import sys

sys.path.insert(0, r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round029_italy\stage3")
from eh_sys import Sess

s = Sess()
p = s.page()
print("URL", p.url)
print("TEXT", s.text(p)[:5000])
print("---FIELDS---")
for f in p.evaluate("""() => [...document.querySelectorAll('input,select,textarea,button')].map(e => {
    const r = e.getBoundingClientRect();
    const vis = r.width > 0 && r.height > 0;
    return {tag:e.tagName, type:e.type||'', name:e.name||'', id:e.id||'',
            txt:(e.innerText||e.value||'').trim().slice(0,50),
            x:Math.round(r.x), y:Math.round(r.y), x2:Math.round(r.x+r.width), y2:Math.round(r.y+r.height),
            vis, checked: (e.type==='checkbox'||e.type==='radio') ? e.checked : undefined,
            val: e.tagName==='SELECT' ? e.value : undefined};
}).filter(o => o.vis)"""):
    print(f)
print("---CLICKABLES---")
for a in p.evaluate("""() => [...document.querySelectorAll('a,area,img[onclick],input[type=image]')].map(e => {
    const r = e.getBoundingClientRect();
    return {tag: e.tagName, href: e.getAttribute('href'), onclick: (e.getAttribute('onclick')||'').slice(0,120),
            alt: (e.alt||e.title||'').slice(0,40), w: Math.round(r.width), hh: Math.round(r.height),
            x: Math.round(r.x), y: Math.round(r.y)};
}).filter(o => o.w > 0)"""):
    print(a)
s.close()
