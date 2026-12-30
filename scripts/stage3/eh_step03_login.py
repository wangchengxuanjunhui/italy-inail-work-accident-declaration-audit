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
print("URL", p.url)
if "login" not in p.url:
    # click Login link
    r = p.evaluate("""() => {
      const e = [...document.querySelectorAll('a')].find(x => (x.innerText||'').trim() === 'Login' && x.getBoundingClientRect().width > 0);
      if (!e) return null; const b = e.getBoundingClientRect(); return {x:b.x+b.width/2,y:b.y+b.height/2,href:e.href};
    }""")
    print("login link", r)
    if r:
        p.mouse.click(r["x"], r["y"])
        time.sleep(2.5)
print("URL now", p.url)
print(s.text(p)[:800])
dump(p, "login page")
s.shot(p, "r04_login_page.png")
s.close()
