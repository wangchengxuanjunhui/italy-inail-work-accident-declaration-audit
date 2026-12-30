# -*- coding: utf-8 -*-
import sys
import time

sys.path.insert(0, r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round029_italy\stage3")
from eh_sys import Sess, dump

s = Sess()
p = s.page()
p.bring_to_front()
p.on("dialog", lambda d: d.accept())
print("URL", p.url)
# click Register link
r = p.evaluate("""() => {
  const els = [...document.querySelectorAll('a')];
  const e = els.find(x => (x.innerText||'').trim() === 'Register' && x.getBoundingClientRect().width > 0);
  if (!e) return null;
  const b = e.getBoundingClientRect();
  return {x: b.x + b.width/2, y: b.y + b.height/2, href: e.href};
}""")
print("register link", r)
if r:
    p.mouse.click(r["x"], r["y"])
    time.sleep(3)
print("URL now", p.url)
print(s.text(p)[:1200])
# agree checkbox
ab = p.evaluate("""() => {
  const e = document.querySelector('#agree');
  if (!e) return null;
  const b = e.getBoundingClientRect();
  return {x: b.x + b.width/2, y: b.y + b.height/2};
}""")
print("agree box", ab)
if ab:
    p.mouse.click(ab["x"], ab["y"])
    time.sleep(0.6)
# confirm image button in form
cb = p.evaluate("""() => {
  const e = document.querySelector('form input[type=image]');
  if (!e) return null;
  const b = e.getBoundingClientRect();
  return {x: b.x + b.width/2, y: b.y + b.height/2};
}""")
print("confirm btn", cb)
if cb:
    p.mouse.click(cb["x"], cb["y"])
    time.sleep(3)
print("URL after agree", p.url)
print(s.text(p)[:600])
dump(p, "regist form")
s.shot(p, "r01_regist_form.png")
s.close()
