# -*- coding: utf-8 -*-
"""Copy radar-cached INAIL files into stage1 cache and download semestral PDFs + prior monthly probes."""
import os, shutil, urllib.request, ssl, hashlib, json, time

BASE = os.path.dirname(os.path.abspath(__file__))
C = os.path.join(BASE, "_cache")
R29 = os.path.abspath(os.path.join(BASE, "..", "..", "round029_radar", "_cache_r29"))
os.makedirs(C, exist_ok=True)
ctx = ssl.create_default_context()
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0 Safari/537.36"

copies = {
    "it_inail_tab_naz_Ott2026.pdf": "it_inail_tab_naz_Ott2026.pdf",
    "it_inail_tab_reg_Lombardia_Ott2026.pdf": "it_inail_tab_reg_Lombardia_Ott2026.pdf",
    "it_inail_indice_mensile.pdf": "it_inail_indice_mensile.pdf",
    "inail_api_sample.json": "inail_api_lombardia_2026_10.json",
    "it_inail_openapi.html": "it_inail_openapi.html",
    "it_inail_infortuni_page.html": "it_inail_infortuni_page.html",
}
meta = {"copied": {}, "downloaded": {}}
for src, dst in copies.items():
    sp = os.path.join(R29, src)
    if os.path.exists(sp):
        shutil.copyfile(sp, os.path.join(C, dst))
        meta["copied"][dst] = {"from": sp, "bytes": os.path.getsize(sp), "sha256": hashlib.sha256(open(sp, "rb").read()).hexdigest()}
        print("copied", dst, meta["copied"][dst]["bytes"])

urls = {
    "it_sem_nazionale.pdf": "https://dati.inail.it/opendata_files/downloads/daticoncadenzasemestraleinfortuni/Tabelle_nazionali_cadenza_semestrale.pdf",
    "it_sem_indice.pdf": "https://dati.inail.it/opendata_files/downloads/daticoncadenzasemestraleinfortuni/Indice_delle_tabelle_nazionali_cadenza_semestrale.pdf",
    "it_sem_reg_lombardia.pdf": "https://dati.inail.it/opendata_files/downloads/daticoncadenzasemestraleinfortuni/tabelleRegionali/Tabelle_regionali_cadenza_semestrale_Lombardia.pdf",
}
for dst, url in urls.items():
    try:
        t0 = time.time()
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=120, context=ctx) as r:
            data = r.read()
            st = r.status
        open(os.path.join(C, dst), "wb").write(data)
        meta["downloaded"][dst] = {"url": url, "status": st, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(), "sec": round(time.time() - t0, 1)}
        print("OK", dst, st, len(data), meta["downloaded"][dst]["sec"])
    except Exception as e:
        meta["downloaded"][dst] = {"url": url, "error": repr(e)[:200]}
        print("ERR", dst, repr(e)[:150])
    time.sleep(1)

# probe older monthly PDF availability (do not save if 404)
probes = {}
for tag in ["Set_2026", "Ago_2026", "Lug_2026", "Giu_2026", "Dic_2025"]:
    u = f"https://dati.inail.it/opendata_files/downloads/daticoncadenzamensileinfortuni/Tabelle_nazionali_cadenza_mensile_{tag}.pdf"
    try:
        req = urllib.request.Request(u, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=60, context=ctx) as r:
            b = r.read()
            st = r.status
        if len(b) > 10000 and b[:4] == b"%PDF":
            fn = f"it_naz_mensile_{tag}.pdf"
            open(os.path.join(C, fn), "wb").write(b)
            probes[tag] = {"url": u, "status": st, "bytes": len(b), "saved": fn, "sha256": hashlib.sha256(b).hexdigest()}
            print("PDF OK", tag, st, len(b))
        else:
            probes[tag] = {"url": u, "status": st, "bytes": len(b), "note": "not pdf"}
            print("not pdf", tag, st, len(b))
    except Exception as e:
        probes[tag] = {"url": u, "error": repr(e)[:120]}
        print("PDF ERR", tag, repr(e)[:100])
    time.sleep(0.7)
meta["prior_monthly_pdf_probes"] = probes
json.dump(meta, open(os.path.join(C, "_fetch_meta_it_sources.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
