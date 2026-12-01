import dis


def calculate(value):
    return value * 2 + 1


dis.dis(calculate)
# dis.dis prints the disassembly and returns None.
# Bytecode is an implementation detail; inspect it to learn, not to write app logic.
