# Release Audit Report — Agua Brasil Aberto (Brazil Open Subsurface Water Atlas)

**Audit Date:** 2026-12-24 (automated checks re-run 2026-12-28)  
**Repository:** `prinny2/agua-brasil-aberto` (License: `AGPL-3.0-only` for code; `CC-BY-SA-4.0` for derived data, visuals, and studies)  
**Author & Architect:** Vinicius Freire (Founder, ResonAnza)


> **Audit Scope Note:** `scripts/audit_release.py` and `scripts/reproduce_summary.py` are automated pre-release hygiene and cross-total gates; they do not substitute for an independent third-party code security or scientific peer audit.

---

## 1. Automated Verification Summary

| Check | Command | Result | Scope |
|---|---|---|---|
| Data & Cross-Total Reproduction | `python3 scripts/reproduce_summary.py` | **PASSED (37/37)** | Cross-checks the published aggregates of the 1,526 ANP x SIAGAS screening records (1,010 abandoned + 293 injection across 19 states + 223 ceded): headline metrics, 26 state totals, 44 basin totals and the 136-cell map density grid, plus 3,313 Para SIAGAS water points across 131 municipalities and 76 Barcarena wells. The per-well table is private and is not recomputed here. |
| Privacy, Secret & Unfiled-IP Gate | `python3 scripts/audit_release.py` | **PASSED (0 violations)** | Scans every text file (`README`, `docs/`, `data/`, `models/`, `scripts/`, `tests/`, `.svg`) for local macOS paths, API keys, private keys, unfiled hardware markers, private company dossiers, internal SMTP/auth symbols, and single-founder phrasing. |
| Release Integrity Unit Suite | `python3 -m unittest discover -s tests -v` | **PASSED (8/8)** | Verifies reproduction script, privacy/IP audit, stoichiometric calculated-Na detection, KCl mud detection, required public artifacts, absence of the per-well screening table, absence of oil-well names in `docs/` and `data/national/`, and that the map embeds aggregated grid cells only. |
| Horner BHT Physics Unit Suite | `python3 -m unittest discover -s models -p "test_*.py" -v` | **PASSED (5/5)** | Verifies number parsing, warming Horner regression, flat-copy trap rejection (`armadilha_agp`), inverted cooling rejection, and Harrison (1983) depth bounds. |

---

## 2. Scale by Processing Stage (Explicit Separation)

| Stage | Audited Figure | Epistemic Class | Explicit Limit |
|---|---|---|---|
| Historical ANP PDF Inventory | **52,701** PDFs (~19,900 scanned) | Inventory | Inventory count only; not all 52,701 PDFs have been fully extracted. |
| Structured Data Extraction | **8,099** PDFs, **8,134** profiles, **17,856** water rows | Extracted | Parsed values carry file/page provenance where from scanned sheets; subject to unit/OCR checks. |
| Vision OCR Candidate Audit | **729** candidates -> **377** accepted (**360** meq-proven) | Audited | **352** complex/no-meq candidates remain explicitly queued for human review. |
| Cloud Storage Integrity | **74,201** files (**286.6 GB**) on Azure ZRS + **2,478** East US copy | Verified Hash | 100% SHA-256 readback verified; GPU VM quota remains 0 pending support ticket. |
| ANP x SIAGAS Spatial Screening | **1,526** records (**1,303** <=1km + **223** ceded) across **44** basins & **26** states, published as state, basin and 0.25-degree grid aggregates | Estimated Screening | Proximity is triage only (~830 strict filter); NOT proof of contamination or hydraulic connection. |
| Potiguar Acu 3D Model | **451** wells, **22,232** grid cells | Spatial Cross-Validation | **24 m** median top error within <=10 km (95% CI 18–34 m); 55–70 m at 15–30 km (no validation wells >30 km); 90% PI covers **88.5%** (399/451). Southern Apodi base weak. |
| Hydrochemistry Balance Audit | **485** pass 5% (**385** 6-ion measured); **234** <= 0.1% | Calculated / Flagged | Balance <=0.1% strongly signals Na calculated by difference; **114** formation-water candidate records, not yet reviewed by a registered professional (values were read from public documents by machine and checked against the source by the author). |
| GRACE / G3P Regional Water | **-36 +/- 16 km3** (Urucuia, 2002–2023) | Estimated Regional | ~300 km resolution; regional scale only, cannot validate 1 km local grids. |
| Para & Barcarena Baseline | **3,313** Para water points (**76** Barcarena wells) | Observed Public Register | 51% of Barcarena wells (39/76) lack aquifer labels; Paragominas 2012 RIMAS station uninstalled. Proves monitoring gap only. |

---

## 3. Public vs. Private Boundary Enforcement

- **Published under AGPL-3.0 / CC BY-SA 4.0:** National state and basin CSVs, the 0.25-degree density grid of the 1 km screening, Barcarena/Para municipal CSVs, Potiguar Acu cross-section & validation metrics, standalone `horner.py` and `charge_balance_audit.py`, sanitized `A01`/`A03` science scripts, interactive Leaflet Atlas (`docs/index.html`), Engineering Case Studies (`docs/engineering.html`), regional pages (`docs/barcarena.html`, `docs/potiguar.html`), and reproducible gates.
- **Strictly Excluded:** The per-well ANP x SIAGAS 1 km screening table (provided on request; versions already published remain under their licence), proprietary `Orquestra` internal orchestration engine, SwiftUI/macOS app internals, unfiled hardware prototypes and field stations, private company dossiers/correspondence/pricing, raw multi-GB PDF dumps, and credentials/tokens.
