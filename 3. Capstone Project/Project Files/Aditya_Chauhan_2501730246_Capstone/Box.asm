// Roll No: 2501730246 (K = 46)
// Starts at Row 46 -> SCREEN + 32*46 = 16384 + 1472 = 17856
// Height = 20 rows, Width = 16 * ((46 mod 4) + 1) = 48 pixels (3 words)

(POLL_KBD)
    @KBD
    D=M
    @PAINT
    D;JNE

(ERASE)
    @brush
    M=0
    @INIT_PTR
    0;JMP

(PAINT)
    @brush
    M=-1

(INIT_PTR)
    @SCREEN
    D=A
    @1472
    D=D+A
    @row_addr
    M=D

    @20
    D=A
    @rem_rows
    M=D

(ROW_STEP)
    @rem_rows
    D=M
    @POLL_KBD
    D;JEQ

    @brush
    D=M
    @row_addr
    A=M
    M=D
    A=A+1
    M=D
    A=A+1
    M=D

    @32
    D=A
    @row_addr
    M=D+M

    @rem_rows
    M=M-1

    @ROW_STEP
    0;JMP
