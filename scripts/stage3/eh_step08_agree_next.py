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
# click each agreement checkbox
for i in range(p.locator('input[name="check[]"]').count()):
    loc = p.locator('input[name="check[]"]').nth(i)
    loc.scroll_into_view_if_needed()
    b = loc.bounding_box()
    p.mouse.click(b["x"] + b["width"] / 2, b["y"] + b["height"] / 2)
    time.sleep(0.25)
print("checked", p.evaluate("""() => [...document.querySelectorAll('input[name="check[]"]')].map(e => e.checked)"""))
b = p.locator('input[type="image"]').first.bounding_box()
print("next box", b)
p.mouse.click(b["x"] + b["width"] / 2, b["y"] + b["height"] / 2)
time.sleep(4)
print("URL after", p.url)
print("TEXT", s.text(p)[:3500])
print("dialogs", dialogs)
dump(p, "after agree")
s.shot(p, "r09_after_agree.png")
s.close()
