"""Scenario-based 5-year coating LCA estimate; not a verified ISO-compliant study."""
from __future__ import annotations
import math
import pandas as pd
from coating_physics import COATING_SYSTEMS, simulate_twin_state, compute_hydro_penalty, area_weighted_underwater_roughness
from coating_inventory import get_layer_inventory, litres_at_transfer_efficiency

HORIZON_YR = 5
TRANSFER_EFFICIENCY = 0.72
A4_A5_KG_CO2E_PER_L = 0.45       # provisional v1 factor
C1_C4_KG_CO2E_PER_M2_APP = 0.85  # provisional v1 factor


def maintenance_years(service_life_yr: float, horizon_yr: int = HORIZON_YR) -> list[int]:
    """Initial application at year 0, then discrete renewals strictly before horizon."""
    if service_life_yr <= 0 or horizon_yr <= 0:
        raise ValueError("Service life and horizon must be positive.")
    years, year = [], 0.0
    while year < horizon_yr - 1e-9:
        years.append(int(round(year)))
        year += service_life_yr
    return years


def _annual_hydro_series(lwl_m, areas, speed_knots, idle_ratio, sea_temp_c, uv_index, uw_coating, top_coating, horizon_yr):
    uw = COATING_SYSTEMS[uw_coating]
    annual = []
    for year in range(1, horizon_yr + 1):
        midpoint_days = int((year - 0.5) * 365)
        zones = simulate_twin_state(midpoint_days, idle_ratio, sea_temp_c, uv_index, uw_coating, top_coating)
        avg_ks = area_weighted_underwater_roughness(zones)
        hydro = compute_hydro_penalty(lwl_m, areas["underwater_m2"], speed_knots, avg_ks, uw["initial_ks_um"])
        annual.append({"year": year, **hydro})
    return annual


def calculate_5yr_coating_lca(lwl_m: float, areas: dict, speed_knots: float, idle_ratio: float,
                              sea_temp_c: float, uv_index: float, uw_coating: str,
                              top_coating: str, transfer_efficiency: float = TRANSFER_EFFICIENCY,
                              horizon_yr: int = HORIZON_YR) -> dict:
    """Estimate material, operation, and end-of-life indicators for a 5-year scenario.

    Boot-top is assigned to the underwater coating system. Full layer-stack renewal
    is assumed at every maintenance event. Both are explicit scenario assumptions.
    """
    if not 0 < transfer_efficiency <= 1:
        raise ValueError("Transfer efficiency must be in (0, 1].")
    uw, top = COATING_SYSTEMS[uw_coating], COATING_SYSTEMS[top_coating]
    uw_years = maintenance_years(uw["service_life_yr"], horizon_yr)
    top_years = maintenance_years(top["service_life_yr"], horizon_yr)
    layers = get_layer_inventory(areas, uw_coating, top_coating)
    uw_apps, top_apps = len(uw_years), len(top_years)

    total_l, a1a3_kg, voc_content_kg, applied_copper_kg, cost_eur = 0.0, 0.0, 0.0, 0.0, 0.0
    for layer in layers:
        apps = uw_apps if layer["zone"] == "underwater" else top_apps
        litres_per_app = litres_at_transfer_efficiency(layer, transfer_efficiency)
        litres = litres_per_app * apps
        total_l += litres
        a1a3_kg += litres * layer["gwp_kg_l"]
        voc_content_kg += litres * layer["voc_g_l"] / 1000.0
        cost_eur += litres * layer["price_eur_l"]
        if layer["zone"] == "underwater" and layer.get("copper_g_m2", 0):
            applied_copper_kg += layer["area_m2"] * layer["copper_g_m2"] * apps / 1000.0

    a4a5_kg = total_l * A4_A5_KG_CO2E_PER_L
    hydro_series = _annual_hydro_series(lwl_m, areas, speed_knots, idle_ratio, sea_temp_c, uv_index, uw_coating, top_coating, horizon_yr)
    b_operational_kg = sum(x["extra_co2_ton_yr"] for x in hydro_series) * 1000.0
    fuel_penalty_eur = sum(x["extra_cost_eur_yr"] for x in hydro_series)
    treated_area_applications = areas.get("underwater_coated_m2", areas["underwater_m2"] + areas.get("boottop_m2", 0)) * uw_apps + areas["topside_m2"] * top_apps
    c1c4_kg = treated_area_applications * C1_C4_KG_CO2E_PER_M2_APP
    total_gwp_kg = a1a3_kg + a4a5_kg + b_operational_kg + c1c4_kg

    return {
        "horizon_yr": horizon_yr,
        "uw_maintenance_years": uw_years, "top_maintenance_years": top_years,
        "uw_applications": uw_apps, "top_applications": top_apps,
        "total_paint_liters": round(total_l, 1),
        "voc_content_kg": round(voc_content_kg, 1),
        "applied_copper_kg": round(applied_copper_kg, 1),
        "gwp_a1_a3_ton": round(a1a3_kg / 1000, 3),
        "gwp_a4_a5_ton": round(a4a5_kg / 1000, 3),
        "gwp_b1_b5_ton": round(b_operational_kg / 1000, 3),
        "gwp_c1_c4_ton": round(c1c4_kg / 1000, 3),
        "total_gwp_ton": round(total_gwp_kg / 1000, 3),
        "material_cost_eur": round(cost_eur, 0),
        "fuel_penalty_eur": round(fuel_penalty_eur, 0),
        "total_cost_eur": round(cost_eur + fuel_penalty_eur, 0),
        "annual_hydro": hydro_series,
        "data_quality": "Provisional: factors and coating properties require supplier/literature verification.",
    }


def compare_all_underwater_systems(lwl_m: float, areas: dict, speed_knots: float,
                                   idle_ratio: float, sea_temp_c: float, uv_index: float,
                                   top_coating: str) -> pd.DataFrame:
    rows = []
    for name, spec in COATING_SYSTEMS.items():
        if spec["category"] != "Underwater":
            continue
        result = calculate_5yr_coating_lca(lwl_m, areas, speed_knots, idle_ratio, sea_temp_c, uv_index, name, top_coating)
        rows.append({
            "Su Altı Boya Sistemi": name,
            "Bakım yılları": ", ".join(map(str, result["uw_maintenance_years"])),
            "Toplam VOC içeriği (kg)": result["voc_content_kg"],
            "Teorik uygulanan bakır (kg)": result["applied_copper_kg"],
            "A1-A3 Üretim (t CO₂e)": result["gwp_a1_a3_ton"],
            "A4-A5 Uygulama (t CO₂e)": result["gwp_a4_a5_ton"],
            "B1-B5 Operasyonel fark (t CO₂e)": result["gwp_b1_b5_ton"],
            "C1-C4 Ömür sonu (t CO₂e)": result["gwp_c1_c4_ton"],
            "Toplam 5Y GWP (t CO₂e)": result["total_gwp_ton"],
            "Tahmini toplam maliyet (€)": result["total_cost_eur"],
        })
    return pd.DataFrame(rows)
