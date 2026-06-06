"""
generate_data.py — synthetic battery pack data generator for CASCADE.

Generates batches of fake battery pack records, each with realistic features
(SoH, cycle count, chemistry, age, etc.) for stress-testing the classifier
and optimizer.

Produces three CSV files representing different facility intake scenarios:
- batch_1.csv: balanced mix across full health spectrum
- batch_2.csv: heavy-use fleet, mostly degraded packs
- batch_3.csv: newer fleet, mostly healthy packs

Plus four edge-case test files designed to stress specific scenarios:
- test_all_grade_a.csv: all packs perfect (reuse-lane capacity stress)
- test_all_grade_d.csv: all packs junk (recovery-lane stress)
- test_boundary.csv: packs at exact grade-threshold boundaries
- test_small_batch.csv: only 5 packs (small-batch behavior)
"""

import pandas as pd
import random


def assign_grade(soh, cosmetic_score):
    """Assign a ground-truth grade (A/B/C/D) based on pack health."""
    if soh >= 80 and cosmetic_score >= 4:
        return "A"
    elif soh >= 60 and cosmetic_score >= 3:
        return "B"
    elif soh >= 40:
        return "C"
    else:
        return "D"


def generate_pack(pack_id, soh_min=20, soh_max=100):
    """Generate one random battery pack as a dictionary."""
    chemistry = random.choice(["NMC", "LFP", "NCA"])
    soh = round(random.uniform(soh_min, soh_max), 1)
    cycle_count = random.randint(200, 4000)
    age_years = round(random.uniform(1, 10), 1)
    cosmetic_score = random.randint(1, 5)
    mass_kg = round(random.uniform(80, 600), 1)

    return {
        "pack_id": pack_id,
        "chemistry": chemistry,
        "soh": soh,
        "cycle_count": cycle_count,
        "age_years": age_years,
        "cosmetic_score": cosmetic_score,
        "mass_kg": mass_kg,
        "realized_grade": assign_grade(soh, cosmetic_score),
    }


def generate_batch(n, soh_min=20, soh_max=100):
    """Generate a list of n random packs."""
    batch = []
    for i in range(n):
        pack_id = f"PACK-{i+1:04d}"
        pack = generate_pack(pack_id, soh_min, soh_max)
        batch.append(pack)
    return batch


def generate_specific_pack(pack_id, soh, cosmetic_score, chemistry="NMC"):
    """Generate a pack with specific (non-random) values for edge-case tests."""
    return {
        "pack_id": pack_id,
        "chemistry": chemistry,
        "soh": soh,
        "cycle_count": 1500,
        "age_years": 5.0,
        "cosmetic_score": cosmetic_score,
        "mass_kg": 400.0,
        "realized_grade": assign_grade(soh, cosmetic_score),
    }


# ===== Main batches =====

batch_1 = generate_batch(200)
pd.DataFrame(batch_1).to_csv("batch_1.csv", index=False)

batch_2 = generate_batch(200, soh_min=20, soh_max=70)
pd.DataFrame(batch_2).to_csv("batch_2.csv", index=False)

batch_3 = generate_batch(200, soh_min=60, soh_max=100)
pd.DataFrame(batch_3).to_csv("batch_3.csv", index=False)


# ===== Edge case test files =====

# Test 1: all Grade A (perfect packs — stresses reuse-lane capacity)
test_all_a = []
for i in range(20):
    pack = generate_specific_pack(f"TEST-A-{i+1:03d}", soh=95.0, cosmetic_score=5)
    test_all_a.append(pack)
pd.DataFrame(test_all_a).to_csv("test_all_grade_a.csv", index=False)

# Test 2: all Grade D (junk packs — stresses recovery-lane behavior)
test_all_d = []
for i in range(20):
    pack = generate_specific_pack(f"TEST-D-{i+1:03d}", soh=25.0, cosmetic_score=2)
    test_all_d.append(pack)
pd.DataFrame(test_all_d).to_csv("test_all_grade_d.csv", index=False)

# Test 3: boundary packs (right at and just below each grade threshold)
test_boundary = [
    generate_specific_pack("TEST-BOUND-001", soh=80.0, cosmetic_score=4),  # exactly A
    generate_specific_pack("TEST-BOUND-002", soh=79.9, cosmetic_score=4),  # just below A
    generate_specific_pack("TEST-BOUND-003", soh=60.0, cosmetic_score=3),  # exactly B
    generate_specific_pack("TEST-BOUND-004", soh=59.9, cosmetic_score=3),  # just below B
    generate_specific_pack("TEST-BOUND-005", soh=40.0, cosmetic_score=2),  # exactly C
    generate_specific_pack("TEST-BOUND-006", soh=39.9, cosmetic_score=2),  # just below C
]
pd.DataFrame(test_boundary).to_csv("test_boundary.csv", index=False)

# Test 4: tiny batch — 5 random packs (small-batch behavior)
test_small = generate_batch(5)
pd.DataFrame(test_small).to_csv("test_small_batch.csv", index=False)


# ===== Summary =====

print("=== Main batches (200 packs each) ===\n")

for name, df in [("Batch 1 — balanced fleet", pd.DataFrame(batch_1)),
                 ("Batch 2 — heavy-use fleet", pd.DataFrame(batch_2)),
                 ("Batch 3 — newer fleet", pd.DataFrame(batch_3))]:
    print(f"{name}: {df.shape[0]} packs")
    print(df["realized_grade"].value_counts().sort_index())
    print()

print("=== Edge case test files ===\n")
print("test_all_grade_a.csv — 20 packs, all should be Grade A")
print("test_all_grade_d.csv — 20 packs, all should be Grade D")
print("test_boundary.csv — 6 packs at exact grade thresholds")
print("test_small_batch.csv — 5 random packs")
print("\nAll files saved to the cascade folder.")"""
generate_data.py — synthetic battery pack data generator for CASCADE.

Generates batches of fake battery pack records, each with realistic features
(SoH, cycle count, chemistry, age, etc.) for stress-testing the classifier
and optimizer.

Produces three CSV files representing different facility intake scenarios:
- batch_1.csv: balanced mix across full health spectrum
- batch_2.csv: heavy-use fleet, mostly degraded packs
- batch_3.csv: newer fleet, mostly healthy packs

Plus four edge-case test files designed to stress specific scenarios:
- test_all_grade_a.csv: all packs perfect (reuse-lane capacity stress)
- test_all_grade_d.csv: all packs junk (recovery-lane stress)
- test_boundary.csv: packs at exact grade-threshold boundaries
- test_small_batch.csv: only 5 packs (small-batch behavior)
"""

import pandas as pd
import random


def assign_grade(soh, cosmetic_score):
    """Assign a ground-truth grade (A/B/C/D) based on pack health."""
    if soh >= 80 and cosmetic_score >= 4:
        return "A"
    elif soh >= 60 and cosmetic_score >= 3:
        return "B"
    elif soh >= 40:
        return "C"
    else:
        return "D"


def generate_pack(pack_id, soh_min=20, soh_max=100):
    """Generate one random battery pack as a dictionary."""
    chemistry = random.choice(["NMC", "LFP", "NCA"])
    soh = round(random.uniform(soh_min, soh_max), 1)
    cycle_count = random.randint(200, 4000)
    age_years = round(random.uniform(1, 10), 1)
    cosmetic_score = random.randint(1, 5)
    mass_kg = round(random.uniform(80, 600), 1)

    return {
        "pack_id": pack_id,
        "chemistry": chemistry,
        "soh": soh,
        "cycle_count": cycle_count,
        "age_years": age_years,
        "cosmetic_score": cosmetic_score,
        "mass_kg": mass_kg,
        "realized_grade": assign_grade(soh, cosmetic_score),
    }


def generate_batch(n, soh_min=20, soh_max=100):
    """Generate a list of n random packs."""
    batch = []
    for i in range(n):
        pack_id = f"PACK-{i+1:04d}"
        pack = generate_pack(pack_id, soh_min, soh_max)
        batch.append(pack)
    return batch


def generate_specific_pack(pack_id, soh, cosmetic_score, chemistry="NMC"):
    """Generate a pack with specific (non-random) values for edge-case tests."""
    return {
        "pack_id": pack_id,
        "chemistry": chemistry,
        "soh": soh,
        "cycle_count": 1500,
        "age_years": 5.0,
        "cosmetic_score": cosmetic_score,
        "mass_kg": 400.0,
        "realized_grade": assign_grade(soh, cosmetic_score),
    }


# ===== Main batches =====

batch_1 = generate_batch(200)
pd.DataFrame(batch_1).to_csv("batch_1.csv", index=False)

batch_2 = generate_batch(200, soh_min=20, soh_max=70)
pd.DataFrame(batch_2).to_csv("batch_2.csv", index=False)

batch_3 = generate_batch(200, soh_min=60, soh_max=100)
pd.DataFrame(batch_3).to_csv("batch_3.csv", index=False)


# ===== Edge case test files =====

# Test 1: all Grade A (perfect packs — stresses reuse-lane capacity)
test_all_a = []
for i in range(20):
    pack = generate_specific_pack(f"TEST-A-{i+1:03d}", soh=95.0, cosmetic_score=5)
    test_all_a.append(pack)
pd.DataFrame(test_all_a).to_csv("test_all_grade_a.csv", index=False)

# Test 2: all Grade D (junk packs — stresses recovery-lane behavior)
test_all_d = []
for i in range(20):
    pack = generate_specific_pack(f"TEST-D-{i+1:03d}", soh=25.0, cosmetic_score=2)
    test_all_d.append(pack)
pd.DataFrame(test_all_d).to_csv("test_all_grade_d.csv", index=False)

# Test 3: boundary packs (right at and just below each grade threshold)
test_boundary = [
    generate_specific_pack("TEST-BOUND-001", soh=80.0, cosmetic_score=4),  # exactly A
    generate_specific_pack("TEST-BOUND-002", soh=79.9, cosmetic_score=4),  # just below A
    generate_specific_pack("TEST-BOUND-003", soh=60.0, cosmetic_score=3),  # exactly B
    generate_specific_pack("TEST-BOUND-004", soh=59.9, cosmetic_score=3),  # just below B
    generate_specific_pack("TEST-BOUND-005", soh=40.0, cosmetic_score=2),  # exactly C
    generate_specific_pack("TEST-BOUND-006", soh=39.9, cosmetic_score=2),  # just below C
]
pd.DataFrame(test_boundary).to_csv("test_boundary.csv", index=False)

# Test 4: tiny batch — 5 random packs (small-batch behavior)
test_small = generate_batch(5)
pd.DataFrame(test_small).to_csv("test_small_batch.csv", index=False)


# ===== Summary =====

print("=== Main batches (200 packs each) ===\n")

for name, df in [("Batch 1 — balanced fleet", pd.DataFrame(batch_1)),
                 ("Batch 2 — heavy-use fleet", pd.DataFrame(batch_2)),
                 ("Batch 3 — newer fleet", pd.DataFrame(batch_3))]:
    print(f"{name}: {df.shape[0]} packs")
    print(df["realized_grade"].value_counts().sort_index())
    print()

print("=== Edge case test files ===\n")
print("test_all_grade_a.csv — 20 packs, all should be Grade A")
print("test_all_grade_d.csv — 20 packs, all should be Grade D")
print("test_boundary.csv — 6 packs at exact grade thresholds")
print("test_small_batch.csv — 5 random packs")
print("\nAll files saved to the cascade folder.")