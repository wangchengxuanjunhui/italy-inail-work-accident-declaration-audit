# -*- coding: utf-8 -*-
import html
import http.cookiejar
import re
import ssl
import urllib.parse
import urllib.request

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE
cj = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj), urllib.request.HTTPSHandler(context=ctx))
opener.addheaders = [("User-Agent", "Mozilla/5.0 (Windows NT 10.0; Win64; x64)")]
data = urllib.parse.urlencode({"agree": "Y"}).encode()
with opener.open("https://submit.e-epih.org/member/regist.php", data=data, timeout=30) as r:
    h = r.read().decode("utf-8", "replace")
    print("status", r.status, "url", r.geturl(), "len", len(h))
t = re.sub(r"<script.*?</script>", "", h, flags=re.S)
t = re.sub(r"<style.*?</style>", "", t, flags=re.S)
t = re.sub(r"<[^>]+>", " ", t)
t = html.unescape(re.sub(r"\s+", " ", t))
print(t[:2500])
print("---form---")
for m in re.finditer(r"<form[^>]*>", h):
    print(m.group(0))
print("---inputs---")
for m in re.finditer(r"<(?:input|select|textarea)[^>]*>", h):
    print(m.group(0)[:300])
open(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round029_italy\stage3\eh_regist2.html", "w", encoding="utf-8").write(h)
