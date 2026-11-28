import sys

# Predefined Hack symbols
SYMBOLS = {
    "R0": 0, "R1": 1, "R2": 2, "R3": 3, "R4": 4, "R5": 5, "R6": 6, "R7": 7,
    "R8": 8, "R9": 9, "R10": 10, "R11": 11, "R12": 12, "R13": 13, "R14": 14, "R15": 15,
    "SP": 0, "LCL": 1, "ARG": 2, "THIS": 3, "THAT": 4,
    "SCREEN": 16384, "KBD": 24576
}

COMP = {
    "0": "0101010", "1": "0111111", "-1": "0111010",
    "D": "0001100", "A": "0110000", "M": "1110000",
    "!D": "0001101", "!A": "0110001", "!M": "1110001",
    "-D": "0001111", "-A": "0110011", "-M": "1110011",
    "D+1": "0011111", "A+1": "0110111", "M+1": "1110111",
    "D-1": "0001110", "A-1": "0110010", "M-1": "1110010",
    "D+A": "0000010", "D+M": "1000010",
    "D-A": "0010011", "D-M": "1010011",
    "A-D": "0000111", "M-D": "1000111",
    "D&A": "0000000", "D&M": "1000000",
    "D|A": "0010101", "D|M": "1010101"
}

DEST = {
    "": "000", "M": "001", "D": "010", "MD": "011", "DM": "011",
    "A": "100", "AM": "101", "MA": "101", "AD": "110", "DA": "110",
    "AMD": "111", "ADM": "111"
}

JUMP = {
    "": "000", "JGT": "001", "JEQ": "010", "JGE": "011",
    "JLT": "100", "JNE": "101", "JLE": "110", "JMP": "111"
}


def is_valid_name(s):
    if not s or s[0].isdigit():
        return False
    allowed = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_.$:"
    for ch in s:
        if ch not in allowed:
            return False
    return True


def main():
    if len(sys.argv) < 2:
        print("Usage: python3 assembler.py <program.asm>")
        return

    asm_file = sys.argv[1]
    with open(asm_file, "r") as f:
        raw_lines = f.readlines()

    sym_map = dict(SYMBOLS)
    instructions = []
    rom_pos = 0

    # First reading: remove comments/blank lines and find labels
    for line_no, raw in enumerate(raw_lines, start=1):
        if "//" in raw:
            raw = raw.split("//", 1)[0]
        text = raw.strip().replace(" ", "").replace("\t", "")
        if text == "":
            continue

        if text.startswith("(") or text.endswith(")"):
            if not (text.startswith("(") and text.endswith(")")):
                print(f"Line {line_no}: invalid instruction")
                return
            lbl = text[1:-1]
            if not is_valid_name(lbl):
                print(f"Line {line_no}: invalid instruction")
                return
            sym_map[lbl] = rom_pos
        else:
            instructions.append((line_no, text))
            rom_pos += 1

    # Second reading: convert to 16-bit binary
    # Extra feature for K = 46 (46 mod 3 = 1):
    # For a wrong line, print a clear message with the line number instead of crashing
    next_ram = 16
    output_bits = []

    for line_no, inst in instructions:
        if inst.startswith("@"):
            arg = inst[1:]
            if arg == "":
                print(f"Line {line_no}: invalid instruction")
                return
            if arg.isdigit():
                addr = int(arg)
                if addr > 32767:
                    print(f"Line {line_no}: invalid instruction")
                    return
            elif is_valid_name(arg):
                if arg not in sym_map:
                    sym_map[arg] = next_ram
                    next_ram += 1
                addr = sym_map[arg]
            else:
                print(f"Line {line_no}: invalid instruction")
                return
            output_bits.append(format(addr, "016b"))
        else:
            d_part = ""
            c_part = inst
            j_part = ""
            if "=" in c_part:
                if c_part.count("=") > 1:
                    print(f"Line {line_no}: invalid instruction")
                    return
                d_part, c_part = c_part.split("=")
            if ";" in c_part:
                if c_part.count(";") > 1:
                    print(f"Line {line_no}: invalid instruction")
                    return
                c_part, j_part = c_part.split(";")
                if j_part == "":
                    print(f"Line {line_no}: invalid instruction")
                    return

            if d_part not in DEST or c_part not in COMP or j_part not in JUMP:
                print(f"Line {line_no}: invalid instruction")
                return

            bits = "111" + COMP[c_part] + DEST[d_part] + JUMP[j_part]
            output_bits.append(bits)

    hack_file = asm_file.rsplit(".", 1)[0] + ".hack"
    with open(hack_file, "w") as out:
        for line_bits in output_bits:
            out.write(line_bits + "\n")

    print("Saved", hack_file)


if __name__ == "__main__":
    main()
