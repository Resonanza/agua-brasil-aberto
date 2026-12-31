# Agua Brasil Aberto — ResonAnza Open Subsurface & Groundwater Evidence

Audited public-register cross-matches, hydrogeological models, legacy well-document audits, and reproducible Python scripts covering Brazil's onshore sedimentary basins and groundwater systems.

Built and authored by **Vinicius Freire**, founder of **ResonAnza** (architecture, scanned-PDF extraction & auditing, multi-register spatial pipelines, hydrogeological modeling, and reproducible scientific verification).

> **Public-interest science, clear business boundary:** Everything in this repository is derived strictly from public Brazilian and international datasets (ANP, SGB/SIAGAS, SGB/RIMAS, ANA/SNIRH, NASA GSFC / COST-G / GFZ G3P GRACE). Unfiled hardware prototypes, confidential commercial materials, and the internal `Orquestra` operational engine remain private. See [PUBLIC-VS-PRIVATE-MANIFEST.md](PUBLIC-VS-PRIVATE-MANIFEST.md).

---

## Live Interactive Explorer & Figures

- **Live Interactive Real Map & Explorer (EN / PT):** [https://resonanza.com.br/atlas/docs/index.html](https://resonanza.com.br/atlas/docs/index.html) — zoomable density map of the 1,526 ANP x SIAGAS screening records (counts per 0.25-degree cell, no individual wells; per-well results available on request) + the 76 Barcarena SIAGAS wells with a recorded pH + Paragominas RIMAS gap + Urucuia GRACE footprint, with searchable tables across **26 states**, **44 basins**, and **131 Para municipalities**.
- **Barcarena & Para Plain-Language Guide & Visual:** `data/regional/para-barcarena-water-plain-guide.md` and `figures/para-barcarena-groundwater-public-data.png` (76 Barcarena SIAGAS wells with a recorded pH: 20-252 m deep, mean pH 5.28, 51% without an aquifer label; Paragominas RIMAS planned 2012; no public installation record).
- **Shareable National Screening Map:** `figures/brazil-onshore-water-screening-map.png`
- **Multi-Basin Thermal & Hydrogeochemistry Figures:**
  - `figures/a01_bht_temperatura_profundidade.png` (1,858 BHT readings across 14 basins)
  - `figures/a01_gradiente_por_bacia.png` (Thermal gradient by basin vs. climatic surface normal)
  - `figures/a03_davisson_criss.png` (Reconcavo brines on the Davisson & Criss Basinal Fluid Line)
  - `figures/a03_sodio_x_cloreto.png` (Na vs. Cl against seawater and halite lines)

---

## Seven Audited Crossing Studies Included

| # | Crossing Study | Scope & Audited Numbers | Explicit Scientific Limit |
|---|---|---|---|
| 1 | **ANP x SIAGAS Proximity Screening** | **31,363** ANP oil wells x **157,282** SIAGAS water points with pH or conductivity on record (26 states): **1,303** abandoned (1,010) or injection/disposal (293) oil wells in **19 states** and **20 onshore basins** within 1 km of a registered freshwater well (~830 under stricter tubular/coordinate/in-use filters; 657 in Sergipe alone) + **223** oil wells ceded for water extraction. | Proximity is spatial triage only, **not** proof of contamination or hydraulic connection. Confirming risk requires casing, cement, depth, and water sampling. |
| 2 | **Legacy Well PDFs & Ion Charge-Balance Audit** | **8,099** scanned well PDFs indexed with extracted technical data, **8,134** well profiles, and **17,856** extracted water analysis rows. **485** legacy analyses pass a 5% ion charge-balance check (**385** with all 6 ions measured); **234** of 485 close within **0.1%** (strong indicator of sodium calculated by difference rather than measured). **114** formation-water records currently stand as candidates, not yet reviewed by a registered professional; values were read from public documents by machine and checked against the source by the author. | Closed balance <= 0.1% verifies OCR fidelity, not measured Na. High K/Na (>0.10 meq) flags KCl mud contamination. TDS = 0.65 * EC underestimates brines > 150 g/L. |
| 3 | **Multi-Basin Thermal Crossing (A01)** | **1,858** bottom-hole temperature (BHT) readings crossed across **14 basins**, plus spatial 15 km block validation in Potiguar (45 corrected temperatures: empirical curvature **5.3 C** error vs. single gradient 30.5 C/km at **6.3 C**). | Layer thermal conductivity and advection remain non-identifiable with current sparse BHT data; continuous temperature logs and core conductivity are required. |
| 4 | **Basinal Fluid Line & PHREEQC Crossing (A03)** | **260** filtered samples (205 Reconcavo, 55 Potiguar). Reconcavo brines track the Davisson & Criss Basinal Fluid Line (**slope 0.971, intercept 131** vs. literature 0.967 / 140); calcite slightly supersaturated in Reconcavo (SI +0.37) and undersaturated in Potiguar. | Compatible with Na-Ca exchange, not proof of mechanism. Gypsum dissolution rejected as an isolated driver (opposite Ca-SO4 trends). |
| 5 | **Potiguar Acu 3D Aquifer Model x Documented Casing** | **22,232-point** Acu aquifer model under spatially blocked cross-validation (**451** wells): **24 m** median error within <= 10 km (IC95 18-34 m), 55-70 m at 15-30 km (no validation wells beyond 30 km), 90% intervals covering **88.5% (399/451)**; crossed with **447** wells having documented casing (**67** below Acu top). | Accuracy degrades sharply with distance from control wells. Weak southern Apodi margin (base overpredicted ~84 m on 6 of 7 test wells) is explicitly flagged; faults not modeled. |
| 6 | **GRACE / G3P Satellite Gravity x ANA Aquifers** | Independent recalculation from NASA GSFC, COST-G, and GFZ G3P over **Urucuia** (**-36 +/- 16 km3**, 2002-2023, concentrated in a 2012-2017 step) and **Sao Francisco** (**-7.5 +/- 3.3 km3/yr**). | Spatial resolution is ~300 km (minimum useful area ~63,000 km2). Regional mass-balance context only; cannot validate 1 km local aquifer grids. |
| 7 | **Northern Region / Para Public Monitoring Gap** | **3,313** SIAGAS water points with pH or conductivity and **102** ANP wells indexed in Para, cross-checked against public SGB/CPRM RIMAS records: a federal monitoring station planned for **Paragominas (PA)** in 2012 (RIGeo 503ede08, p. 30) has no public installation record in current SGB/CPRM RIMAS catalogs (nearest active stations ~203-205 km away). | Public catalog coverage does not replace direct piezometric monitoring or local hydrogeological fieldwork. |

---

## Repository Structure

```text
agua-brasil-aberto/
├── README.md
├── PUBLIC-VS-PRIVATE-MANIFEST.md
├── CITATION.cff
├── .zenodo.json
├── LICENSE-CODE                               # GNU AGPL-3.0
├── LICENSE-DATA                               # CC BY-SA 4.0
├── data/
│   ├── national/
│   │   ├── summary_by_state.csv               # All 26 states
│   │   ├── summary_by_basin.csv               # All 44 basins
│   │   └── headline_metrics.json
│   ├── potiguar-acu/
│   │   ├── acu_validation_summary.json
│   │   └── limites_acu.json
│   ├── hydrochemistry/
│   │   ├── charge_balance_summary.json
│   │   └── a03_amostras_filtradas.csv
│   └── regional/
│       ├── grace_regional_summary.json
│       └── para_public_monitoring_gaps.md
├── figures/
│   ├── brazil-onshore-water-screening-map.png
│   ├── a01_bht_temperatura_profundidade.png
│   ├── a01_gradiente_por_bacia.png
│   ├── a03_davisson_criss.png
│   └── a03_sodio_x_cloreto.png
├── docs/
│   ├── index.html                             # Standalone State & Basin Explorer
│   ├── METHODOLOGY-AND-LIMITS.md
│   └── linkedin-release-post.md
├── models/
│   ├── horner.py                              # Standalone Horner BHT correction
│   ├── test_horner.py
│   ├── charge_balance_audit.py                # Standalone ion-balance + calc-Na detector
│   └── crossing_studies/                      # Sanitized A01 & A03 experimental scripts
├── scripts/
│   ├── reproduce_summary.py                   # Cross-checks headline metrics, state/basin tables and the map density grid
│   ├── build_map_cells.py                     # Builds the map density grid (needs the private per-well table)
│   └── audit_release.py                       # Privacy, IP, secret, and path hygiene gate
└── tests/
    └── test_release.py                        # End-to-end verification suite
```

> **Per-well screening table:** from this version on, the per-well ANP x SIAGAS 1 km screening table (1,526 rows) is not distributed in this repository. What is published are its aggregates: `summary_by_state.csv`, `summary_by_basin.csv` and the 0.25-degree density grid drawn on the interactive map. Per-well results are available on request. Versions already published remain under their licence.

---

## Reproduce & Audit Locally

Requires Python 3.10+ (standard library only for reproduction and audit):

```bash
python3 scripts/reproduce_summary.py
python3 scripts/audit_release.py
python3 -m unittest discover -s tests -v
```

---

## Resumo em Portugues

Este repositorio abre publicamente os estudos auditados, as bases derivadas por estado e bacia e os scripts reprodutiveis construidos na ResonAnza sobre aguas subterraneas e bacias terrestres no Brasil, cruzando exclusivamente dados publicos (ANP, SGB/SIAGAS, SGB/RIMAS, ANA/SNIRH e satelites GRACE/G3P).

- **Escopo:** 31.363 pocos ANP, 157.282 pontos de agua SIAGAS com pH ou condutividade, 1.303 pocos abandonados ou de injecao a ate 1 km de agua doce em 19 estados (~830 no filtro rigido), 223 pocos cedidos para captacao de agua, 8.099 PDFs indexados, 8.134 perfis, 17.856 linhas de analise quimica, 1.858 leituras de BHT em 14 bacias, modelo 3D do Acu (22.232 pontos), GRACE no Urucuia (-36 +/- 16 km3) e lacunas publicas de monitoramento no Para.
- **Limites explicitos:** proximidade e triagem, nao prova de contaminacao nem ligacao hidraulica; todos os denominadores, filtros e margens de erro estao publicados junto com os dados.
- **Tabela poco a poco:** a partir desta versao, a tabela poco a poco da triagem ANP x SIAGAS a 1 km (1.526 linhas) nao e distribuida neste repositorio. Ficam publicados os agregados: por estado, por bacia e a grade de densidade de 0,25 grau desenhada no mapa. Resultados poco a poco estao disponiveis sob pedido. As versoes ja publicadas continuam sob a licenca com que sairam.
- **Licencas:** codigo sob **GNU AGPL-3.0** (`LICENSE-CODE`) e dados/estudos sob **CC BY-SA 4.0** (`LICENSE-DATA`). O motor interno (`Orquestra`), prototipos de hardware sem deposito e materiais comerciais confidenciais permanecem privados.

---

## Licensing & Citation

- **Source code (`models/`, `scripts/`, `tests/`):** GNU Affero General Public License v3.0 (`AGPL-3.0-only`). See [LICENSE-CODE](LICENSE-CODE).
- **Derived datasets, figures, and studies (`data/`, `figures/`, `docs/`):** Creative Commons Attribution-ShareAlike 4.0 International (`CC-BY-SA-4.0`). See [LICENSE-DATA](LICENSE-DATA).
- **Citation:** See [CITATION.cff](CITATION.cff) and [.zenodo.json](.zenodo.json) (ready for GitHub-to-Zenodo DOI minting on tag `v1.0.0`).

> **Upstream Data Licensing Note:** CC BY-SA 4.0 applies to ResonAnza derived syntheses, studies, and curated tables. Raw upstream agency records (ANP, SGB/CPRM, ANA, ANEEL, INMET) and NASA/GFZ GRACE grids remain subject to their respective public-agency terms; no raw third-party PDF archives are redistributed here.
