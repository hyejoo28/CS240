# MIPSzy Single-Cycle Processor Simulator

A Python simulator of a single-cycle MIPS processor, based on zyBooks Chapter 7 (MIPSzy).
It reads machine code dumped from MARS and executes one instruction per cycle,
passing every instruction through the same datapath: control unit, register file,
ALU, data memory, multiplexers, and next-PC logic.

## Requirements
- Python 3.12 (no extra packages)
- MARS 4.5 (only needed to write new example programs)

## Files
| File | Description |
|---|---|
| `sim.py` | The simulator |
| `SPEC.md` | Specification: components and control signals |
| `programs/sum.asm`, `sum.hex` | Example 1: sum of 1 to 10 (addi, add, beq, j) |
| `programs/memfunc.asm`, `memfunc.hex` | Example 2: memory and function call (sw, lw, slt, sub, bne, jal, jr) |
| `tests/test_sim.py` | 21 tests (component tests and program tests) |
| `tests/results.md` | Test results |

## How to run
Run from the `Final-project` folder:

```
python sim.py
```

This runs `programs/memfunc.hex` twice and prints one trace line per cycle
(PC, machine code, control signals that are on, and the changed register or memory value).

1. **Normal run**: the program finishes after 14 cycles.
2. **Fault run** (RegWrite stuck at 0): registers are never written, but `sw` still writes to memory
   because it only uses MemWrite. Since `jal` cannot save the return address, `jr $ra`
   jumps to address 0 and the simulation stops.

## How to test
Run from the `Final-project` folder:

```
python -m tests.test_sim
```

Each test compares the simulator's result with the expected value from MARS.
The results are saved to `tests/results.md`.

## How to make a new program
1. Write a `.asm` file in MARS using only the supported instructions below.
   Do not use pseudo-instructions (`li`, `move`, `la`, ...), because MARS turns them into
   instructions this simulator does not support.
   Use `$gp` as the base address for memory (e.g. `sw $t0, 0($gp)`).
2. Assemble it (F3).
3. File → Dump Memory → Segment `.text`, Format `Hexadecimal Text` → save it in `programs/`.
4. Change the file name in the MAIN block of `sim.py` and run it.

## Supported instructions
`lw`, `sw`, `add`, `addi`, `sub`, `slt`, `j`, `jal`, `beq`, `bne`, `jr`

## Notes
- Code starts at `0x00400000`, and `$gp` = `0x10008000`, `$sp` = `0x7FFFEFFC`, the same as MARS.
- The simulation stops when the PC leaves the loaded program.
- Control signal names follow the standard textbook (Patterson & Hennessy).
  The mapping to the zyBooks names is in the report.