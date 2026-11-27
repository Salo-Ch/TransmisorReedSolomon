class base_7:
    MUL_TABLE = [
        [0, 0, 0, 0, 0, 0, 0],
        [0, 1, 2, 3, 4, 5, 6],
        [0, 2, 4, 6, 1, 3, 5],
        [0, 3, 6, 2, 5, 1, 4],
        [0, 4, 1, 5, 2, 6, 3],
        [0, 5, 3, 1, 6, 4, 2],
        [0, 6, 5, 4, 3, 2, 1]
    ]
    
    POW_TABLE = [
        [0, 1, 1, 1, 1, 1, 1],
        [0, 1, 2, 3, 4, 5, 6],
        [0, 1, 4, 2, 2, 4, 1],
        [0, 1, 1, 6, 1, 6, 6],
        [0, 1, 2, 4, 4, 2, 1],
        [0, 1, 4, 5, 2, 3, 6],
        [0, 1, 1, 1, 1, 1, 1]
    ]

    INV_TABLE = [1, 4, 5, 2, 3, 6]
    
    def __init__(self, num: base_7 | int) -> None:
        if isinstance(num, int):
            self.valor = num % 7
        if isinstance(num, base_7):
            self.valor = num.valor

    def __eq__(self, value: object) -> bool:
        if isinstance(value, base_7):
            return self.valor == value.valor
        if isinstance(value, int):
            return self.valor == value
        return False

    def __add__(self, other: base_7 | int):
        if isinstance(other, base_7):
            return base_7(self.valor + other.valor)
        elif isinstance(other, int):
            return self + base_7(other)

    def inv_mul(self):
        return base_7(self.INV_TABLE[self.valor - 1])

    def inv_ad(self):
            return base_7(7 - self.valor)
    
    def __sub__(self, other: base_7):
        return self + other.inv_ad()

    def __mul__(self, other: base_7 | int):
        if isinstance(other, base_7):
            return base_7(self.MUL_TABLE[self.valor][other.valor])
        elif isinstance(other, int):
            return self * base_7(other)
    
    def __pow__(self, other):
        if isinstance(other, base_7):
            return base_7(self.POW_TABLE[other.valor][self.valor])
        elif isinstance(other, int):
            if other == -1:
                return self.inv_mul()
            elif other >= 0 and other < 7:
                return self ** base_7(other)

    def __str__(self) -> str:
        return str(self.valor)
    def __repr__(self) -> str:
        return "base_7(" + str(self.valor) + ")"
    valor = 0
