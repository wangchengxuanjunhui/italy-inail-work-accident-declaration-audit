# -*- coding: utf-8 -*-
import sys
import time

sys.path.insert(0, r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round029_italy\stage3")
from eh_sys import Sess, dump

s = Sess()
p = s.page()
p.bring_to_front()
dialogs = []
p.on("dialog", lambda d: (dialogs.append(d.message), d.accept()))
r = p.evaluate("""() => {
  const e = [...document.querySelectorAll('a')].find(x => (x.getAttribute('href')||'').includes('/regist/agree.php'));
  if (!e) return null; const b = e.getBoundingClientRect();
  return {x: b.x + b.width/2, y: b.y + b.height/2, href: e.getAttribute('href')};
}""")
print("new submission link", r)
if r:
    p.mouse.click(r["x"], r["y"])
    time.sleep(4)
print("URL", p.url)
print("TEXT", s.text(p)[:3000])
print("dialogs", dialogs)
dump(p, "new submission agree page")
s.shot(p, "r08_agree.png")
s.close()
