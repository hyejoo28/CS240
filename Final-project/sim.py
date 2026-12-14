TEXT_BASE = 0x00400000
ALU_FUNCT = {0x20: "add", 0x22: "sub", 0x2A: "slt"}

# LOADER
"""
path == Parameter of the function.
f == file
with ~~ -> the file is closed automatically when the block ends.
"""


def load_program(path):
    imem = {}  # Instruction MEMory
    caddr = TEXT_BASE  # Current AddRess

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
def decode(instruction):
    fields = {}  # make dictionary
    fields["op"] = (instruction >> 26) & 0x3F  # masking only the rightmost 6 bits
    fields["rs"] = (instruction >> 21) & 0x1F  # masking only the rightmost 5 bits
    fields["rt"] = (instruction >> 16) & 0x1F  # masking only the rightmost 5 bits
    fields["rd"] = (instruction >> 11) & 0x1F  # masking only the rightmost 5 bits
    fields["shamt"] = (instruction >> 6) & 0x1F  # masking only the rightmost 5 bits
    fields["funct"] = instruction & 0x3F  # masking only the rightmost 6 bits
    fields["imm"] = instruction & 0xFFFF  # masking only the rightmost 16 bits
    fields["address"] = instruction & 0x3FFFFFF  # masking only the rightmost 26 bits

    return fields


# CONTROL UNIT
def control(fields):
    signals = {
        "RegDst": 0,
        "ALUSrc": 0,
        "MemtoReg": 0,
        "RegWrite": 0,
        "MemRead": 0,
        "MemWrite": 0,
        "Branch": 0,
        "Jump": 0,
        "JumpReg": 0,
        "ALUOp": None,
    }
    op = fields["op"]

    # add, sub, slt, jr
    if op == 0x00:
        funct = fields["funct"]
        if funct == 0x08:  # jr
            signals["JumpReg"] = 1
        elif funct in ALU_FUNCT:  # add, sub, slt
            signals["RegWrite"] = 1
            signals["RegDst"] = 1
            signals["ALUOp"] = ALU_FUNCT[funct]
        else:
            raise ValueError(f"unsupported funct: {funct:#04x}")
    # addi(0x08)
    elif op == 0x08:
        signals["ALUSrc"] = 1
        signals["ALUOp"] = "add"
        signals["RegWrite"] = 1
    # lw (0x23)
    elif op == 0x23:
        signals["ALUSrc"] = 1
        signals["ALUOp"] = "add"
        signals["RegWrite"] = 1
        signals["MemRead"] = 1
        signals["MemtoReg"] = 1
    # sw (0x2B)
    elif op == 0x2B:
        signals["ALUSrc"] = 1
        signals["ALUOp"] = "add"
        signals["MemWrite"] = 1
    # beq(0x04), bne(0x05)
    elif op == 0x04 or op == 0x05:
        signals["ALUOp"] = "sub"
        signals["Branch"] = 1
    # j(0x02)
    elif op == 0x02:
        signals["Jump"] = 1
    # jal(0x03)
    elif op == 0x03:
        signals["Jump"] = 1
        signals["RegWrite"] = 1
        signals["RegDst"] = 2  # write on $ra
        signals["MemtoReg"] = 2  # write 'PC+4'
    else:
        raise ValueError(f"unsupported opcode: {op:#04x}")
    return signals


# REGISTER FILE
def make_registers():
    registers = [0] * 32
    registers[28] = 0x10008000
    registers[29] = 0x7FFFEFFC

    return registers


def write_reg(regs, num, value):
    if num == 0:
        return
    regs[num] = (
        value & 0xFFFFFFFF
    )  # since we are representing a 32-bit register in Python


# EXECUTE

# MEMORY

# WRITE-BACK

# MAIN
"""
python sim.py -> __name__ == "__main__"
import sim -> __name__ == "sim"
"""
if __name__ == "__main__":
    imem = load_program("programs/sum.hex")
    for addr, instruction in imem.items():
        # print in hexadecimal, 8 digits, with 0s in empty spaces.
        print(f"{addr:08x}: {instruction:08x}")
        print(decode(instruction))
        print(control(decode(instruction)))

    regs = make_registers()
    write_reg(regs, 0, 5)
    write_reg(regs, 8, 55)
    write_reg(regs, 9, -1)

    print(regs[0], regs[8], hex(regs[9]), hex(regs[28]))
    print(control(decode(0x03E00008)))  # jr $ra
    print(control(decode(0x0C10000C)))  # jal
