TEXT_BASE = 0x00400000
ALU_FUNCT = {0x20: "add", 0x22: "sub", 0x2A: "slt"}

#### LOADER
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


#### DECODE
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


#### CONTROL UNIT
def control(fields):
    signals = {
        # Register to write to / 0:rt, 1:rd, 2:$ra
        "RegDst": 0,
        # ALU second input / 0:regs[rt], 1:sign_extend(imm)
        "ALUSrc": 0,
        # Value to write to the register / 0:ALU result, 1: value from memory, 2:PC+4
        "MemtoReg": 0,
        # 1:add, sub, slt, addi, lw, jal
        "RegWrite": 0,
        # 1:lw
        "MemRead": 0,
        # 1:sw
        "MemWrite": 0,
        # 1:beq, bne
        "Branch": 0,
        # 1:j, jal
        "Jump": 0,
        # 1:jr
        "JumpReg": 0,
        # "add", "sub", "slt", None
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


#### REGISTER FILE
def make_registers():
    registers = [0] * 32
    registers[28] = 0x10008000  # $gp
    registers[29] = 0x7FFFEFFC  # $sp

    return registers


def write_reg(regs, num, value):
    if num == 0:
        return

    # Since we are representing a 32-bit register in Python, bits from bit 32 will be ignored.
    # Whether reading it signed or unsigned will be decided by the instruction that uses it.
    regs[num] = value & 0xFFFFFFFF


#### MUX (Multiplexer)
def mux(select, inputs):
    # inputs: list of candidates
    # select: index of the candidate to pick (0 = first)

    return inputs[select]


#### EXECUTE
# Extending while keeping the sign.
def sign_extend(imm):
    # Examine if bit 15 is 1 or not.
    # Since 0x8000 == 1000 0000 0000 0000
    if imm & 0x8000:
        return imm - 0x10000
    else:
        return imm


# Changing a 32-bit pattern to the signed value.
def to_signed(x):
    # Examine if bit 31 is 1 or not.
    if x & 0x80000000:
        return x - 0x100000000
    else:
        return x


# Arithmetic Logic Unit
def alu(a, b, alu_op):
    # Masking a, b by 32 bits
    a = a & 0xFFFFFFFF
    b = b & 0xFFFFFFFF

    # Executing the instruction following alu_op
    if alu_op == "add":
        result = a + b
    elif alu_op == "sub":
        result = a - b
    elif alu_op == "slt":
        result = 1 if to_signed(a) < to_signed(b) else 0
    elif alu_op is None:
        result = 0
    else:
        raise ValueError(f"unsupported ALU op: {alu_op}")

    # Masking result by 32 bits
    result = result & 0xFFFFFFFF

    # Checking if result is 0 or not.
    if result == 0:
        zero = True
    else:
        zero = False

    return result, zero


#### MEMORY
def data_memory(dmem, address, write_data, mem_read, mem_write):
    # Check only when mem_read or mem_write is 1.
    if (mem_read == 1 or mem_write == 1) and address % 4 != 0:
        raise ValueError(f"unaligned address: {address:#010x}")
    if mem_write == 1:
        # Masking write_data by 32 bits
        write_data = write_data & 0xFFFFFFFF
        # Storing it in memory
        dmem[address] = write_data
    if mem_read == 1:
        return dmem.get(address, 0)  # If dmem[address] doesn't exist, return 0
    return 0


#### WRITE-BACK
def write_back(regs, fields, signals, alu_result, read_data, pc):
    # 1. Choosing the register number by RegDst MUX
    select = signals["RegDst"]
    inputs = [fields["rt"], fields["rd"], 31]  # 31 == $ra
    dest = mux(select, inputs)  # dest == destination

    # 2. Choosing the value by MemtoReg MUX
    select = signals["MemtoReg"]
    inputs = [alu_result, read_data, pc + 4]
    value = mux(select, inputs)

    # 3. If RegWrite==1, Write.
    if signals["RegWrite"] == 1:
        write_reg(regs, dest, value)


#### NEXT PC
def next_pc(pc, fields, signals, regs, zero):  # Next Program Counter
    # Option 1. PC+4
    pc4 = pc + 4
    # Option 2. (PC+4) + imm*4
    dest_branch = pc4 + (sign_extend(fields["imm"]) << 2)

    # Are we branching?
    take = (
        1
        if signals["Branch"] == 1
        and (((fields["op"]) == 0x04 and zero) or (fields["op"] == 0x05 and not zero))
        else 0
    )
    nextPC = mux(take, [pc4, dest_branch])

    # Option 3. Upper 4 bits of pc4 + address (26 bits) + 00 (2 bits)
    dest_jump = (pc4 & 0xF0000000) | (fields["address"] << 2)

    # Are we jumping to dest_jump?
    take = 1 if signals["Jump"] == 1 else 0
    nextPC = mux(take, [nextPC, dest_jump])

    # Option 4. regs[rs]
    # Are we jumping to the address stored in regs[rs]?
    take = 1 if signals["JumpReg"] == 1 else 0
    nextPC = mux(take, [nextPC, regs[fields["rs"]]])

    return nextPC


#### RUN
def run(imem, regs, dmem, max_cycles=10000):
    # Initialize
    pc = TEXT_BASE
    cycle = 0

    # Loop (run every component in the same order each cycle)
    while pc in imem and cycle < max_cycles:
        # FETCH
        instruction = imem[pc]
        # DECODE
        fields = decode(instruction)
        # CONTROL
        signals = control(fields)
        # REGISTER READ
        alu_a = regs[fields["rs"]]
        # ALUSrc MUX
        alu_b = mux(signals["ALUSrc"], [regs[fields["rt"]], sign_extend(fields["imm"])])
        # EXECUTE
        result, zero = alu(alu_a, alu_b, signals["ALUOp"])
        # MEMORY
        read_data = data_memory(
            dmem, result, regs[fields["rt"]], signals["MemRead"], signals["MemWrite"]
        )
        # NEXT PC
        new_pc = next_pc(pc, fields, signals, regs, zero)
        # WRITE-BACK
        write_back(regs, fields, signals, result, read_data, pc)
        pc = new_pc
        # CYCLE
        cycle += 1

    # Return
    return pc, cycle


#### MAIN
"""
python sim.py -> __name__ == "__main__"
import sim -> __name__ == "sim"
"""
if __name__ == "__main__":
    imem = load_program("programs/sum.hex")
    # for addr, instruction in imem.items():
    #     # print in hexadecimal, 8 digits, with 0s in empty spaces.
    #     print(f"{addr:08x}: {instruction:08x}")
    #     print(decode(instruction))
    #     print(control(decode(instruction)))

    regs = make_registers()
    write_reg(regs, 0, 5)
    write_reg(regs, 8, 55)
    write_reg(regs, 9, -1)

    print(regs[0], regs[8], hex(regs[9]), hex(regs[28]))

    # 4-5 check: sign extension and ALU
    print(sign_extend(0x0005))  # 5
    print(sign_extend(0xFFFF))  # -1
    print(sign_extend(0x8000))  # -32768
    print(alu(55, 1, "add"))  # (56, False)
    print(alu(11, 11, "sub"))  # (0, True)
    r, z = alu(3, 5, "sub")
    print(hex(r), z)  # 0xfffffffe False
    print(alu(0xFFFFFFFF, 5, "slt"))  # (1, False)
    print(alu(5, 0xFFFFFFFF, "slt"))  # (0, True)
    print(alu(10, sign_extend(0xFFFF), "add"))  # (9, False)
    print(alu(0, 0, None))  # (0, True)

    # 4-6 check: data memory
    dmem = {}
    print(data_memory(dmem, 0x10008000, 55, 0, 1))  # 0 (sw: store 55)
    print(data_memory(dmem, 0x10008000, 0, 1, 0))  # 55 (lw: read it back)
    print(data_memory(dmem, 0x10008004, 0, 1, 0))  # 0 (never stored)
    data_memory(dmem, 0x10008008, -1, 0, 1)
    print(hex(data_memory(dmem, 0x10008008, 0, 1, 0)))  # 0xffffffff
    print(data_memory(dmem, 55, 0, 0, 0))  # 0 (like add: no access, no error)
    for addr, value in dmem.items():
        print(f"{addr:08x}: {value:08x}")  # 10008000: 00000037 / 10008008: ffffffff

    # 4-7 check: MUX and write-back
    print(mux(0, [10, 20, 30]))  # 10
    print(mux(2, [10, 20, 30]))  # 30
    regs = make_registers()
    f = decode(0x20080005)  # addi $t0, $zero, 5
    write_back(regs, f, control(f), 5, 0, TEXT_BASE)
    f = decode(0x01084820)  # add $t1, $t0, $t0
    write_back(regs, f, control(f), 10, 0, TEXT_BASE)
    f = decode(0x8F8A0000)  # lw $t2, 0($gp)
    write_back(regs, f, control(f), 0x10008000, 55, TEXT_BASE)
    f = decode(0xAF880000)  # sw $t0, 0($gp) -> RegWrite 0, nothing written
    write_back(regs, f, control(f), 0x10008000, 0, TEXT_BASE)
    f = decode(0x0C100000)  # jal at 0x00400010
    write_back(regs, f, control(f), 0, 0, 0x00400010)
    print(regs[8], regs[9], regs[10], hex(regs[31]))  # 5 10 55 0x400014

    # 4-8 check: next PC
    regs = make_registers()
    regs[31] = 0x00400014  # pretend jal saved this
    f = decode(0x01094020)  # add at 0x00400010
    print(hex(next_pc(0x00400010, f, control(f), regs, False)))  # 0x400014
    f = decode(0x112A0003)  # beq +3 at 0x0040000C, equal
    print(hex(next_pc(0x0040000C, f, control(f), regs, True)))  # 0x40001c
    print(hex(next_pc(0x0040000C, f, control(f), regs, False)))  # 0x400010
    f = decode(0x152AFFFC)  # bne -4 at 0x00400010, not equal
    print(hex(next_pc(0x00400010, f, control(f), regs, False)))  # 0x400004
    f = decode(0x08100003)  # j at 0x00400018
    print(hex(next_pc(0x00400018, f, control(f), regs, False)))  # 0x40000c
    f = decode(0x0C100000)  # jal at 0x00400010
    print(hex(next_pc(0x00400010, f, control(f), regs, True)))  # 0x400000
    f = decode(0x03E00008)  # jr $ra
    print(hex(next_pc(0x00400020, f, control(f), regs, True)))  # 0x400014

    # 4-9 check: run sum.hex
    imem = load_program("programs/sum.hex")
    regs = make_registers()
    dmem = {}
    pc, cycle = run(imem, regs, dmem)
    print(regs[8], regs[9], regs[10])  # 55 11 11 (same as MARS)
    print(hex(pc), cycle)  # 0x40001c 44
