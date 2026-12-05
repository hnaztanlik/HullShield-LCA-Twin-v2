"""HullShield v2 coating and first-order hydrodynamic models.

IMPORTANT: coating properties and the roughness correction coefficients inherited
from v1 are provisional inputs. They are not manufacturer-verified or class-approved.
"""
from __future__ import annotations

import numpy as np

COATING_SYSTEMS = {
    "Silicone Foul-Release (Biyositsiz / Düşük VOC)": {
        "category": "Underwater", "initial_ks_um": 35.0, "fouling_rate": 0.42,
        "dft_um": 300.0, "dft_erosion_um_yr": 4.0, "solid_volume_pct": 82.0,
        "voc_g_per_l": 165.0, "biocide_copper_g_m2": 0.0,
        "gwp_a1_a3_kg_co2_per_l": 3.1, "cost_per_m2_eur": 88.0, "service_life_yr": 5.0,
    },
    "Self-Polishing Copolymer (SPC - Bakır Bazlı)": {
        "category": "Underwater", "initial_ks_um": 75.0, "fouling_rate": 0.68,
        "dft_um": 350.0, "dft_erosion_um_yr": 48.0, "solid_volume_pct": 60.0,
        "voc_g_per_l": 345.0, "biocide_copper_g_m2": 145.0,
        "gwp_a1_a3_kg_co2_per_l": 4.4, "cost_per_m2_eur": 64.0, "service_life_yr": 3.0,
    },
    "Hard Epoxy Antifouling (Geleneksel Solventli)": {
        "category": "Underwater", "initial_ks_um": 92.0, "fouling_rate": 1.15,
        "dft_um": 280.0, "dft_erosion_um_yr": 12.0, "solid_volume_pct": 55.0,
        "voc_g_per_l": 410.0, "biocide_copper_g_m2": 190.0,
        "gwp_a1_a3_kg_co2_per_l": 4.9, "cost_per_m2_eur": 52.0, "service_life_yr": 2.0,
    },
    "High-Solid Polyurethane Topcoat (Üstyapı)": {
        "category": "Topside", "initial_ks_um": 12.0, "fouling_rate": 0.08,
        "dft_um": 140.0, "dft_erosion_um_yr": 3.5, "solid_volume_pct": 72.0,
        "voc_g_per_l": 250.0, "biocide_copper_g_m2": 0.0,
        "gwp_a1_a3_kg_co2_per_l": 3.8, "cost_per_m2_eur": 115.0, "service_life_yr": 6.0,
    },
    "Conventional Solventborne Topcoat (Üstyapı)": {
        "category": "Topside", "initial_ks_um": 15.0, "fouling_rate": 0.12,
        "dft_um": 120.0, "dft_erosion_um_yr": 6.0, "solid_volume_pct": 52.0,
        "voc_g_per_l": 430.0, "biocide_copper_g_m2": 0.0,
        "gwp_a1_a3_kg_co2_per_l": 4.7, "cost_per_m2_eur": 85.0, "service_life_yr": 4.0,
    },
}

# Explicit geometry split used only to calculate an area-weighted roughness proxy.
# These are model assumptions pending zone areas from CAD/scan data.
UNDERWATER_ZONE_AREA_FRACTIONS = {"flat": 0.70, "bilge_prop": 0.30}


def compute_hull_areas(loa_m: float, lwl_m: float, beam_m: float, draft_m: float,
                       freeboard_m: float, cb_coeff: float = 0.54) -> dict:
    """Estimate areas with v1 empirical formulae; not a CAD-derived surface area."""
    vals = (loa_m, lwl_m, beam_m, draft_m, freeboard_m, cb_coeff)
    if not all(np.isfinite(v) and v > 0 for v in vals):
        raise ValueError("All geometry inputs must be finite and greater than zero.")
    if lwl_m > loa_m or not 0.0 < cb_coeff <= 1.0:
        raise ValueError("Require LWL <= LOA and 0 < Cb <= 1.")
    wsa = lwl_m * (2.0 * draft_m + beam_m) * np.sqrt(cb_coeff) * 0.92
    boottop = 2.0 * lwl_m * 0.65
    hull_topside = 2.0 * loa_m * freeboard_m * 0.94
    superstructure = (loa_m * 0.52) * (beam_m * 0.72) * 1.45
    return {
        "underwater_m2": round(wsa, 1),
        "boottop_m2": round(boottop, 1),
        "underwater_coated_m2": round(round(wsa, 1) + round(boottop, 1), 1),
        "hull_topside_m2": round(hull_topside, 1),
        "superstructure_m2": round(superstructure, 1),
        "topside_m2": round(hull_topside + superstructure, 1),
        "total_m2": round(round(wsa, 1) + round(boottop, 1) + round(hull_topside, 1) + round(superstructure, 1), 1),
        "displacement_ton": round(lwl_m * beam_m * draft_m * cb_coeff * 1.025, 1),
    }


def area_weighted_underwater_roughness(zones: dict, area_fractions: dict | None = None) -> float:
    """Area-weight flat-bottom and bilge/propeller roughness; excludes boot-top."""
    fractions = area_fractions or UNDERWATER_ZONE_AREA_FRACTIONS
    if set(fractions) != {"flat", "bilge_prop"}:
        raise ValueError("area_fractions must contain 'flat' and 'bilge_prop'.")
    if any(v < 0 for v in fractions.values()) or not np.isclose(sum(fractions.values()), 1.0):
        raise ValueError("Zone area fractions must be non-negative and sum to 1.")
    ks_flat = zones["Flat Bottom (Düz Karina)"]["ks_um"]
    ks_bilge = zones["Bilge & Prop Tunnel (Sintine / Pervane)"]["ks_um"]
    return float(ks_flat * fractions["flat"] + ks_bilge * fractions["bilge_prop"])


def simulate_twin_state(days_elapsed: int, idle_ratio: float, sea_temp_c: float,
                        uv_index: float, uw_coating: str, top_coating: str) -> dict:
    """Heuristic condition model inherited from v1; requires calibration data."""
    if days_elapsed < 0 or not 0 <= idle_ratio <= 1 or sea_temp_c < -2 or uv_index < 0:
        raise ValueError("Invalid operating/environmental inputs.")
    uw, top = COATING_SYSTEMS[uw_coating], COATING_SYSTEMS[top_coating]
    years = days_elapsed / 365.0
    temp_factor = np.clip((sea_temp_c - 10.0) / 15.0, 0.5, 2.2)
    idle_mult = 0.6 + idle_ratio * 1.8
    growth = (days_elapsed / 30.0) * temp_factor * idle_mult
    uw_dft = max(20.0, uw["dft_um"] - uw["dft_erosion_um_yr"] * years)
    top_dft = max(20.0, top["dft_um"] - top["dft_erosion_um_yr"] * years)
    return {
        "Flat Bottom (Düz Karina)": {"ks_um": uw["initial_ks_um"] + 18.0 * growth * uw["fouling_rate"], "gloss_gu": 100.0, "dft_um": round(uw_dft, 1)},
        "Bilge & Prop Tunnel (Sintine / Pervane)": {"ks_um": uw["initial_ks_um"] + 25.0 * growth * uw["fouling_rate"], "gloss_gu": 100.0, "dft_um": round(uw_dft * 0.95, 1)},
        "Boottop (Su Hattı Kuşağı)": {"ks_um": uw["initial_ks_um"] + 33.0 * growth * uw["fouling_rate"] * (uv_index / 7.0), "gloss_gu": max(40.0, 95.0 - days_elapsed * 0.04 * (uv_index / 6.0)), "dft_um": round(uw_dft * 0.92, 1)},
        "Hull Topsides (Borda Üst Yapı)": {"ks_um": top["initial_ks_um"] + days_elapsed * 0.015, "gloss_gu": max(52.0, 98.0 - days_elapsed * 0.025 * (uv_index / 6.0) * (top["voc_g_per_l"] / 300.0)), "dft_um": round(top_dft, 1)},
        "Superstructure & Mast (Üst Güverte / Direk)": {"ks_um": top["initial_ks_um"] + days_elapsed * 0.022, "gloss_gu": max(48.0, 98.0 - days_elapsed * 0.035 * (uv_index / 6.0) * (top["voc_g_per_l"] / 300.0)), "dft_um": round(top_dft * 0.96, 1)},
    }


def compute_hydro_penalty(lwl_m: float, wsa_m2: float, speed_knots: float,
                          ks_current_um: float, ks_clean_um: float,
                          annual_cruising_hours: int = 850,
                          fuel_price_eur: float = 840.0) -> dict:
    """First-order frictional roughness delta; not a complete ship resistance model."""
    if min(lwl_m, wsa_m2, speed_knots) <= 0 or min(ks_current_um, ks_clean_um) < 0:
        raise ValueError("Hydrodynamic inputs must be positive (roughness may be zero).")
    if annual_cruising_hours < 0 or fuel_price_eur < 0:
        raise ValueError("Annual hours and fuel price cannot be negative.")
    rho, nu = 1025.0, 1.188e-6
    v_ms = speed_knots * 0.514444
    re = (v_ms * lwl_m) / nu
    cf_smooth = 0.075 / ((np.log10(re) - 2.0) ** 2)
    def dcf(ks_um: float) -> float:
        term = 105.0 * (((ks_um * 1e-6) / lwl_m) ** (1.0 / 3.0)) - 0.64
        return max(0.0, 44.0 * term * (re ** (-1.0 / 3.0)) * 1e-3)
    # Retained v1 correlation and 0.65 divisor pending reference validation.
    cf_clean = (cf_smooth + dcf(ks_clean_um)) / 0.65
    cf_dirty = (cf_smooth + dcf(ks_current_um)) / 0.65
    rt_clean = 0.5 * rho * v_ms**2 * wsa_m2 * cf_clean / 1000.0
    rt_dirty = 0.5 * rho * v_ms**2 * wsa_m2 * cf_dirty / 1000.0
    eta_d = 0.62  # provisional overall propulsive efficiency
    extra_kw = max(0.0, ((rt_dirty - rt_clean) * v_ms) / eta_d)
    extra_fuel_ton = extra_kw * annual_cruising_hours * 195e-6  # provisional SFOC
    return {
        "drag_increase_pct": round(((rt_dirty - rt_clean) / rt_clean) * 100.0, 2) if rt_clean else 0.0,
        "extra_power_kw": round(extra_kw, 1),
        "extra_fuel_ton_yr": round(extra_fuel_ton, 3),
        "extra_cost_eur_yr": round(extra_fuel_ton * fuel_price_eur, 2),
        "extra_co2_ton_yr": round(extra_fuel_ton * 3.206, 3),
    }
