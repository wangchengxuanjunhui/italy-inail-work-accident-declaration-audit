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
print("viewport", p.evaluate("({w:innerWidth,h:innerHeight,sw:document.documentElement.scrollWidth,sh:document.documentElement.scrollHeight,sy:scrollY})"))
loc = p.locator('input[value="Next"]').first
loc.scroll_into_view_if_needed()
time.sleep(0.5)
b = loc.bounding_box()
print("bbox after scroll", b)
print("elem at point", p.evaluate("""([x,y]) => {
  const e = document.elementFromPoint(x, y);
  return e ? {tag:e.tagName, val:e.value, cls:e.className} : null;
}""", [b["x"] + b["width"] / 2, b["y"] + b["height"] / 2]))
p.mouse.click(b["x"] + b["width"] / 2, b["y"] + b["height"] / 2)
time.sleep(6)
print("URL after", p.url)
print("TEXT", s.text(p)[:4500])
print("dialogs", dialogs)
s.shot(p, "r13_next.png")
s.close()
