"""Deterministically cross-check the published aggregates against each other.

Run: python3 scripts/reproduce_summary.py
Exits non-zero if any published table disagrees with headline_metrics.json.

The per-well ANP x SIAGAS screening table is private and is not in this
repository, so nothing here is recomputed from individual wells. What is
checked is that every published aggregate tells the same story: the headline
metrics, the state table, the basin table, the regional tables and the density
grid (`MAP_CELLS`) embedded in docs/index.html.
"""

from __future__ import annotations

import csv
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]

CELLS_RX = re.compile(r"^const MAP_CELLS = (\[.*\]);\s*$", re.M)
CELL_DEG_RX = re.compile(r"^const MAP_CELL_DEG = ([0-9.]+);\s*$", re.M)


def read_csv(rel: str) -> list[dict]:
    with (ROOT / rel).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load_map_cells() -> tuple[float, list[list]]:
    """Parse the aggregated density grid embedded in the public page."""
    html = (ROOT / "docs/index.html").read_text(encoding="utf-8")
    m_cells, m_deg = CELLS_RX.search(html), CELL_DEG_RX.search(html)
    if not m_cells or not m_deg:
        raise SystemExit("MAP_CELLS / MAP_CELL_DEG not found in docs/index.html")
    return float(m_deg.group(1)), json.loads(m_cells.group(1))


def col_sum(rows: list[dict], col: str) -> int:
    return sum(int(r[col]) for r in rows)


def main() -> int:
    headline = json.loads((ROOT / "data/national/headline_metrics.json").read_text(encoding="utf-8"))
    states = read_csv("data/national/summary_by_state.csv")
    basins = read_csv("data/national/summary_by_basin.csv")
    barc = read_csv("data/regional/barcarena_public_siagas_wells.csv")
    pa_munis = read_csv("data/regional/para_municipalities_siagas.csv")
    hydro = json.loads((ROOT / "data/hydrochemistry/charge_balance_summary.json").read_text(encoding="utf-8"))
    grace = json.loads((ROOT / "data/regional/grace_regional_summary.json").read_text(encoding="utf-8"))
    acu = json.loads((ROOT / "data/potiguar-acu/acu_validation_summary.json").read_text(encoding="utf-8"))
    cell_deg, cells = load_map_cells()

    nat = headline["national_registers"]
    prox = headline["proximity_screening_1km"]
    reg = headline["regional_grace_and_north"]
    ab, inj, ced = (
        prox["abandoned_within_1km_freshwater"],
        prox["injection_or_disposal_within_1km_freshwater"],
        prox["ceded_for_water_extraction"],
    )
    ab_inj, total = prox["abandoned_or_injection_within_1km_total"], prox["total_records_exported"]

    state_rows_ok = all(
        int(r["abandoned_within_1km_freshwater"]) + int(r["injection_within_1km_freshwater"])
        == int(r["abandoned_or_injection_within_1km"])
        and int(r["abandoned_or_injection_within_1km"]) + int(r["ceded_for_water_extraction"])
        == int(r["total_proximity_and_ceded_records"])
        for r in states
    )
    basin_rows_ok = all(
        int(r["abandoned_within_1km_freshwater"]) + int(r["injection_within_1km_freshwater"])
        == int(r["abandoned_or_injection_within_1km"])
        for r in basins
    )
    states_with_ab_inj = sum(1 for r in states if int(r["abandoned_or_injection_within_1km"]) > 0)
    states_with_records = {r["state_uf"] for r in states if int(r["total_proximity_and_ceded_records"]) > 0}
    para = next(r for r in states if r["state_uf"] == "PA")
    barc_row = next(r for r in pa_munis if r["municipality"] == "Barcarena")

    # Density grid: counts only, on cell centres of a regular grid.
    cells_shape_ok = all(
        len(c) == 7
        and all(isinstance(v, int) and v >= 0 for v in c[2:6])
        and c[5] == c[2] + c[3] + c[4]
        and c[5] > 0
        and isinstance(c[6], str)
        for c in cells
    )
    cells_on_grid = all(
        abs((c[k] / cell_deg - 0.5) - round(c[k] / cell_deg - 0.5)) < 1e-9 for c in cells for k in (0, 1)
    )
    cells_unique = len({(c[0], c[1]) for c in cells}) == len(cells)
    cell_states = {uf for c in cells for uf in c[6].split("/") if uf}

    checks = [
        # Headline metrics, internally
        ("headline_abandoned_plus_injection", ab + inj, ab_inj),
        ("headline_total_records", ab + inj + ced, total),
        # State table against the headline
        ("state_table_abandoned_sum", col_sum(states, "abandoned_within_1km_freshwater"), ab),
        ("state_table_injection_sum", col_sum(states, "injection_within_1km_freshwater"), inj),
        ("state_table_abandoned_or_injection_sum", col_sum(states, "abandoned_or_injection_within_1km"), ab_inj),
        ("state_table_ceded_sum", col_sum(states, "ceded_for_water_extraction"), ced),
        ("state_table_total_records_sum", col_sum(states, "total_proximity_and_ceded_records"), total),
        ("state_table_rows_internally_consistent", state_rows_ok, True),
        ("states_with_abandoned_or_injection_within_1km", states_with_ab_inj, prox["states_with_abandoned_or_injection_within_1km"]),
        ("state_table_anp_wells_sum", col_sum(states, "anp_oil_wells_total"), nat["anp_oil_wells_total"]),
        ("state_table_siagas_wells_sum", col_sum(states, "siagas_water_wells_total"), nat["siagas_water_wells_total"]),
        # Basin table against the headline and the state table
        ("basin_table_abandoned_sum", col_sum(basins, "abandoned_within_1km_freshwater"), ab),
        ("basin_table_injection_sum", col_sum(basins, "injection_within_1km_freshwater"), inj),
        ("basin_table_abandoned_or_injection_sum", col_sum(basins, "abandoned_or_injection_within_1km"), ab_inj),
        ("basin_table_ceded_sum", col_sum(basins, "ceded_for_water_extraction"), ced),
        ("basin_table_rows_internally_consistent", basin_rows_ok, True),
        ("basin_table_anp_wells_sum", col_sum(basins, "anp_oil_wells_total"), nat["anp_oil_wells_total"]),
        ("basin_table_well_profiles_sum", col_sum(basins, "indexed_well_profiles"), nat["indexed_well_profiles"]),
        ("basin_table_water_analysis_rows_sum", col_sum(basins, "extracted_water_analysis_rows"), nat["extracted_water_analysis_rows"]),
        ("basin_table_source_files_sum", col_sum(basins, "indexed_source_files"), nat["indexed_source_files"]),
        # Density grid on the public page against the headline and the state table
        ("map_cells_abandoned_sum", sum(c[2] for c in cells), ab),
        ("map_cells_injection_sum", sum(c[3] for c in cells), inj),
        ("map_cells_ceded_sum", sum(c[4] for c in cells), ced),
        ("map_cells_total_sum", sum(c[5] for c in cells), total),
        ("map_cells_counts_only_and_consistent", cells_shape_ok, True),
        ("map_cells_on_grid_cell_centres", cells_on_grid, True),
        ("map_cells_unique", cells_unique, True),
        ("map_cells_states_match_state_table", sorted(cell_states), sorted(states_with_records)),
        # Regional tables
        ("para_siagas_total_sum", col_sum(pa_munis, "siagas_wells"), reg["para_siagas_water_wells"]),
        ("para_state_row_siagas", int(para["siagas_water_wells_total"]), reg["para_siagas_water_wells"]),
        ("para_state_row_anp", int(para["anp_oil_wells_total"]), reg["para_anp_wells"]),
        ("grace_summary_para_siagas", grace["para_siagas_water_wells"], reg["para_siagas_water_wells"]),
        ("grace_summary_para_anp", grace["para_anp_wells"], reg["para_anp_wells"]),
        ("barcarena_public_wells_exported", len(barc), 76),
        ("barcarena_municipality_row", int(barc_row["siagas_wells"]), len(barc)),
        # Topic summaries repeated in the headline file
        ("hydrochemistry_summary_matches_headline", {k: hydro[k] for k in hydro}, {k: headline["hydrochemistry_audit"][k] for k in hydro}),
        ("acu_summary_matches_headline", {k: acu[k] for k in acu}, {k: headline["potiguar_acu_model"][k] for k in acu}),
    ]

    failed = []
    for name, observed, expected in checks:
        ok = observed == expected
        shown = observed if isinstance(observed, (int, bool)) else "(structure)"
        shown_exp = expected if isinstance(expected, (int, bool)) else "(structure)"
        print(f"[{'OK' if ok else 'FAIL'}] {name}: observed={shown} expected={shown_exp}")
        if not ok:
            failed.append(name)

    if failed:
        print("REPRODUCTION FAILED:", ", ".join(failed), file=sys.stderr)
        return 1

    print(
        f"\nALL {len(checks)} CHECKS PASSED: {ab_inj} abandoned/injection wells <= 1 km "
        f"across {states_with_ab_inj} states (+ {ced} ceded wells; {len(states)} states, {len(basins)} basins, "
        f"{len(cells)} density cells of {cell_deg} deg)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
