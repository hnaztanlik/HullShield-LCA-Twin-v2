"""Paint take-off calculator sharing the same layer inventory as the LCA engine."""
import math
import pandas as pd
from coating_inventory import get_layer_inventory, litres_at_transfer_efficiency

LOSS_MAP = {
    "Airless Spray (Tersane - %28 Kayıp)": 0.28,
    "Electrostatic Spray (Düşük Kayıp - %18)": 0.18,
    "Roller / Brush (Lokal Rötuş - %10)": 0.10,
}


def calculate_detailed_paint_requirement(areas: dict, uw_coating: str, top_coating: str,
                                         application_method: str = "Airless Spray (Tersane - %28 Kayıp)",
                                         surface_roughness_allowance_um: float = 0.0,
                                         transfer_efficiency: float | None = None) -> tuple[pd.DataFrame, dict]:
    """Calculate litres and per-product 20 L drum quantities from common inventory.

    surface_roughness_allowance_um defaults to 0: manufacturer DFT should not be
    increased by an unvalidated generic roughness allowance.
    """
    if surface_roughness_allowance_um < 0:
        raise ValueError("Surface roughness allowance cannot be negative.")
    loss = LOSS_MAP.get(application_method, 0.28)
    eff = transfer_efficiency if transfer_efficiency is not None else 1.0 - loss
    layers = get_layer_inventory(areas, uw_coating, top_coating)
    rows, total_l, total_cost, total_drums = [], 0.0, 0.0, 0
    for layer in layers:
        adjusted = dict(layer)
        adjusted["dft_um"] += surface_roughness_allowance_um
        practical_l = litres_at_transfer_efficiency(adjusted, eff)
        drums = math.ceil(practical_l / 20.0)
        cost = practical_l * layer["price_eur_l"]
        total_l += practical_l
        total_cost += cost
        total_drums += drums
        rows.append({
            "Bölge": "Su Altı (Boottop dahil)" if layer["zone"] == "underwater" else "Su Üstü Borda & Üst Yapı",
            "Boya Katmanı": layer["name"], "Alan (m²)": round(layer["area_m2"], 1),
            "Hedef DFT (µm)": layer["dft_um"], "Katı Madde (%)": layer["solids_pct"],
            "Teorik Sarfiyat (L)": round(layer["area_m2"] * adjusted["dft_um"] / (10 * layer["solids_pct"]), 1),
            "Pratik Sipariş (L)": round(practical_l, 1), "20L Teneke Adedi": drums,
            "Tahmini Maliyet (€)": round(cost, 0), "Veri Durumu": layer["source_status"],
        })
    return pd.DataFrame(rows), {
        "total_practical_liters": round(total_l, 1), "total_20l_drums": total_drums,
        "total_paint_cost_eur": round(total_cost, 0), "loss_factor_pct": round((1-eff)*100),
        "assumption": "20 L ambalaj; her katman ayrı sipariş edilir; fiyatlar varsayımsaldır.",
    }
