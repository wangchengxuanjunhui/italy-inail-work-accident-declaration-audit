# -*- coding: utf-8 -*-
"""Build figure_sources.json for the round-029 Italy stage 3 figures."""
from __future__ import annotations

import csv
import datetime
import hashlib
import json
import sys
from pathlib import Path

from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[2]
S2 = BASE / "阶段2-B-意大利INAIL月度申报测量审计"
S3 = BASE / "阶段3-B-意大利INAIL月度申报测量审计"
FIG = S3 / "figures"


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def meta(p: Path) -> dict:
    im = Image.open(p)
    return {
        "file": p.name,
        "bytes": p.stat().st_size,
        "sha256": sha(p),
        "width_px": im.width,
        "height_px": im.height,
        "dpi": [round(float(x), 4) for x in im.info.get("dpi", (0, 0))],
        "mode": im.mode,
    }


def rows(p: Path) -> list[dict[str, str]]:
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


panel_files = [
    "it_monthly_panel_2025_2026.csv",
    "it_snapshot_revision_panel.csv",
    "it_snapshot_month_decomposition_panel.csv",
    "it_nd_structure_panel.csv",
    "it_semestral_funnel_panel.csv",
    "it_esaw_panel_2008_2024.csv",
    "it_region_panel_2025_2026.csv",
]

figures = {
    "Figure1": {
        "stem": "Figure1_Italy_revisions_lags_truncation",
        "source_csv": "Figure1_source.csv",
        "source_panels": [
            "it_monthly_panel_2025_2026.csv",
            "it_snapshot_revision_panel.csv",
            "stage2_it_results.json",
        ],
        "panels": "A monthly declarations and fatal declarations by accident month 2025-2026, B decomposition of the revision between the September and October snapshots 2025-2026, C two-path backfill to January-September and residual layers 2025-2026, D maximum and 99th-percentile reporting lag by accident month 2025-2026, E late declaration share by accident month 2025-2026",
    },
    "Figure2": {
        "stem": "Figure2_Italy_nd_funnel_esaw",
        "source_csv": "Figure2_source.csv",
        "source_panels": [
            "it_nd_structure_panel.csv",
            "it_semestral_funnel_panel.csv",
            "it_esaw_panel_2008_2024.csv",
            "stage2_it_results.json",
        ],
        "panels": "A non-determinate shares by denominator 2025-2026, B regional sector non-determinate shares all records and Gestione I 2026, C semestral approval funnel 2025, D Eurostat ESAW non-fatal severe and fatal accidents 2008-2024, E semestral declarations and fatal cases by year of occurrence 2021-2025",
    },
}

out = {
    "generated_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    "dpi": 600,
    "script": str(HERE.relative_to(BASE) / "make_figures_it.py").replace("\\", "/"),
    "generated_script_sha256": sha(HERE / "make_figures_it.py"),
    "captions_file": "figure_captions.md",
    "captions_bytes": (FIG / "figure_captions.md").stat().st_size,
    "captions_sha256": sha(FIG / "figure_captions.md"),
    "source_panels": {},
    "figures": {},
}

for name in panel_files:
    out["source_panels"][name] = {"bytes": (S2 / name).stat().st_size, "sha256": sha(S2 / name)}
out["source_panels"]["stage2_it_results.json"] = {
    "bytes": (S2 / "stage2_it_results.json").stat().st_size,
    "sha256": sha(S2 / "stage2_it_results.json"),
}

for label, spec in figures.items():
    stem = spec["stem"]
    src = FIG / spec["source_csv"]
    entry = {
        "png": meta(FIG / f"{stem}.png"),
        "tif": meta(FIG / f"{stem}.tif"),
        "source_csv": src.name,
        "source_csv_bytes": src.stat().st_size,
        "source_csv_sha256": sha(src),
        "source_csv_rows": len(rows(src)),
        "source_panels": spec["source_panels"],
        "panels": spec["panels"],
    }
    out["figures"][label] = entry

(FIG / "figure_sources.json").write_text(
    json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
)
print("wrote", FIG / "figure_sources.json")
for label, spec in figures.items():
    src = FIG / spec["source_csv"]
    print(label, "rows", len(rows(src)))
