import math
import pytest
from coating_physics import compute_hull_areas, area_weighted_underwater_roughness, simulate_twin_state, COATING_SYSTEMS
from coating_inventory import get_layer_inventory, litres_at_transfer_efficiency
from paint_calculator import calculate_detailed_paint_requirement
from lca_engine import maintenance_years, calculate_5yr_coating_lca

UW = next(k for k, v in COATING_SYSTEMS.items() if v["category"] == "Underwater")
TOP = next(k for k, v in COATING_SYSTEMS.items() if v["category"] == "Topside")


def sample_areas():
    return compute_hull_areas(55, 50.5, 9.8, 2.9, 3.4, 0.54)


def test_geometry_includes_boot_top_in_coated_area():
    areas = sample_areas()
    assert areas["underwater_coated_m2"] == round(areas["underwater_m2"] + areas["boottop_m2"], 1)
    assert areas["total_m2"] == round(areas["underwater_m2"] + areas["boottop_m2"] + areas["topside_m2"], 1)


def test_maintenance_schedule_is_discrete():
    assert maintenance_years(5, 5) == [0]
    assert maintenance_years(3, 5) == [0, 3]
    assert maintenance_years(2, 5) == [0, 2, 4]
    assert maintenance_years(6, 5) == [0]


def test_weighted_roughness_excludes_boot_top():
    zones = simulate_twin_state(180, 0.8, 24, 8, UW, TOP)
    expected = zones["Flat Bottom (Düz Karina)"]["ks_um"] * 0.7 + zones["Bilge & Prop Tunnel (Sintine / Pervane)"]["ks_um"] * 0.3
    assert area_weighted_underwater_roughness(zones) == pytest.approx(expected)


def test_paint_and_lca_share_one_application_inventory():
    areas = sample_areas()
    paint_df, summary = calculate_detailed_paint_requirement(areas, UW, TOP)
    lca = calculate_5yr_coating_lca(50.5, areas, 14, 0.8, 24, 8, UW, TOP)
    assert lca["uw_applications"] == 1 and lca["top_applications"] == 1
    assert lca["total_paint_liters"] == pytest.approx(summary["total_practical_liters"], abs=0.2)
    assert "Boottop dahil" in paint_df.iloc[0]["Bölge"]


def test_lca_copper_is_applied_loading_and_voc_is_content():
    areas = sample_areas()
    spc = next(k for k, v in COATING_SYSTEMS.items() if "SPC" in k)
    result = calculate_5yr_coating_lca(50.5, areas, 14, 0.8, 24, 8, spc, TOP)
    assert result["applied_copper_kg"] > 0
    assert result["voc_content_kg"] > 0
    assert "emission" not in result


def test_invalid_geometry_rejected():
    with pytest.raises(ValueError):
        compute_hull_areas(10, 20, 5, 2, 3, 0.5)


def test_transfer_efficiency_validation():
    with pytest.raises(ValueError):
        litres_at_transfer_efficiency({"solids_pct": 70, "dft_um": 100, "area_m2": 100}, 0)
