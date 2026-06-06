"""
pricing.py — value calculation for CASCADE.

Computes the dollar value of routing a battery pack to each of four lanes:
- Lane A: automotive resale (highest value, Grade A only)
- Lane B: BESS / stationary storage (Grade A or B)
- Lane C: backup power (Grade A, B, or C)
- Lane D: material recovery (any pack, value computed from materials)

Used by the optimizer to evaluate the trade-offs of each routing decision.
"""

# Material composition per kg of pack mass, by chemistry.
# These are approximate industry-typical values (kg of material per kg of pack).
MATERIAL_COMPOSITION = {
    "NMC": {"li": 0.018, "co": 0.012, "ni": 0.045, "cu": 0.080},
    "LFP": {"li": 0.018, "co": 0.000, "ni": 0.000, "cu": 0.080},
    "NCA": {"li": 0.018, "co": 0.008, "ni": 0.050, "cu": 0.080},
}

# Default commodity prices in USD per kg.
# These can be overridden at call time to test price sensitivity.
DEFAULT_COMMODITY_PRICES = {
    "li": 80.0,
    "co": 35.0,
    "ni": 20.0,
    "cu": 9.0,
}

# Fraction of material actually recovered during processing.
RECOVERY_RATE = 0.75

# Base revenue ($) for routing a pack of a given grade into a given non-D lane.
# None means: this grade is not allowed in this lane (e.g., a Grade C pack
# can't be sold back into automotive resale).
LANE_VALUES = {
    "A": {"A": 8000, "B": 3000, "C": 800},
    "B": {"A": None, "B": 3000, "C": 800},
    "C": {"A": None, "B": None, "C": 800},
    "D": {"A": None, "B": None, "C": None},
}


def material_recovery_value(pack, prices=None):
    """Compute the $ value of recovering materials from this pack (Lane D)."""
    if prices is None:
        prices = DEFAULT_COMMODITY_PRICES

    chemistry = pack["chemistry"]
    mass = pack["mass_kg"]
    composition = MATERIAL_COMPOSITION[chemistry]

    total = 0.0
    for material, kg_per_kg in composition.items():
        material_kg = mass * kg_per_kg
        recovered_kg = material_kg * RECOVERY_RATE
        total += recovered_kg * prices[material]
    return round(total, 2)


def pack_value_in_lane(pack, lane, prices=None):
    """Compute the $ value of routing this pack to a given lane.

    Returns None if the lane isn't allowed for this pack's grade.
    Otherwise returns the dollar value the facility would realize.
    """
    grade = pack["predicted_grade"]

    if lane == "D":
        return material_recovery_value(pack, prices)

    return LANE_VALUES[grade][lane]


# ===== Test =====
# This block only runs when the file is executed directly (not when imported).

if __name__ == "__main__":
    test_packs = [
        {"pack_id": "TEST-A", "chemistry": "NMC", "mass_kg": 400.0, "predicted_grade": "A"},
        {"pack_id": "TEST-B", "chemistry": "LFP", "mass_kg": 350.0, "predicted_grade": "B"},
        {"pack_id": "TEST-C", "chemistry": "NCA", "mass_kg": 280.0, "predicted_grade": "C"},
        {"pack_id": "TEST-D", "chemistry": "NMC", "mass_kg": 500.0, "predicted_grade": "D"},
    ]

    for pack in test_packs:
        print(f"\n{pack['pack_id']} ({pack['chemistry']}, {pack['mass_kg']} kg, Grade {pack['predicted_grade']})")
        for lane in ["A", "B", "C", "D"]:
            value = pack_value_in_lane(pack, lane)
            if value is None:
                print(f"  Lane {lane}: not allowed")
            else:
                print(f"  Lane {lane}: ${value:,.2f}")