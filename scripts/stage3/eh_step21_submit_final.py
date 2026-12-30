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
print("URL", p.url, flush=True)
print("checked", p.evaluate("() => document.querySelector('input[type=checkbox]').checked"), flush=True)
loc = p.locator('input[type="submit"][value="Submit"]').first
loc.scroll_into_view_if_needed()
time.sleep(0.6)
b = loc.bounding_box()
print("submit bbox", b, flush=True)
p.mouse.click(b["x"] + b["width"] / 2, b["y"] + b["height"] / 2)
time.sleep(10)
print("URL after", p.url, flush=True)
print("TEXT", p.inner_text("body")[:4500], flush=True)
print("dialogs", dialogs, flush=True)
s.shot(p, "r24_after_submit.png")
s.close()
