"""Tests del dominio puro: evaluación de rachas y cálculo de estado."""

import pytest

from habits.core import calcular_estado, evaluar_racha


def test_evaluar_racha_incrementa_cuando_cumple_frecuencia():
    """Si las marcas de hoy son exactamente la frecuencia esperada,
    la racha debe incrementar en 1 (criterio estricto)."""
    marcas_hoy = ["m1", "m2", "m3", "m4", "m5"]
    resultado = evaluar_racha(
        frecuencia=5,
        marcas_hoy=marcas_hoy,
        racha_anterior=3,
        es_nuevo=False,
    )
    assert resultado == 4


def test_evaluar_racha_decrementa_cuando_incumple_frecuencia():
    """Si las marcas de hoy son menos que la frecuencia esperada,
    la racha debe decrementar en 1 (puede volverse negativa)."""
    resultado = evaluar_racha(
        frecuencia=5,
        marcas_hoy=["m1", "m2"],
        racha_anterior=3,
        es_nuevo=False,
    )
    assert resultado == 2


def test_evaluar_racha_decrementa_a_negativa_sin_marcas():
    """Sin marcas, la racha puede volverse negativa."""
    resultado = evaluar_racha(
        frecuencia=5,
        marcas_hoy=[],
        racha_anterior=0,
        es_nuevo=False,
    )
    assert resultado == -1


def test_evaluar_racha_incrementa_cuando_sobrecumple_frecuencia():
    """Si las marcas de hoy superan la frecuencia esperada,
    la racha también incrementa en 1."""
    resultado = evaluar_racha(
        frecuencia=5,
        marcas_hoy=["m1", "m2", "m3", "m4", "m5", "m6"],
        racha_anterior=0,
        es_nuevo=False,
    )
    assert resultado == 1


def test_calcular_estado_activo_con_racha_positiva():
    """Con racha positiva, el estado es activo."""
    assert calcular_estado(racha=1, es_nuevo=False) == "activo"


def test_calcular_estado_activo_cuando_es_nuevo():
    """Un hábito recién creado hoy es activo aunque su racha sea 0."""
    assert calcular_estado(racha=0, es_nuevo=True) == "activo"


def test_calcular_estado_roto_con_racha_no_positiva_y_no_nuevo():
    """Sin racha positiva y sin ser nuevo, el estado es roto."""
    assert calcular_estado(racha=-1, es_nuevo=False) == "roto"
    assert calcular_estado(racha=0, es_nuevo=False) == "roto"


# --- T5: cobertura ampliada con casos parametrizados ---

# (frecuencia, num_marcas, racha_anterior, es_nuevo, racha_esperada)
CASOS_EVALUAR_RACHA = [
    (1, 0, 0, False, -1),
    (1, 1, 0, False, 1),
    (2, 1, 0, False, -1),
    (2, 2, 0, False, 1),
    (3, 3, 2, False, 3),
    (3, 2, 2, False, 1),
    (5, 0, -2, False, -3),
    (5, 5, -2, False, -1),
    (5, 10, -2, False, -1),
    (7, 7, 5, False, 6),
    (7, 6, 5, False, 4),
    (7, 0, 0, True, -1),
    (1, 1, 0, True, 1),
    (4, 4, 3, True, 4),
    (4, 3, 3, True, 2),
]


@pytest.mark.parametrize(
    "frecuencia, num_marcas, racha_anterior, es_nuevo, racha_esperada",
    CASOS_EVALUAR_RACHA,
)
def test_evaluar_racha_casos_parametrizados(
    frecuencia, num_marcas, racha_anterior, es_nuevo, racha_esperada
):
    """evaluar_racha no depende de es_nuevo: solo compara marcas vs
    frecuencia. Se prueba con distintas combinaciones de frecuencia,
    número de marcas y racha anterior (incluida racha negativa)."""
    marcas_hoy = [f"m{i}" for i in range(num_marcas)]
    resultado = evaluar_racha(frecuencia, marcas_hoy, racha_anterior, es_nuevo)
    assert resultado == racha_esperada


@pytest.mark.parametrize(
    "racha, es_nuevo, estado_esperado",
    [
        (5, False, "activo"),
        (1, False, "activo"),
        (0, False, "roto"),
        (-1, False, "roto"),
        (-5, False, "roto"),
        (0, True, "activo"),
        (-1, True, "activo"),
        (3, True, "activo"),
    ],
)
def test_calcular_estado_casos_parametrizados(racha, es_nuevo, estado_esperado):
    """calcular_estado cubre todas las combinaciones de signo de racha
    y de la bandera es_nuevo."""
    assert calcular_estado(racha, es_nuevo) == estado_esperado
