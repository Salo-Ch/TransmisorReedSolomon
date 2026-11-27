import reed_solomon
from base_7 import base_7
import random
from copy import deepcopy

def enviar_sin_ruido(mensaje):
    """Se enviará el mensaje sin ruido"""
    return mensaje

def enviar_ruido_probabilistico(mensaje, p, semilla):
    """Se envía el mensaje donde para cada número del mismo existe
    una probabilidad p de que haya un error e, ambos basados en la semilla."""
    random.seed(semilla)
    nuevo = deepcopy(mensaje)
    for i in range(len(nuevo)):
        if nuevo[i] is None:
            continue
        for j in range(len(nuevo[i])):
            if random.random() <= p:
                nuevo[i][j] += base_7(random.randrange(1, 7))
    return nuevo

def enviar_con_rafaga(mensaje, pos_rafaga, l, semilla):
    """Se envía el mensaje con un error de ráfaga: desde la posición pos_rafaga
    cada número será alterado aleatoriamente, basado en la semilla, por l números."""
    
    random.seed(semilla)
    nuevo = deepcopy(mensaje)
    if pos_rafaga + l >= len(mensaje) * 6:
        print("Valores de ráfaga inválidos.")
        return nuevo
    
    for i in range(len(nuevo)):
        if nuevo[i] is None:
            continue
        for j in range(len(nuevo[i])):
            n = i * 6 + j
            if n >= pos_rafaga and n < pos_rafaga + l:
                nuevo[i][j] += base_7(random.randrange(1, 7))

    return nuevo

