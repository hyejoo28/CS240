# Test Results

| Test | Expected | Actual | Result |
|---|---|---|---|
| decode op | 43 | 43 | PASS |
| decode rs | 28 | 28 | PASS |
| decode rt | 8 | 8 | PASS |
| decode imm | 4 | 4 | PASS |
| sign extend negative | -6 | -6 | PASS |
| compare a negative | (1, False) | (1, False) | PASS |
| zero flag on sub | (0, True) | (0, True) | PASS |
| $zero stays 0 | 0 | 0 | PASS |
| MemtoReg on lw | 1 | 1 | PASS |
| unaligned address raises error | True | True | PASS |
| $t0 in sum.hex | 55 | 55 | PASS |
| cycles in sum.hex | 44 | 44 | PASS |
| $s1 in memfunc.hex | -6 | -6 | PASS |
| $t2 in memfunc.hex | 1 | 1 | PASS |
| $t3 in memfunc.hex | 20 | 20 | PASS |
| $t4 in memfunc.hex | 0 | 0 | PASS |
| $v0 in memfunc.hex | 14 | 14 | PASS |
| $ra in memfunc.hex | 4194352 | 4194352 | PASS |
| dmem[0x10008004] in memfunc.hex | 4294967290 | 4294967290 | PASS |
| dmem[0x10008000] in memfunc.hex (fault) | 0 | 0 | PASS |
| pc in memfunc.hex (fault) | 0 | 0 | PASS |