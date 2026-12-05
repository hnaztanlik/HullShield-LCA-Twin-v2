# HullShield data catalogue

The JSON files in this directory separate source records from model assumptions.

- `coating_products.json`: product-specific EPD records, retaining the declared unit (1 kg) and the published module values. These records are deliberately **not** mapped to the generic silicone/SPC/epoxy archetypes in `coating_physics.py`.
- `fuel_emission_factors.json`: IMO fuel-to-CO2 conversion factors in t CO2/t fuel. These are tank-to-wake CO2 factors, not well-to-wake lifecycle GHG intensities.
- `sources.json`: provenance register with dates, source type, URL, extracted fields, and limitations.

## Data governance rules

1. Never replace a generic model parameter with a manufacturer value until product identity, product form, declared/functional unit, geography, date, coating layer role, and system boundary have been checked.
2. EPD values per kg must not be treated as values per litre. Convert only with the matching product density and retain the conversion in the calculation audit trail.
3. Do not compare EPDs unless PCR, declared/functional unit, included life-cycle modules, impact assessment method, product function/performance, and validity are aligned.
4. Missing values remain null/unknown; do not silently impute them.
5. A manufacturer EPD is product-specific evidence, not proof that the HullShield hull-level LCA conforms to ISO 14040/14044 or EN 15804.
