# A function is a reusable block of code with a name.
# You define it once, then call it as many times as you want.

# Define a function with the "def" keyword.
# The name in parentheses is a "parameter" — a placeholder for input.
def greet(name):
    print(f"Hello, {name}!")

# Call the function with different inputs:
greet("Ranak")
greet("Redwood")
greet("CASCADE")

# Functions can RETURN a value, not just print.
# The "return" keyword sends a value back to whoever called the function.
def grade_pack(soh):
    if soh >= 80:
        return "A"
    elif soh >= 60:
        return "B"
    elif soh >= 40:
        return "C"
    else:
        return "D"

# Call grade_pack and store the returned value in a variable:
grade1 = grade_pack(85.0)
grade2 = grade_pack(55.0)
grade3 = grade_pack(30.0)

print(f"\nPack with SoH 85.0 → grade {grade1}")
print(f"Pack with SoH 55.0 → grade {grade2}")
print(f"Pack with SoH 30.0 → grade {grade3}")

# Functions can take MULTIPLE parameters and can call OTHER functions:
def create_pack(pack_id, soh, chemistry):
    return {
        "pack_id": pack_id,
        "soh": soh,
        "chemistry": chemistry,
        "grade": grade_pack(soh),
    }

# Now create three packs using the function:
pack1 = create_pack("PACK-001", 78.5, "NMC")
pack2 = create_pack("PACK-002", 92.1, "LFP")
pack3 = create_pack("PACK-003", 45.3, "NCA")

print("\nThree packs created via a function:")
for pack in [pack1, pack2, pack3]:
    print(f"  {pack['pack_id']} — SoH {pack['soh']}%, {pack['chemistry']}, Grade {pack['grade']}")