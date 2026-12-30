# -*- coding: utf-8 -*-
import sys

sys.path.insert(0, r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round029_italy\stage3")
from eh_sys import Sess

s = Sess()
p = s.page()
print("URL", p.url)
print("options", p.evaluate("() => [...document.querySelectorAll('select[name=filedesc] option')].map(o => [o.value, o.textContent.trim()])"))
print("forms", p.evaluate("() => [...document.querySelectorAll('form')].map(f => ({name: f.name, action: f.action, method: f.method, enc: f.enctype}))"))
print("formouter", p.evaluate("() => { const f = document.querySelector('form'); return f ? f.outerHTML.slice(0, 2500) : 'noform'; }"))
s.close()
