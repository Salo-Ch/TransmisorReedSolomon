from base_7 import base_7

CARACTERES_VALIDOS = "abcdefghijklmnopqrstuvwxyz "

def convertir_texto(texto: str):
    mensajes = []
    for char in texto:
        codificado = letra_a_nums(char)
        mensajes.append(codificado)
    return mensajes

def codificar(M):
    C = []
    for m in M:
        if m is None:
            C.append(None)
            continue
        C.append(codificar_uno(m))
    return C

def corregir_todo(mensajes: list):
    C = []
    
    for mensaje in mensajes:
        corregido = corregir(mensaje)
        if corregido != None:
            C.append(corregido)
        else:
            C.append(None)

    return C

def decodificar(mensajes: list, corr: bool = True):
    M = []

    for mensaje in mensajes:
        if not corr and not es_valido(mensaje):
            M.append(None)
            continue

        corregido = corregir(mensaje)
        if corregido != None:
            M.append(decodificar_uno(corregido))
        else:
            M.append(None)

    return M

def decodificar_texto(mensajes: list, corr: bool = True):
    texto = ""
    for mensaje in mensajes:
        if not corr and not es_valido(mensaje):
            texto += "\\_"
            continue
        
        corregido = corregir(mensaje)
        if corregido != None:
            texto += nums_a_letra(decodificar_uno(corregido))
        else:
            texto += "\\_"
    return texto

def letra_a_nums(letra: str) -> list | None:
    if len(letra) != 1:
        return None

    # Letra a número
    n = ord(letra.lower()) - 97
    
    # Manejar espacio
    if n == -65:
        n = 26
    elif n < 0 or n > 25:
        print("Caracter invalido: " + letra)
        return None

    valores = [base_7(n // 49), base_7(n // 7), base_7(n % 7)]

    return valores

def nums_a_letra(m):
    n = m[0].valor * 49 + m[1].valor * 7 + m[2].valor
    if n == 26:
        return " "
    return chr(n + 97).upper()

def codificar_uno(m):
    res = []
    for i in range(1, 7, 1):
        x = base_7(i)
        val = m[0] + m[1] * x + m[2] * x ** 2
        res.append(val)

    s = ""
    for val in res:
        s += str(val) + " "

    return res

def sindromes(r):
    S = []
    for j in range(1, 4, 1):
        s = base_7(0)
        for i in range(6):
            x = base_7(i + 1)
            s += x ** j * r[i]
        S.append(s)
    return S

def es_valido(r: list) -> bool:
    if r is None:
        return False
    if len(r) != 6:
        return False
    
    S1, S2, S3 = sindromes(r)

    r = [base_7(n) for n in r]
    
    if S1 == S2 == S3 == 0:
        return True

    return False

def corregir(r: list) -> list | None:
    if r is None:
        # print("Rechazado: " + str(r))
        return None
    if len(r) != 6:
        # print("Rechazado: " + " ".join(str(r)))
        return None
    
    S1, S2, S3 = sindromes(r)

    r = [base_7(n) for n in r]
    
    if S1 == S2 == S3 == 0:
        # Se acepta
        pass
    elif S1 == 0 or S2 == 0:
        # print("Rechazado: " + " ".join(str(r)))
        return None
    else:
        X = S1 ** -1
        E = S1 ** 2 * S2 ** -1
        if S3 != S2 * X:
            # print("Rechazado: " + " ".join(str(r)))
            return None
        else:
            nuevo = r[X.valor - 1] - E
            r[X.valor - 1] = nuevo
            # Para verificar
            corregir(r)
    return r

def decodificar_uno(C: list):
    m0 = base_7(0)
    for c in C:
        m0 += c
    m0 = m0.inv_ad()

    m1 = base_7(0)
    for i in range(len(C)):
        m1 += C[i] * (base_7(i + 1) ** 5)
    m1 = m1.inv_ad()

    m2 = base_7(0)
    for i in range(len(C)):
        m2 += C[i] * (base_7(i + 1) ** 4)
    m2 = m2.inv_ad()

    return [m0, m1, m2]