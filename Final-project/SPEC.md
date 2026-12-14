# MIPSzy Single-Cycle Processor Simulator

## 1. Concept
This is 'MIPSzy Single-Cycle Processor Simulator' made with Python.
MIPS machine code which was dumped by MARS is input of this simulator.
The simulator will execute one instruction per one cycle. Every cycle, it will print the PC, control signal, changed register and memory value.

The list of possible instructions is below:
lw, sw, add, addi, sub, slt, j, jal, beq, bne

Also, broken processor can be observed by making 'RegWrite' to 0.

The order of running a program is Assembly, machine code, executing. The simulator will show the last process, how hardware executes instruction.


## 2. Components
| Component | Input | Expected behavior |
|---|---|---|
| Loader | File dumped by MARS | Load in instructions in order in instruction memory. First instruction is on 0x00400000, and the next will be on the address added 4. |
| Decoder | a 32-bit instruction  | Split the instruction by op, rs, rt, rd, shamt, funct, imm, address field. |
| Control Unit | opcode (If it is type R, funct too.) | Choose 0/1 in 8 control signals. |
| Register File | two numbers of register which are read, the number of register which is written, writing value, RegWrite  | Read two values. If RegWrite is 1, write the value. $zero is always 0. |
| Sign Extender | 16-bit imm | extend the imm to 32-bit. copy the leftmost sign bit to keep the negative number same value.|
| ALU | two values, type of operation | According to the type of operation, add, or subtract, or compare. Output the result and Signal of zero. |
| Data Memory | the address, writing value, MemRead, MemWrite | If MemRead is 1, read the address. If MemWrite is 1, write the writing value to the address. |
| Next-PC Logic | PC, imm, address, Branch, Zero, Jump | Usually next PC is PC + 4. If Branch is 1 and the condition is true, next PC is PC + 4 + 4 x imm. If Jump is 1, next PC is address x 4. For jal, PC + 4 is also saved in $ra. |
| Tracer | Every status per cycle | print PC, instruction, control signals, changed value. |

### Control signals
- **RegDst**: Decide if the register which is written is rt or rd. Type R is rd, addi and lw are rt.
- **ALUSrc**: Decide if second input of ALU is the value of register or imm.
- **MemtoReg**: Decide if the writing value in register is the ALU result or the value read in memory.
- **RegWrite**: Decide if writing in register or not.
- **MemRead**: Decide if read from memory
- **MemWrite**: Decide if write to memory.
- **Branch**: Distinguish if it is instruction of beq or bne.
- **Jump**: Distinguish if it is instruction of j or jal.

## 3. Examples