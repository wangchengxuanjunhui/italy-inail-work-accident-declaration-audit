# -*- coding: utf-8 -*-
import os, re, json, ssl, time, urllib.request, urllib.parse

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "_probe")
os.makedirs(OUT, exist_ok=True)
ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/158.0"}
urls = [
    "https://dati.inail.it/portale/it/dataset/infortuni-sul-lavoro/dati-con-cadenza-mensile/emiliaromagna.html",
    "https://dati.inail.it/api/OpenData/DatiConCadenzaMensileInfortuni?Regione=EmiliaRomagna&AnnoAccadimento=2026&MeseAccadimento=10",
]
out = {}
for u in urls:
    t0 = time.time()
    try:
        req = urllib.request.Request(u, headers=UA)
        with urllib.request.urlopen(req, timeout=45, context=ctx) as r:
            b = r.read(200000)
            st = r.status
        out[u] = {"status": st, "bytes": len(b), "sec": round(time.time() - t0, 1)}
        s = b.decode("utf-8", "ignore")
        if u.endswith(".html"):
            txt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s))
            for kw in ["API", "Regione", "csv", "json", "scarica", "OpenData"]:
                idx = [m.start() for m in re.finditer(kw, txt, flags=re.I)]
                print(u.split("/")[-1], kw, len(idx))
                for i in idx[:2]:
                    print("   ", txt[max(0, i - 120):i + 220][:320])
            links = sorted(set(re.findall(r'href="([^"]+)"', s)))
            print("links", len(links))
            for l in links:
                if "api" in l.lower() or "opendata_files" in l.lower() or "download" in l.lower():
                    print("   L", l[:200])
        else:
            print("API result:", st, len(b), s[:200].replace("\n", " "))
    except Exception as e:
        msg = ""
        try:
            msg = e.read().decode("utf-8", "ignore")[:250]
        except Exception:
            pass
        out[u] = {"error": repr(e)[:150], "body": msg, "sec": round(time.time() - t0, 1)}
        print("ERR", u.split("/")[-1][:60], repr(e)[:120], msg[:200].replace("\n", " "))
    time.sleep(0.8)
json.dump(out, open(os.path.join(OUT, "probe_region_page.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
