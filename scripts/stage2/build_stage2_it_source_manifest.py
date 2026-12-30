# -*- coding: utf-8 -*-
"""Build the stage-2 source manifest for Italy INAIL measurement audit."""
import os, json, hashlib, time

BASE = os.path.dirname(os.path.abspath(__file__))
STAGE2 = os.path.abspath(os.path.join(BASE, "..", "..", "..", "阶段2-B-意大利INAIL月度申报测量审计"))
S1 = os.path.abspath(os.path.join(BASE, "..", "stage1"))
S1_CACHE = os.path.join(S1, "_cache")
STAGE1_DIR = os.path.abspath(os.path.join(BASE, "..", "..", "..", "阶段1-B-意大利INAIL月度申报测量审计"))
ZIPS = os.path.join(BASE, "_cache_zip")
os.makedirs(STAGE2, exist_ok=True)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()


s1man = json.load(open(os.path.join(STAGE1_DIR, "stage1_it_source_manifest.json"), encoding="utf-8"))
files = []
for item in s1man["files"]:
    p = os.path.join(S1_CACHE, item["file"])
    actual = sha256(p)
    files.append({
        "file": item["file"],
        "stage": "stage1_frozen",
        "desc": item.get("desc", ""),
        "bytes": os.path.getsize(p),
        "sha256": actual,
        "sha256_matches_stage1_manifest": actual == item["sha256"],
        "path": os.path.relpath(p, STAGE2).replace("\\", "/"),
    })

meta = json.load(open(os.path.join(BASE, "stage2_it_zip_fetch_meta.json"), encoding="utf-8"))
pages = {p["slug"]: p for p in meta["pages"]}
for fn in sorted(os.listdir(ZIPS)):
    if not fn.endswith(".zip"):
        continue
    p = os.path.join(ZIPS, fn)
    slug = fn.replace("DatiConCadenzaMensileInfortuni", "").replace("_csv.zip", "")
    url = pages.get(slug.lower(), {}).get("zip_url") or next(
        (d.get("url") for d in meta["downloads"].values() if d.get("file") == fn), "")
    files.append({
        "file": fn,
        "stage": "stage2_expanded",
        "desc": f"INAIL monthly dataset CSV ZIP, region={slug}, coverage 2025-2026, data as of 31/10/2026",
        "bytes": os.path.getsize(p),
        "sha256": sha256(p),
        "url": url,
        "region_slug": slug,
        "path": os.path.relpath(p, STAGE2).replace("\\", "/"),
    })

manifest = {
    "generated": time.strftime("%Y-%m-%dT%H:%M:%S"),
    "project": "round-029 candidate 2 - Italy INAIL monthly reporting measurement audit",
    "count_stage1": sum(1 for f in files if f["stage"] == "stage1_frozen"),
    "count_stage2": sum(1 for f in files if f["stage"] == "stage2_expanded"),
    "bytes_total": sum(f["bytes"] for f in files),
    "files": files,
    "stage1_hashes_all_match": all(f["sha256_matches_stage1_manifest"] for f in files if f["stage"] == "stage1_frozen"),
}
out = os.path.join(STAGE2, "stage2_it_source_manifest.json")
json.dump(manifest, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("manifest:", len(files), "files;", manifest["count_stage1"], "stage1 +", manifest["count_stage2"], "stage2; bytes", manifest["bytes_total"],
      "stage1 hashes match:", manifest["stage1_hashes_all_match"])
print("sha256", sha256(out), "bytes", os.path.getsize(out))
