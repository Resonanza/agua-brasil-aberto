"""End-to-end verification suite for Agua Brasil Aberto."""

from __future__ import annotations

import json
import pathlib
import re
import subprocess
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "models"))

from charge_balance_audit import audit_water_analysis  # noqa: E402

# ANP oil-well names look like "7-ABC-12D-SE" (category digit, field code, number, state).
# The per-well screening table is private, so none may appear in the public pages
# or in the national tables.
OIL_WELL_NAME_RX = re.compile(r"\b\d-[A-Z]{1,5}-\d+[A-Z]{0,2}-[A-Z]{2,3}\b")
PRIVATE_PER_WELL_TABLE = "data/national/oil_wells_near_freshwater_1km.csv"
TEXT_SUFFIXES = {".html", ".md", ".txt", ".csv", ".json", ".js", ".svg", ".geojson"}


class TestReleaseIntegrity(unittest.TestCase):
    def test_reproduce_summary(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(ROOT / "scripts/reproduce_summary.py")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_privacy_ip_and_secret_audit(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(ROOT / "scripts/audit_release.py")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_charge_balance_flags_calculated_sodium(self) -> None:
        # Exact stoichiometric NaCl balance -> 0.0% error -> flags suspected calculated Na
        res = audit_water_analysis({"Na": 229.8977, "Cl": 354.53})
        self.assertTrue(res.passes_5pct)
        self.assertTrue(res.suspected_calculated_na)
        self.assertFalse(res.suspected_kcl_mud)

    def test_charge_balance_flags_kcl_mud(self) -> None:
        # High K/Na molar ratio (>0.10 meq)
        res = audit_water_analysis({"Na": 230.0, "K": 100.0, "Cl": 445.0})
        self.assertTrue(res.passes_5pct)
        self.assertTrue(res.suspected_kcl_mud)

    def test_required_public_artifacts_exist(self) -> None:
        required = [
            "README.md",
            "PUBLIC-VS-PRIVATE-MANIFEST.md",
            "AUDIT-REPORT.md",
            "CITATION.cff",
            ".zenodo.json",
            "LICENSE-CODE",
            "LICENSE-DATA",
            "docs/index.html",
            "docs/engineering.html",
            "docs/references.md",
            "docs/barcarena.html",
            "docs/potiguar.html",
            "docs/METHODOLOGY-AND-LIMITS.md",
            "scripts/run_all_demos.py",
            "scripts/build_map_cells.py",
            "deploy/azure/Dockerfile",
            "deploy/azure/server.py",
            "deploy/azure/README.md",
            "figures/brazil-onshore-water-screening-map.png",
            "figures/para-barcarena-groundwater-public-data.png",
            "figures/engineering-architecture-and-benchmarks.png",
            "figures/acu_cross_section_ns.svg",
            "data/national/summary_by_state.csv",
            "data/national/summary_by_basin.csv",
            "data/engineering/architecture_and_benchmarks.json",
            "data/potiguar-acu/aquifero_acu.json",
            "data/regional/para_municipalities_siagas.csv",
            "data/regional/barcarena_public_siagas_wells.csv",
            "data/regional/para_public_monitoring_gaps.md",
        ]
        for rel in required:
            self.assertTrue((ROOT / rel).is_file(), f"Missing required artifact: {rel}")

    def test_per_well_table_is_not_published(self) -> None:
        self.assertFalse(
            (ROOT / PRIVATE_PER_WELL_TABLE).exists(),
            f"{PRIVATE_PER_WELL_TABLE} is private and must not be in the repository",
        )
        leftovers = [
            str(p.relative_to(ROOT))
            for p in (ROOT / "data").rglob("*")
            if p.is_file() and "oil_wells_near_freshwater" in p.name
        ]
        self.assertEqual(leftovers, [], "Per-well screening table found under data/")
        for rel in ("docs/index.html", "index.html"):
            html = (ROOT / rel).read_text(encoding="utf-8")
            self.assertNotIn("MAP_WELLS", html, f"{rel} still embeds the per-well constant")
            self.assertNotIn("oil_wells_near_freshwater_1km.csv", html, f"{rel} still links the per-well table")

    def test_no_oil_well_names_in_public_pages_or_national_data(self) -> None:
        hits = []
        for base in ("docs", "data/national"):
            for p in sorted((ROOT / base).rglob("*")):
                if not p.is_file() or p.suffix.lower() not in TEXT_SUFFIXES:
                    continue
                found = OIL_WELL_NAME_RX.findall(p.read_text(encoding="utf-8", errors="replace"))
                if found:
                    hits.append(f"{p.relative_to(ROOT)}: {len(found)} name(s), e.g. {found[0]}")
        self.assertEqual(hits, [], "Oil-well names found in public pages or national data")

    def test_map_embeds_aggregated_cells_only(self) -> None:
        html = (ROOT / "docs/index.html").read_text(encoding="utf-8")
        m_cells = re.search(r"^const MAP_CELLS = (\[.*\]);\s*$", html, re.M)
        m_deg = re.search(r"^const MAP_CELL_DEG = ([0-9.]+);\s*$", html, re.M)
        self.assertIsNotNone(m_cells, "MAP_CELLS constant missing from docs/index.html")
        self.assertIsNotNone(m_deg, "MAP_CELL_DEG constant missing from docs/index.html")
        deg = float(m_deg.group(1))
        self.assertGreaterEqual(deg, 0.25, "Density grid must not be finer than 0.25 degree")
        cells = json.loads(m_cells.group(1))
        self.assertGreater(len(cells), 0)
        for c in cells:
            # [centre lat, centre lon, abandoned, injection, ceded, total, "UF" or "UF/UF"]
            self.assertEqual(len(c), 7, f"Unexpected cell shape: {c}")
            for k in (0, 1):
                steps = c[k] / deg - 0.5
                self.assertAlmostEqual(steps, round(steps), places=9, msg=f"Not a cell centre: {c}")
            self.assertTrue(all(isinstance(v, int) and v >= 0 for v in c[2:6]), f"Counts must be integers: {c}")
            self.assertEqual(c[5], c[2] + c[3] + c[4], f"Total differs from category sum: {c}")
            self.assertRegex(c[6], r"^[A-Z]{2}(/[A-Z]{2})*$", f"Only state codes allowed: {c}")


if __name__ == "__main__":
    unittest.main()
