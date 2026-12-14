TEXT_BASE = 0x00400000

# LOADER
'''
path == Parameter of the function.
f == file
with ~~ -> the file is closed automatically when the block ends.
'''
def load_program(path):
    imem = {}           #Instruction MEMory
    caddr = TEXT_BASE   #Current AddRess

    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            imem[caddr] = int(line, 16)
            caddr += 4

    return imem


# FETCH

# DECODE
def decode (instruction):
    fields = {}                                 # make dictionary
    fields["op"] = (instruction >> 26) & 0x3F   # masking only the rightmost 6 bits
    fields["rs"] = (instruction >> 21) & 0x1F   # masking only the rightmost 5 bits
    fields["rt"] = (instruction >> 16) & 0x1F   # masking only the rightmost 5 bits
    fields["rd"] = (instruction >> 11) & 0x1F   # masking only the rightmost 5 bits
    fields["shamt"] = (instruction >> 6) & 0x1F # masking only the rightmost 5 bits
    fields["funct"] = instruction & 0x3F        # masking only the rightmost 6 bits
    fields["imm"] = instruction & 0xFFFF        # masking only the rightmost 16 bits
    fields["address"] = instruction & 0x3FFFFFF # masking only the rightmost 26 bits

    return fields

# EXECUTE

# MEMORY

# WRITE-BACK

#MAIN
'''
python sim.py -> __name__ == "__main__"
import sim -> __name__ == "sim"
'''
if __name__ == "__main__":
    imem = load_program("programs/sum.hex")
    for addr, instruction in imem.items():
        #print in hexadecimal, 8 digits, with 0s in empty spaces.
        print(f"{addr:08x}: {instruction:08x}")
        print(decode(instruction))