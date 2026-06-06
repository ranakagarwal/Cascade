# A dictionary holds many values, each labeled with a "key".
# Curly braces {} define a dict. Each item is written as "key": value.

# One battery pack as a dictionary:
pack = {
    "pack_id": "PACK-001",
    "soh": 78.5,
    "cycle_count": 1450,
    "chemistry": "NMC",
    "is_swollen": False,
}

# Access values BY KEY (not by position like lists):
print(f"Pack ID:   {pack['pack_id']}")
print(f"SoH:       {pack['soh']}%")
print(f"Chemistry: {pack['chemistry']}")

# Add a new key-value pair:
pack["age_years"] = 4.2
print(f"Age:       {pack['age_years']} years")

# Loop through all keys and values:
print("\nAll attributes of this pack:")
for key, value in pack.items():
    print(f"  {key}: {value}")

# Now the powerful pattern: multiple packs, each as its own dict,
# all stored together in one list.
all_packs = [
    {"pack_id": "PACK-001", "soh": 78.5, "chemistry": "NMC"},
    {"pack_id": "PACK-002", "soh": 92.1, "chemistry": "LFP"},
    {"pack_id": "PACK-003", "soh": 45.3, "chemistry": "NCA"},
]

print("\nLooping through every pack:")
for pack in all_packs:
    print(f"  {pack['pack_id']} — SoH: {pack['soh']}%, Chemistry: {pack['chemistry']}")