### Build a number-base converter supporting binary, decimal, octal, and hexadecimal.

# Dictionaries
base_options = {1:2, 2:10, 3:8, 4:16}
base_names = {1:"Binary", 2:"Decimal", 3:"Octal", 4:"Hexadecimal"}

# Choose the initial base and input the number
print("1. Binary  2. Decimal  3. Octal  4. Hexadecimal")
fromBase = int(input("Select the base of input number: "))
initialNum = input("Enter the number: ")

# Choose the target base
print("1. Binary  2. Decimal  3. Octal  4. Hexadecimal")
toBase = int(input("Select the base of output number: "))

# Save the preference
fromBase = base_options[fromBase]
toBase = base_options[toBase]

# Convert
value = int(initialNum, fromBase)
is_valid = True
if toBase != 10:
    if value < 0:
        if value < -128:
            print("Out of 8-bit range.")
            is_valid = False 
        else:
            value = value % 256
    else: 
        if value > 255:
            print("Out of 8-bit range.")
            is_valid = False 


# Print
if is_valid == True:
    if toBase == 2:
        print(bin(value))
    elif toBase == 8:
        print(oct(value))
    elif toBase == 16:
        print(hex(value))
    else:
        print(value)