# -*- coding: utf-8 -*-
import os, re, json, ssl, time, urllib.request

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "_probe")
os.makedirs(OUT, exist_ok=True)
ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/158.0"}
urls = [
    "https://dati.inail.it/portale/it/dataset/infortuni-sul-lavoro/dati-con-cadenza-mensile.html",
    "https://dati.inail.it/portale/it/dataset/infortuni-sul-lavoro/dati-con-cadenza-mensile/altro.html",
]
out = {}
for u in urls:
    t0 = time.time()
    try:
        req = urllib.request.Request(u, headers=UA)
        with urllib.request.urlopen(req, timeout=60, context=ctx) as r:
            b = r.read(400000)
            st = r.status
        s = b.decode("utf-8", "ignore")
        open(os.path.join(OUT, os.path.basename(u)), "w", encoding="utf-8").write(s)
        zips = sorted(set(re.findall(r'https?://[^"\s<>]+\.zip', s)))
        print("==", urls.index(u), st, len(b), "zips", len(zips))
        for z in zips[:40]:
            print("  ", z[:200])
        txt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s))
        for kw in ["Copertura temporale", "Data rilevazione", "Scarica file", "Formato"]:
            ms = [m.start() for m in re.finditer(kw, txt)]
            print("  ", kw, len(ms), (txt[ms[0]:ms[0] + 220] if ms else ""))
    except Exception as e:
        print("ERR", u, repr(e)[:150])
    time.sleep(0.8)
