#### TEST FOR sim.py
# Run from the Final-project folder:  python -m tests.test_sim

import sim

results = []  # rows of the markdown table


#### HELPERS
def check(name, actual, expected):
    status = "PASS" if actual == expected else "FAIL"
    row = f"| {name} | {expected} | {actual} | {status} |"
    results.append(row)
    print(row)


def run_program(path, fault=False):
    imem = sim.load_program(path)
    regs = sim.make_registers()
    dmem = {}
    pc, cycle = sim.run(imem, regs, dmem, regwrite_fault=fault)
    return regs, dmem, pc, cycle


#### COMPONENT TESTS
# --- Decoder (sw $t0, 4($gp) = 0xAF880004) ---
fields = sim.decode(0xAF880004)
check("decode op", fields["op"], 43)
check("decode rs", fields["rs"], 28)
check("decode rt", fields["rt"], 8)
check("decode imm", fields["imm"], 4)

# --- Sign extender ---
check("sign extend negative", sim.sign_extend(0xFFFA), -6)

# --- ALU ---
check("compare a negative", sim.alu(0xFFFFFFFA, 14, "slt"), (1, False))
check("zero flag on sub", sim.alu(5, 5, "sub"), (0, True))

# --- Register file ---
regs = sim.make_registers()
sim.write_reg(regs, 0, 99)
check("$zero stays 0", regs[0], 0)

# --- Control unit (lw $s0, 0($gp) = 0x8F900000) ---
signals = sim.control(sim.decode(0x8F900000))
check("MemtoReg on lw", signals["MemtoReg"], 1)

# --- Data memory ---
try:
    sim.data_memory({}, 0x10008002, 0, 1, 0)
    raised = False
except ValueError:
    raised = True
check("unaligned address raises error", raised, True)


#### PROGRAM TESTS
# --- sum.hex ---
regs, dmem, pc, cycle = run_program("programs/sum.hex")
check("$t0 in sum.hex", sim.to_signed(regs[8]), 55)
check("cycles in sum.hex", cycle, 44)


# --- memfunc.hex ---
regs, dmem, pc, cycle = run_program("programs/memfunc.hex")
check("$s1 in memfunc.hex", sim.to_signed(regs[17]), -6)
check("$t2 in memfunc.hex", sim.to_signed(regs[10]), 1)
check("$t3 in memfunc.hex", sim.to_signed(regs[11]), 20)
check("$t4 in memfunc.hex", sim.to_signed(regs[12]), 0)
check("$v0 in memfunc.hex", sim.to_signed(regs[2]), 14)
check("$ra in memfunc.hex", sim.to_signed(regs[31]), 0x00400030)
check("dmem[0x10008004] in memfunc.hex", dmem[0x10008004], 0xFFFFFFFA)

# --- memfunc.hex with RegWrite stuck at 0 ---
regs, dmem, pc, cycle = run_program("programs/memfunc.hex", fault=True)
check("dmem[0x10008000] in memfunc.hex (fault)", dmem[0x10008000], 0)
check("pc in memfunc.hex (fault)", pc, 0)


#### SAVE RESULTS
with open("tests/results.md", "w") as f:
    f.write("# Test Results\n\n")
    f.write("| Test | Expected | Actual | Result |\n|---|---|---|---|\n")
    f.write("\n".join(results))
