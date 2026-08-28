"""Dominio puro: evaluación de rachas y cálculo de estado de hábitos.

Este módulo no conoce la CLI ni la base de datos. Solo recibe datos
escalares y retorna resultados. Ver docs/constitution.md, principio 3.
"""


def evaluar_racha(frecuencia, marcas_hoy, racha_anterior, es_nuevo):
    """Evalúa la nueva racha según el criterio estricto.

    Si el número de marcas de hoy es igual o mayor a la frecuencia
    esperada, la racha incrementa en 1. Si es menor, decrementa en 1
    (la racha puede volverse negativa).
    """
    if len(marcas_hoy) >= frecuencia:
        return racha_anterior + 1
    return racha_anterior - 1


def calcular_estado(racha, es_nuevo):
    """Calcula el estado de un hábito a partir de su racha.

    El estado es "activo" si la racha es positiva o si el hábito
    fue creado hoy (es_nuevo). En caso contrario es "roto".
    """
    if racha > 0 or es_nuevo:
        return "activo"
    return "roto"
