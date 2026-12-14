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