# This is a comment. Python ignores anything after a # on this line.
# Comments are notes for yourself or for whoever reads the code later.

# Below: variables representing a single battery pack's attributes.

pack_id = "PACK-001"          # a string (text in quotes)
soh = 78.5                     # a float (number with a decimal)
cycle_count = 1450             # an integer (whole number)
chemistry = "NMC"              # another string
is_swollen = False             # a boolean (True or False)

# Print each value to the terminal:
print("Battery pack inventory record")
print("-" * 30)                # prints 30 dashes in a row
print(f"Pack ID:       {pack_id}")
print(f"SoH:           {soh}%")
print(f"Cycle count:   {cycle_count}")
print(f"Chemistry:     {chemistry}")
print(f"Swollen:       {is_swollen}")