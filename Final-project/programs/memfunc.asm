# Initial values
## addi destination, reg1, number / (destination = reg1 + number)
addi $t0, $zero, 14
addi $t1, $zero, -6

# Storing in memory
## sw source, offset(base) / (memory[base + offset] = source)
sw $t0, 0($gp)
sw $t1, 4($gp)

# Loading from memory
## lw register, offset(base) / (register = memory[base + offset])
lw $s0, 0($gp)
lw $s1, 4($gp)

# Comparing
## slt destination, A, B / (destination = 1 if A<B else 0)
slt $t2, $s1, $s0

# Subtracting
## sub destination, A, B / (destination = A - B)
sub $t3, $s0, $s1

# Branching
## bne A, B, Label / (Jump to Label if A!=B)
bne $t2, $zero, call

# To be skipped
addi $t4, $zero, 99

# Calling a function
call:
addi $a0, $zero, 7
jal double
j end

# Function: double
double:
add $v0, $a0, $a0
jr $ra

end:
