# -*- coding: utf-8 -*-
"""Explore Eurostat ESAW Italy datasets: totals by year."""
import os, json

BASE = os.path.dirname(os.path.abspath(__file__))
C = os.path.join(BASE, "_cache")


def cube(fn):
    d = json.load(open(os.path.join(C, fn), encoding="utf-8"))
    ids = d["id"]
    dims = d["dimension"]
    cats = []
    for k in ids:
        cat = dims[k]["category"]
        idx = cat["index"]
        order = idx if isinstance(idx, list) else sorted(idx, key=lambda x: idx[x])
        labels = cat.get("label", {})
        cats.append([(v, labels.get(v, v)) for v in order])
    vals = d["value"]
    if isinstance(vals, str):
        vals = json.loads(vals)
    strides = [1] * len(ids)
    for i in range(len(ids) - 2, -1, -1):
        strides[i] = strides[i + 1] * len(cats[i + 1])
    out = {}
    for idx, v in enumerate(vals):
        rem = idx
        tup = []
        for i in range(len(ids)):
            tup.append(cats[i][rem // strides[i]][0])
            rem = rem % strides[i]
        out[tuple(tup)] = v
    return ids, cats, out, d


for fn in ["esaw_hsw_n2_01_it.json", "esaw_hsw_n2_02_it.json"]:
    ids, cats, out, d = cube(fn)
    print("=" * 20, fn, ids, d.get("updated"))
    for cid, cl in zip(ids, cats):
        print("  dim", cid, len(cl), cl[:12])
    # print totals for NACE TOTAL / 0
    for tcode in ["TOTAL", "A_C-N", "A_C", "TOTAL"]:
        passes = [v for k, v in out.items() if any(x == tcode for x in k)]
        if passes:
            print("  code", tcode, "n", len(passes))
    # find NACE total codes and unit codes
    for cid, cl in zip(ids, cats):
        if cid == "nace_r2":
            print("  nace labels:", [(k, v) for k, v in cl if "total" in v.lower() or k in ("TOTAL", "A_C-N")][:10])
        if cid == "unit":
            print("  unit labels:", cl)
