# -*- coding: utf-8 -*-
import html
import re
import ssl
import urllib.request

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE
req = urllib.request.Request("https://submit.e-epih.org/", headers={"User-Agent": "Mozilla/5.0"})
with urllib.request.urlopen(req, timeout=30, context=ctx) as r:
    h = r.read().decode("utf-8", "replace")
print("len", len(h))
txt = re.sub(r"<script.*?</script>", "", h, flags=re.S)
txt = re.sub(r"<style.*?</style>", "", txt, flags=re.S)
txt = re.sub(r"<[^>]+>", " ", txt)
txt = html.unescape(re.sub(r"\s+", " ", txt))
print(txt[:3000])
print("---forms---")
for m in re.finditer(r"<form[^>]*>", h):
    print(m.group(0))
print("---inputs---")
for m in re.finditer(r"<input[^>]*>", h):
    print(m.group(0)[:300])
print("---links---")
for m in re.finditer(r'href="([^"]+)"', h):
    print(m.group(1))
out = r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round029_italy\stage3\eh_submit_home.html"
open(out, "w", encoding="utf-8").write(h)
print("saved", out)
