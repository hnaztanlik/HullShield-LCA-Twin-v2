"""Read-only access to source-backed HullShield data catalogue records."""
from __future__ import annotations
import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "data"


def _load_json(filename: str) -> dict:
    path = DATA_DIR / filename
    with path.open("r", encoding="utf-8") as stream:
        return json.load(stream)


def load_coating_products() -> list[dict]:
    products = _load_json("coating_products.json").get("products", [])
    for product in products:
        if product.get("data_status") != "manufacturer_specific_epd":
            raise ValueError(f"Unexpected data status for {product.get('id')}")
        if product.get("mapping_to_hullshield_archetype") != "not_mapped":
            raise ValueError("Product EPDs require an explicit reviewed archetype mapping.")
        if product.get("declared_unit") != "1 kg product":
            raise ValueError("Unexpected declared unit; review conversion logic.")
    return products


def load_fuel_factors() -> dict:
    return _load_json("fuel_emission_factors.json")


def load_sources() -> list[dict]:
    return _load_json("sources.json").get("sources", [])
