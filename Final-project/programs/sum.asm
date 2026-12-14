
# Initial setting
## addi destination, reg1, number (destination = reg1 + number)
addi $t0, $zero, 0 	#sum
addi $t1, $zero, 1	#counting
addi $t2, $zero, 11	#to check if it is end

# Make a label
# add destination, reg1, reg2 (destination = reg1 + reg2)
## beq == if they are the same, jump to 'label' (Branch if EQual)
## bne == if they are different, jump to 'label' (Branch if Not Equal)
loop:
beq $t1, $t2, done	# if the loop ends, exit the loop
add $t0, $t0, $t1	# addition
addi $t1, $t1, 1	# to the next number
j loop

done:
