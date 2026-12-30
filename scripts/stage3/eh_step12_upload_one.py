# -*- coding: utf-8 -*-
import sys
import time

sys.path.insert(0, r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round029_italy\stage3")
from eh_sys import Sess

OPTION = int(sys.argv[1])
FILE = sys.argv[2]
DESC = sys.argv[3] if len(sys.argv) > 3 else ""

s = Sess()
p = s.page()
p.bring_to_front()
dialogs = []
p.on("dialog", lambda d: (dialogs.append(d.message), d.accept()))
print("URL", p.url)

# select the file category with real mouse + keyboard
b = p.locator('select[name="filedesc"]').first.bounding_box()
p.mouse.click(b["x"] + b["width"] / 2, b["y"] + b["height"] / 2)
time.sleep(0.3)
p.keyboard.press("Home")
for _ in range(OPTION - 1):
    p.keyboard.press("ArrowDown")
    time.sleep(0.15)
p.keyboard.press("Enter")
time.sleep(0.4)
val = p.evaluate("() => document.querySelector('select[name=filedesc]').value")
print("filedesc value", val, "expected", OPTION)

# file input set_input_files (allowed for uploads)
p.set_input_files('input[name="userfile"]', FILE)
time.sleep(0.4)
print("file input value", p.evaluate("() => document.querySelector('input[name=userfile]').value"))

# click upload image button
b = p.locator('input[type="image"]').first.bounding_box()
print("upload btn bbox", b)
p.mouse.click(b["x"] + b["width"] / 2, b["y"] + b["height"] / 2)
time.sleep(5)
print("URL after upload", p.url)
print("TEXT", s.text(p)[:2500])
print("dialogs", dialogs)
s.shot(p, "r14_after_upload.png")
s.close()
