# -*- coding: utf-8 -*-
import html
import re
import ssl
import urllib.request

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE
for url in ["https://submit.e-epih.org/member/regist.php",
            "https://submit.e-epih.org/member/login.php"]:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=30, context=ctx) as r:
            h = r.read().decode("utf-8", "replace")
        print("=== ", url, len(h))
        t = re.sub(r"<script.*?</script>", "", h, flags=re.S)
        t = re.sub(r"<style.*?</style>", "", t, flags=re.S)
        t = re.sub(r"<[^>]+>", " ", t)
        t = html.unescape(re.sub(r"\s+", " ", t))
        print(t[:1800])
        print("---inputs/selects---")
        for m in re.finditer(r"<(?:input|select|textarea)[^>]*>", h):
            print(m.group(0)[:240])
        name = url.rstrip("/").split("/")[-1].replace(".php", "")
        open(rf"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round029_italy\stage3\eh_{name}.html", "w", encoding="utf-8").write(h)
    except Exception as e:
        print("ERR", url, repr(e))
