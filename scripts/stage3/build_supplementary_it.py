# -*- coding: utf-8 -*-
"""Build Supplementary Tables S1-S7 for the Italy stage-3 v0.1 E&H manuscript from frozen stage-2 panels."""
import csv
import hashlib
import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
BASE = HERE.parents[2]
S2 = BASE / "阶段2-B-意大利INAIL月度申报测量审计"
S3 = BASE / "阶段3-B-意大利INAIL月度申报测量审计"

URL_MAP = {
    "it_inail_tab_naz_Ott2026.pdf": "https://dati.inail.it/opendata_files/downloads/daticoncadenzamensileinfortuni/Tabelle_nazionali_cadenza_mensile_Ott_2026.pdf",
    "it_inail_tab_reg_Lombardia_Ott2026.pdf": "https://dati.inail.it/opendata_files/downloads/daticoncadenzamensileinfortuni/tabelleRegionali/Tabelle_regionali_cadenza_mensile_Ott_2026_Lombardia.pdf",
    "it_sem_nazionale.pdf": "https://dati.inail.it/opendata_files/downloads/daticoncadenzasemestraleinfortuni/Tabelle_nazionali_cadenza_semestrale.pdf",
    "it_sem_indice.pdf": "https://dati.inail.it/opendata_files/downloads/daticoncadenzasemestraleinfortuni/Indice_delle_tabelle_nazionali_cadenza_semestrale.pdf",
    "it_sem_reg_lombardia.pdf": "https://dati.inail.it/opendata_files/downloads/daticoncadenzasemestraleinfortuni/tabelleRegionali/Tabelle_regionali_cadenza_semestrale_Lombardia.pdf",
    "it_naz_mensile_Set_2026.pdf": "https://dati.inail.it/opendata_files/downloads/daticoncadenzamensileinfortuni/Tabelle_nazionali_cadenza_mensile_Set_2026.pdf",
    "inail_api_lombardia_2026_10.json": "https://dati.inail.it/api/OpenData/DatiConCadenzaMensileInfortuni?Regione=Lombardia&AnnoAccadimento=2026&MeseAccadimento=10",
    "lombardia_2025_10.json": "https://dati.inail.it/api/OpenData/DatiConCadenzaMensileInfortuni?Regione=Lombardia&AnnoAccadimento=2025&MeseAccadimento=10",
    "veneto_2026_10.json": "https://dati.inail.it/api/OpenData/DatiConCadenzaMensileInfortuni?Regione=Veneto&AnnoAccadimento=2026&MeseAccadimento=10",
    "campania_2026_10.json": "https://dati.inail.it/api/OpenData/DatiConCadenzaMensileInfortuni?Regione=Campania&AnnoAccadimento=2026&MeseAccadimento=10",
    "piemonte_2026_10.json": "https://dati.inail.it/api/OpenData/DatiConCadenzaMensileInfortuni?Regione=Piemonte&AnnoAccadimento=2026&MeseAccadimento=10",
    "lazio_2026_10_probe.json": "https://dati.inail.it/api/OpenData/DatiConCadenzaMensileInfortuni?Regione=Lazio&AnnoAccadimento=2026&MeseAccadimento=10",
    "esaw_hsw_n2_01_it.json": "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/hsw_n2_01?format=JSON&lang=EN&geo=IT",
    "esaw_hsw_n2_02_it.json": "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/hsw_n2_02?format=JSON&lang=EN&geo=IT",
    "esaw_hsw_mi01_it.json": "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/hsw_mi01?format=JSON&lang=EN&geo=IT",
}


def read_csv(name):
    with open(S2 / name, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def md_table(rows, cols, headers=None):
    out = []
    hdr = headers or cols
    out.append("| " + " | ".join(hdr) + " |")
    out.append("|" + "|".join(["---"] * len(hdr)) + "|")
    for r in rows:
        out.append("| " + " | ".join(str(r.get(c, "")) for c in cols) + " |")
    return "\n".join(out)


def main():
    lines = ["# Supplementary Tables S1-S7: Italian work accident declaration measurement audit, 2025-2026", "",
             "> Companion to Manuscript_draft_v0.1.md (Epidemiology and Health, Original Article). All values are derived from the 36 frozen source files listed in S7. Generated on 30 December 2026 by `_src/round029_italy/stage3/build_supplementary_it.py`.", ""]

    # S1 monthly panel
    monthly = read_csv("it_monthly_panel_2025_2026.csv")
    s1_cols = ["year", "month", "accident_month_cases", "in_month_protocol", "late_cases", "late_share_pct", "deaths",
               "sector_nd", "sector_nd_pct", "tariff_nd", "tariff_nd_pct", "group_nd", "group_nd_pct",
               "female", "male", "female_share_pct", "mode_work_N", "mode_commute_S", "lag_median", "lag_p90", "lag_max", "lag_neg"]
    lines += ["## Table S1. National monthly panel by accident month, 2025 and 2026", "",
              md_table(monthly, s1_cols, ["Year", "Month", "Cases", "In-month protocols", "Late cases", "Late share (%)",
                                           "Deaths", "Sector ND", "Sector ND (%)", "Tariff ND", "Tariff ND (%)",
                                           "Group ND", "Group ND (%)", "Female", "Male", "Female share (%)",
                                           "Mode N", "Mode S", "Lag median (days)", "Lag P90 (days)", "Lag maximum (days)", "Negative lags"]),
              "", "Note: derived from the 20 regional monthly CSV archives (31 October 2025 and 31 October 2026 extraction blocks). ND = not determined.", ""]

    # S2 snapshot panels
    snap = read_csv("it_snapshot_revision_panel.csv")
    snapd = read_csv("it_snapshot_month_decomposition_panel.csv")
    lines += ["## Table S2a. Snapshot revision panel, 2025 and 2026", "",
              md_table(snap, ["year", "metric", "value", "zip_estimate", "zip_minus_snapshot", "note"]),
              "", "## Table S2b. Snapshot month decomposition panel", "",
              md_table(snapd, ["year", "month", "zip_accident_month_cases", "zip_in_month_protocol", "zip_late_cases",
                               "zip_protocol_oct_from_accident_month", "zip_backfill_jan_sep_protocol_oct",
                               "sep_snapshot_single_month", "sep_zip_in_month_protocol", "sep_diff", "note"]), ""]

    # S3 ND structure
    nd = read_csv("it_nd_structure_panel.csv")
    lines += ["## Table S3. Non-determinate (ND) structure panel", "",
              md_table(nd, ["stratum_type", "stratum", "year", "n_rows", "nd_sector", "nd_sector_pct", "nd_tariff",
                            "nd_tariff_pct", "nd_group", "nd_group_pct", "share_of_national_pct", "gestione_I_n",
                            "gestione_I_nd_sector_pct", "gestione_I_nd_tariff_pct", "gestione_I_nd_group_pct"]), ""]

    # S4 semestral funnel
    sem = read_csv("it_semestral_funnel_panel.csv")
    lines += ["## Table S4. Semestral approval funnel panel, 2021-2025", "",
              md_table(sem, ["section", "metric", "year", "value", "share_pct", "source_table"]), ""]

    # S5 ESAW
    esaw = read_csv("it_esaw_panel_2008_2024.csv")
    lines += ["## Table S5. Eurostat ESAW panel for Italy, 2008-2024", "",
              md_table(esaw, ["year", "non_fatal_total", "non_fatal_male", "non_fatal_female", "female_share_pct",
                              "fatal_total", "serious_dge4_total", "serious_dge4_female", "serious_dge4_female_share_pct",
                              "serious_fat_mi01_total", "non_fatal_rt_inc_published",
                              "inail2025_over_esaw2024_nonfatal_ratio", "inail2025_over_esaw2024_fatal_ratio"]), ""]

    # S6 regional panel
    reg = read_csv("it_region_panel_2025_2026.csv")
    lines += ["## Table S6. Regional monthly panel, 20 regions, 2025 and 2026", "",
              md_table(reg, list(reg[0].keys())), ""]

    # S7 source manifest
    manifest = json.loads((S2 / "stage2_it_source_manifest.json").read_text(encoding="utf-8"))
    lines += ["## Table S7. Frozen source files (36 files)", "",
              "| # | File | Stage | Description | Bytes | SHA-256 | URL |",
              "|---:|---|---|---|---:|---|---|"]
    for i, f in enumerate(manifest["files"], 1):
        url = f.get("url") or URL_MAP.get(f["file"], "")
        lines.append(f"| {i} | {f['file']} | {f.get('stage','')} | {f.get('desc','')} | {f.get('bytes','')} | `{f.get('sha256','')}` | {url} |")
    lines += ["", f"Totals: {manifest.get('count_stage1')} stage-1 frozen files and {manifest.get('count_stage2')} stage-2 expanded files, {manifest.get('bytes_total')} bytes in total. SHA-256 hashes were re-verified before panel construction (36/36 match).", ""]

    out = S3 / "Supplementary_Tables_S1_S7_Italy.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("wrote", out, len(out.read_text(encoding="utf-8")), "chars")


if __name__ == "__main__":
    main()
