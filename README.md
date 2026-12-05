# HullShield LCA-Twin v2 — first engineering sprint

This is a separate v2 working copy. It does not overwrite the original project.

## Run locally

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Run tests:

```bash
pytest -q
```

## What changed in this sprint

- A single coating-layer inventory (`coating_inventory.py`) now feeds both the paint take-off and LCA calculations.
- The boot-top area is explicitly included in the underwater coating take-off. This is a declared scenario assumption; a real vessel may use a separate boot-top stripe system.
- Five-year maintenance is represented by discrete application years (initial application at year 0, renewals before the end of the study horizon), not fractional recoating counts.
- VOC is reported as **VOC content in purchased coating**, not atmospheric VOC emissions.
- Copper is reported as **theoretical applied copper loading**, not marine release.
- Operational roughness is evaluated at annual midpoints over the five-year horizon and accumulated year by year.
- The underwater roughness proxy uses a declared 70/30 flat-bottom vs bilge/propeller area split and excludes boot-top from the hydrodynamic wetted-area average.
- The generic 35 µm roughness DFT uplift is disabled by default. Manufacturer target DFT should be used unless a project-specific allowance is justified.
- Seven automated tests cover geometry, maintenance scheduling, shared inventory consistency, roughness weighting, and input validation.

## Model boundary and limitations

This is a screening-level scenario model, not a verified ISO 14040/14044 study, Environmental Product Declaration, class-approved calculation, or ship-performance prediction. The hull surface is synthetic and parametric, not imported from CAD/offsets. The resistance model is friction-focused and retains v1 empirical roughness correction, divisor, propulsive efficiency, SFOC, and fuel carbon factor. It does not resolve total resistance, propeller/engine maps, weather, loading condition, route profile, or measured fouling.

Coating properties, primer/tie-coat properties, prices, GWP factors, transfer efficiency, A4-A5 factor, C1-C4 factor, and operational parameters remain provisional. Supplier TDS/SDS/EPD, product-specific LCA datasets, shipyard application records, and measured operational data are required before decision-grade use.

## Declared scenario assumptions

1. Boot-top is assigned to the underwater coating stack.
2. Full layer-stack renewal is assumed at each maintenance event.
3. 72% transfer efficiency is used in the five-year LCA material inventory. The paint take-off UI uses the selected application method's loss percentage.
4. 20 L packaging is assumed for paint ordering.
5. The 70/30 underwater roughness area split is a placeholder until CAD/scan-based zone areas exist.
6. The fuel penalty is a modelled difference relative to a clean-coating baseline, using annual midpoint condition estimates.
7. Cost includes estimated coating material and modelled fuel penalty only; it excludes labour, dry-docking, surface preparation, disposal charges, taxes, and financing.

## Suggested next sprint

Replace provisional data with a traceable data registry: manufacturer TDS/SDS/EPD references, publication identifiers, dataset versions, geography, declared unit, validity date, and uncertainty range. Then validate the resistance model against a documented reference case and add measured/CAD geometry ingestion.
