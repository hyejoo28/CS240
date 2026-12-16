# MIPSzy Single-Cycle Processor Simulator

## 1. Concept
This is 'MIPSzy Single-Cycle Processor Simulator' made with Python.
MIPS machine code which was dumped by MARS is input of this simulator.
The simulator will execute one instruction per one cycle. Every cycle, it will print the PC, control signal, changed register and memory value.

The list of possible instructions is below:
lw, sw, add, addi, sub, slt, j, jal, beq, bne, jr

`jr` is not in the zyBooks Chapter 7 list, but it was added to test returning from a function called by `jal`.

Also, broken processor can be observed by making 'RegWrite' to 0.

The order of running a program is Assembly, machine code, executing. The simulator will show the last process, how hardware executes instruction.


## 2. Components
| Component | Input | Expected behavior |
|---|---|---|
| Loader | File dumped by MARS | Load in instructions in order in instruction memory. First instruction is on 0x00400000, and the next will be on the address added 4. |
| Decoder | a 32-bit instruction  | Split the instruction by op, rs, rt, rd, shamt, funct, imm, address field. |
| Control Unit | opcode (If it is type R, funct too.) | Set 10 control signals. Most signals are 0 or 1, but RegDst and MemtoReg can be 2 for jal, and ALUOp is add, sub, or slt. An unsupported instruction raises an error. |
| Register File | two numbers of register which are read, the number of register which is written, writing value, RegWrite  | Read two values. If RegWrite is 1, write the value. $zero is always 0. |
| Sign Extender | 16-bit imm | extend the imm to 32-bit. copy the leftmost sign bit to keep the negative number same value.|
| ALU | two values, type of operation | According to the type of operation, add, or subtract, or compare. Output the result and Signal of zero. |
| Data Memory | the address, writing value, MemRead, MemWrite | If MemRead is 1, read the address. If MemWrite is 1, write the writing value to the address. The address must be a multiple of 4. |
| MUX | select signal, list of inputs | Output the input chosen by the select signal. Used for ALUSrc, RegDst, MemtoReg, and the next PC. |
| Next-PC Logic | PC, imm, address, value of rs, Branch, Zero, Jump, JumpReg | Usually next PC is PC + 4. If Branch is 1 and the condition is true (beq: Zero is 1, bne: Zero is 0), next PC is PC + 4 + 4 x imm. If Jump is 1, next PC is the upper 4 bits of PC + 4 joined with address x 4. If JumpReg is 1, next PC is the value of rs. For jal, PC + 4 is also saved in $ra. |
| Tracer | Every status per cycle | print PC, instruction, control signals, changed value. |

### Control signals
- **RegDst**: Decide if the register which is written is rt or rd. Type R is rd, addi and lw are rt. (0: rt, 1: rd, 2: $ra for jal)
- **ALUSrc**: Decide if second input of ALU is the value of register or imm. (0: register rt, 1: sign-extended imm)
- **MemtoReg**: Decide if the writing value in register is the ALU result or the value read in memory. (0: ALU result, 1: memory, 2: PC + 4 for jal)
- **RegWrite**: Decide if writing in register or not.
- **MemRead**: Decide if read from memory
- **MemWrite**: Decide if write to memory.
- **Branch**: Distinguish if it is instruction of beq or bne.
- **Jump**: Distinguish if it is instruction of j or jal.
- **JumpReg**: Distinguish if it is instruction of jr.
- **ALUOp**: The operation of the ALU (add, sub, or slt). R-type uses funct to decide it.

## 3. Examples
All expected values were checked by running the same program in MARS.

### Example 1: `programs/sum.asm`
Adds 1 to 10 with a loop. Uses addi, add, beq, j.

| Register | Expected |
|---|---|
| $t0 (sum) | 55 |
| $t1 (counter) | 11 |
| $t2 (end value) | 11 |

### Example 2: `programs/memfunc.asm`
Stores two values in memory and loads them back, compares and subtracts them, skips one line with bne, and calls a function `double` with jal and returns with jr. Uses sw, lw, slt, sub, bne, jal, jr (and addi, add, j).

| Register / Memory | Expected |
|---|---|
| $s0, $s1 | 14, -6 |
| $t2 (slt) | 1 |
| $t3 (sub) | 20 |
| $t4 (skipped) | 0 |
| $v0 (return value) | 14 |
| $ra | 0x00400030 |
| MEM[0x10008000], MEM[0x10008004] | 14, -6 |

### Example 3: Example 2 with RegWrite stuck at 0
No register is written, but sw still runs because it only uses MemWrite, so 0 is stored in memory.
Since jal cannot save the return address, jr jumps to address 0 and the simulation stops.

| Register / Memory | Expected |
|---|---|
| all registers | not changed |
| MEM[0x10008000], MEM[0x10008004] | 0, 0 |
| final PC | 0x00000000 |

The full test results are in `tests/results.md`.