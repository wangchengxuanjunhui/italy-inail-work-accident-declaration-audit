# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE
for pmc in ("7589703", "9957348"):
    url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id={pmc}&retmode=xml"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60, context=ctx) as r:
        x = r.read().decode("utf-8", "replace")
    print("=== PMC", pmc, len(x))
    for m in re.finditer(r"<aff[^>]*>.*?</aff>", x, re.S):
        t = re.sub(r"<[^>]+>", " ", m.group(0))
        print("AFF", re.sub(r"\s+", " ", t)[:300])
    for m in re.finditer(r"<email[^>]*>.*?</email>", x, re.S):
        print("EMAIL", m.group(0)[:200])
    for m in re.finditer(r"<contrib[^>]*>.*?</contrib>", x, re.S):
        t = re.sub(r"<[^>]+>", " ", m.group(0))
        print("CONTRIB", re.sub(r"\s+", " ", t)[:200])
