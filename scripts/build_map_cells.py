"""Build the aggregated density grid (`MAP_CELLS`) embedded in docs/index.html.

The input is the per-well ANP x SIAGAS 1 km proximity screening table
(`oil_wells_near_freshwater_1km.csv`). That per-well table is PRIVATE: it is
not part of this repository and is not distributed with it. Only its
aggregates are published (state table, basin table and this density grid).
Without the private input this script cannot be run; the committed
`MAP_CELLS` constant is the published result.

Usage (maintainer only):

    python3 scripts/build_map_cells.py <path-to-private-per-well.csv>
    python3 scripts/build_map_cells.py <path-to-private-per-well.csv> --dry-run

What is written, one entry per non-empty grid cell:

    [cell_centre_lat, cell_centre_lon, abandoned, injection, ceded, total, "UF"]

- The grid is regular, 0.25 degree x 0.25 degree (about 27 km on a side).
- Coordinates are the CENTRE of the cell, never a well position.
- Counts are wells per screening category inside the cell.
- "UF" is the state, or states joined by "/", of the wells counted.
- No well name, exact coordinate, well status, distance, depth or water
  chemistry leaves this script.

Required input columns: lat, lon, screening_category, state_uf.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
HTML = ROOT / "docs" / "index.html"

CELL_DEG = 0.25
CATEGORIES = ("abandono_doce", "injecao_doce", "cedido")
CELLS_PREFIX = "const MAP_CELLS = "
DEG_PREFIX = "const MAP_CELL_DEG = "
LEGACY_PREFIX = "const MAP_WELLS = "


def build_cells(csv_path: pathlib.Path, cell_deg: float = CELL_DEG) -> list[list]:
    """Aggregate the private per-well rows into grid cells."""
    cells: dict[tuple[int, int], dict] = {}
    with csv_path.open(encoding="utf-8", newline="") as f:
        for n, row in enumerate(csv.DictReader(f), start=2):
            cat = row["screening_category"]
            if cat not in CATEGORIES:
                raise ValueError(f"line {n}: unknown screening_category {cat!r}")
            try:
                lat, lon = float(row["lat"]), float(row["lon"])
            except (TypeError, ValueError) as exc:
                raise ValueError(f"line {n}: missing or invalid coordinate") from exc
            key = (math.floor(lat / cell_deg), math.floor(lon / cell_deg))
            cell = cells.setdefault(key, {"counts": dict.fromkeys(CATEGORIES, 0), "ufs": set()})
            cell["counts"][cat] += 1
            if row.get("state_uf"):
                cell["ufs"].add(row["state_uf"])

    out = []
    for (i, j), cell in sorted(cells.items()):
        counts = [cell["counts"][c] for c in CATEGORIES]
        out.append(
            [
                round((i + 0.5) * cell_deg, 4),
                round((j + 0.5) * cell_deg, 4),
                *counts,
                sum(counts),
                "/".join(sorted(cell["ufs"])),
            ]
        )
    return out


def render_lines(cells: list[list], cell_deg: float = CELL_DEG) -> list[str]:
    return [
        f"{DEG_PREFIX}{cell_deg};",
        f"{CELLS_PREFIX}{json.dumps(cells, ensure_ascii=False)};",
    ]


def write_html(cells: list[list], html_path: pathlib.Path = HTML, cell_deg: float = CELL_DEG) -> None:
    """Replace the embedded constant in the page (also removes a legacy per-well constant)."""
    lines = html_path.read_text(encoding="utf-8").split("\n")
    kept, replaced = [], False
    for line in lines:
        if line.startswith(DEG_PREFIX):
            continue
        if line.startswith(CELLS_PREFIX) or line.startswith(LEGACY_PREFIX):
            if not replaced:
                kept.extend(render_lines(cells, cell_deg))
                replaced = True
            continue
        kept.append(line)
    if not replaced:
        raise SystemExit(f"No '{CELLS_PREFIX.strip()}' line found in {html_path}")
    html_path.write_text("\n".join(kept), encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("per_well_csv", type=pathlib.Path, help="private per-well screening table (not in this repository)")
    ap.add_argument("--dry-run", action="store_true", help="print the totals without touching docs/index.html")
    args = ap.parse_args()

    if not args.per_well_csv.is_file():
        print(
            "Input not found. The per-well table is private and is not in this repository.",
            file=sys.stderr,
        )
        return 2

    cells = build_cells(args.per_well_csv)
    totals = [sum(c[k] for c in cells) for k in (2, 3, 4, 5)]
    print(
        f"{len(cells)} cells of {CELL_DEG} deg: abandoned={totals[0]} injection={totals[1]} "
        f"ceded={totals[2]} total={totals[3]}"
    )
    if not args.dry_run:
        write_html(cells)
        print(f"Wrote MAP_CELLS to {HTML.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
