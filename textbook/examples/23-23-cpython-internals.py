import dis


def calculate(value):
    return value * 2 + 1


print(dis.dis(calculate))
# Bytecode is an implementation detail; inspect it to learn, not to write app logic.
