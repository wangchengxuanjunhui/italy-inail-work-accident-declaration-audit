# -*- coding: utf-8 -*-
import sys
from pathlib import Path

sys.path.insert(0, r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round029_italy\stage3")
from eh_sys import Sess

s = Sess()
p = s.page()
t = p.inner_text("body")
out = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round029_italy\stage3\eh_sub\preview_text.txt")
out.write_text(t, encoding="utf-8")
print("len", len(t), "url", p.url)
print(t[5000:])
s.close()
