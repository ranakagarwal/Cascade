# A list holds many values in one variable.
# Brackets [] define a list. Items inside are separated by commas.

# Three battery packs' SoH values, all in one list:
soh_values = [78.5, 92.1, 45.3]

# Access individual elements by their POSITION (called an "index").
# Important: Python starts counting at 0, not 1.
print(f"First pack SoH:  {soh_values[0]}")
print(f"Second pack SoH: {soh_values[1]}")
print(f"Third pack SoH:  {soh_values[2]}")

# How many items are in the list?
print(f"Number of packs: {len(soh_values)}")

# Add a fourth pack:
soh_values.append(67.4)
print(f"After adding one: {soh_values}")

# Loop through every value in the list:
print("\nLooping through all SoH values:")
for soh in soh_values:
    print(f"  - {soh}%")

# Compute the average:
average_soh = sum(soh_values) / len(soh_values)
print(f"\nAverage SoH across all packs: {average_soh:.2f}%")