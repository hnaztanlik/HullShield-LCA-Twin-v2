"""Single source of truth for coating layers used by paint and LCA modules.
All primer/tie-coat data and several factors are provisional assumptions.
"""
from __future__ import annotations
from coating_physics import COATING_SYSTEMS

# Values are inherited or retained from v1 and are NOT supplier-verified.
COMMON_LAYERS = {
    "uw_primer": {"name": "Anti-Corrosive Epoxy Primer", "dft_um": 150.0, "solids_pct": 72.0, "voc_g_l": 250.0, "gwp_kg_l": 2.8, "price_eur_l": 24.0, "source_status": "provisional_assumption"},
    "uw_tie": {"name": "Silicone/Epoxy Tie-Coat", "dft_um": 100.0, "solids_pct": 68.0, "voc_g_l": 220.0, "gwp_kg_l": 2.6, "price_eur_l": 32.0, "source_status": "provisional_assumption"},
    "top_primer": {"name": "High-Build Epoxy Primer + Fairing Sealer", "dft_um": 120.0, "solids_pct": 70.0, "voc_g_l": 240.0, "gwp_kg_l": 2.9, "price_eur_l": 28.0, "source_status": "provisional_assumption"},
}


def get_layer_inventory(areas: dict, uw_coating: str, top_coating: str) -> list[dict]:
    """Return a common layer inventory; boot-top is assigned to UW system by assumption."""
    uw_area = float(areas.get("underwater_coated_m2", areas["underwater_m2"] + areas.get("boottop_m2", 0.0)))
    top_area = float(areas["topside_m2"])
    uw, top = COATING_SYSTEMS[uw_coating], COATING_SYSTEMS[top_coating]
    uw_finish_price = uw["cost_per_m2_eur"] * 0.65  # inherited v1 price proxy
    top_finish_price = top["cost_per_m2_eur"] * 0.85  # inherited v1 price proxy
    return [
        {"zone": "underwater", "layer": "primer", "area_m2": uw_area, **COMMON_LAYERS["uw_primer"]},
        {"zone": "underwater", "layer": "tie_coat", "area_m2": uw_area, **COMMON_LAYERS["uw_tie"]},
        {"zone": "underwater", "layer": "finish", "area_m2": uw_area, "name": uw_coating,
         "dft_um": uw["dft_um"], "solids_pct": uw["solid_volume_pct"], "voc_g_l": uw["voc_g_per_l"],
         "gwp_kg_l": uw["gwp_a1_a3_kg_co2_per_l"], "price_eur_l": uw_finish_price,
         "copper_g_m2": uw["biocide_copper_g_m2"], "source_status": "provisional_assumption"},
        {"zone": "topside", "layer": "primer", "area_m2": top_area, **COMMON_LAYERS["top_primer"]},
        {"zone": "topside", "layer": "finish", "area_m2": top_area, "name": top_coating,
         "dft_um": top["dft_um"], "solids_pct": top["solid_volume_pct"], "voc_g_l": top["voc_g_per_l"],
         "gwp_kg_l": top["gwp_a1_a3_kg_co2_per_l"], "price_eur_l": top_finish_price,
         "copper_g_m2": 0.0, "source_status": "provisional_assumption"},
    ]


def litres_at_transfer_efficiency(layer: dict, transfer_efficiency: float) -> float:
    if not 0 < transfer_efficiency <= 1:
        raise ValueError("Transfer efficiency must be in (0, 1].")
    if layer["solids_pct"] <= 0 or layer["dft_um"] < 0 or layer["area_m2"] < 0:
        raise ValueError("Invalid layer inventory values.")
    theoretical = layer["area_m2"] * layer["dft_um"] / (10.0 * layer["solids_pct"])
    return theoretical / transfer_efficiency
