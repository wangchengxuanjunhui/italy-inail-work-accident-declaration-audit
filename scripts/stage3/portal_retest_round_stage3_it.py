# -*- coding: utf-8 -*-
"""Single-round portal retest for the Finland stage-3 round (2026-12-30 ~10:31)."""
import datetime, json, ssl, time, urllib.request, os, sys
STAMP = sys.argv[1] if len(sys.argv) > 1 else datetime.datetime.now().strftime("%Y%m%d_%H%M")
LABEL = sys.argv[2] if len(sys.argv) > 2 else datetime.datetime.now().strftime("%H%M")
OUT = rf"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-B-意大利INAIL月度申报测量审计\portal_retest_stage3_it_round_20261230_{STAMP}.json"
URLS = [
    ("springer", "submission.springernature.com", "https://submission.springernature.com/"),
    ("springer", "submission.nature.com", "https://submission.nature.com/"),
    ("springer", "link.springer.com/journal/10694", "https://link.springer.com/journal/10694"),
    ("springer", "www.springernature.com", "https://www.springernature.com/"),
    ("springer", "bmcpublichealth.biomedcentral.com", "https://bmcpublichealth.biomedcentral.com/"),
    ("springer", "jomtjournal.biomedcentral.com", "https://jomtjournal.biomedcentral.com/"),
    ("frontiers", "frontiersin.org", "https://www.frontiersin.org/"),
    ("scholarone", "mc.manuscriptcentral.com/bmjopen", "https://mc.manuscriptcentral.com/bmjopen"),
    ("scholarone", "mc.manuscriptcentral.com/oemed", "https://mc.manuscriptcentral.com/oemed"),
    ("scholarone", "mc.manuscriptcentral.com/jpubh", "https://mc.manuscriptcentral.com/jpubh"),
    ("scholarone", "mc.manuscriptcentral.com/sjweh", "https://mc.manuscriptcentral.com/sjweh"),
    ("jph", "mc.manuscriptcentral.com/oup/jph", "https://mc.manuscriptcentral.com/oup/jph"),
    ("oup", "academic.oup.com/jpubhealth", "https://academic.oup.com/jpubhealth"),
    ("oem", "oem.bmj.com", "https://oem.bmj.com/"),
    ("oem", "oem.bmj.com/pages/about/", "https://oem.bmj.com/pages/about/"),
    ("oem", "oem.bmj.com/pages/authors/", "https://oem.bmj.com/pages/authors/"),
    ("ajim", "authors.wiley.com/journal/AJIM", "https://authors.wiley.com/journal/AJIM"),
    ("sjweh", "www.sjweh.fi", "https://www.sjweh.fi/"),
    ("eh", "e-epih.org", "https://e-epih.org/"),
]
def probe(url):
    ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=15, context=ctx) as r:
            return {"status": r.status, "elapsed_s": round(time.time()-t0, 2), "error": None}
    except urllib.error.HTTPError as e:
        return {"status": e.code, "elapsed_s": round(time.time()-t0, 2), "error": None}
    except Exception as e:
        return {"status": None, "elapsed_s": round(time.time()-t0, 2), "error": repr(e)}
def main():
    res = {"tested_at": datetime.datetime.now().isoformat(timespec="seconds"), "round_label": LABEL, "method": "HEAD", "items": []}
    for group, name, url in URLS:
        r = probe(url); r.update({"group": group, "name": name, "url": url}); res["items"].append(r)
        print(group, name, r["status"], r["elapsed_s"], r["error"])
    res["summary"] = {}
    for g in sorted({i["group"] for i in res["items"]}):
        vals = [i["status"] for i in res["items"] if i["group"] == g]
        res["summary"][g] = {"statuses": vals, "any_200": any(v == 200 for v in vals)}
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    print("saved", OUT)
if __name__ == "__main__":
    main()


