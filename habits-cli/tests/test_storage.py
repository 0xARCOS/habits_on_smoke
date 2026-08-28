"""Tests de persistencia: schema y operaciones sobre SQLite."""

import sqlite3

import pytest

from datetime import date, datetime, timedelta

from habits.storage import (
    calcular_racha_actual,
    crear_conexion,
    crear_habito,
    es_nuevo,
    obtener_marcas_hoy,
    obtener_todos_habitos,
    registrar_marca,
)


@pytest.fixture
def conexion():
    conexion = crear_conexion(":memory:")
    yield conexion
    conexion.close()


def test_crear_conexion_crea_tabla_habitos_con_columnas_correctas():
    """La tabla habitos debe existir con las columnas del schema."""
    conexion = crear_conexion(":memory:")
    cursor = conexion.execute("PRAGMA table_info(habitos)")
    columnas = {fila[1] for fila in cursor.fetchall()}
    assert columnas == {"id", "nombre", "frecuencia_esperada", "fecha_creacion"}


def test_crear_conexion_crea_tabla_marcas_con_columnas_correctas():
    """La tabla marcas debe existir con las columnas del schema."""
    conexion = crear_conexion(":memory:")
    cursor = conexion.execute("PRAGMA table_info(marcas)")
    columnas = {fila[1] for fila in cursor.fetchall()}
    assert columnas == {"id", "habito_id", "fecha"}


def test_crear_conexion_nombre_habito_es_unico():
    """La columna nombre de habitos debe tener restricción UNIQUE."""
    conexion = crear_conexion(":memory:")
    conexion.execute(
        "INSERT INTO habitos (nombre, frecuencia_esperada, fecha_creacion) "
        "VALUES ('Estudiar', 5, '2025-08-28T00:00:00-05:00')"
    )
    conexion.commit()
    try:
        conexion.execute(
            "INSERT INTO habitos (nombre, frecuencia_esperada, fecha_creacion) "
            "VALUES ('Estudiar', 3, '2025-08-28T00:00:00-05:00')"
        )
        assert False, "Debió lanzar IntegrityError por nombre duplicado"
    except sqlite3.IntegrityError:
        pass


def test_crear_habito_retorna_id_y_fecha_creacion(conexion):
    """crear_habito inserta el hábito y retorna su id y fecha_creacion."""
    habito_id, fecha_creacion = crear_habito(conexion, "Estudiar", 5)

    assert isinstance(habito_id, int)
    assert fecha_creacion is not None

    fila = conexion.execute(
        "SELECT nombre, frecuencia_esperada, fecha_creacion FROM habitos WHERE id = ?",
        (habito_id,),
    ).fetchone()
    assert fila == ("Estudiar", 5, fecha_creacion)


def test_crear_habito_con_nombre_duplicado_lanza_value_error(conexion):
    """Si el nombre ya existe, crear_habito lanza ValueError (no un
    error crudo de SQLite)."""
    crear_habito(conexion, "Estudiar", 5)
    with pytest.raises(ValueError):
        crear_habito(conexion, "Estudiar", 3)


def test_registrar_marca_hoy_inserta_fecha_local_de_hoy(conexion):
    """registrar_marca con fecha='hoy' inserta una marca cuya fecha
    coincide con el día calendario local actual."""
    habito_id, _ = crear_habito(conexion, "Estudiar", 5)

    registrar_marca(conexion, habito_id, fecha="hoy")

    filas = conexion.execute(
        "SELECT habito_id, fecha FROM marcas WHERE habito_id = ?",
        (habito_id,),
    ).fetchall()
    hoy = date.today().isoformat()
    assert filas == [(habito_id, hoy)]


def test_registrar_marca_hoy_permite_multiples_marcas_mismo_dia(conexion):
    """Se pueden registrar varias marcas para el mismo hábito en el
    mismo día (ej: hábitos como 'tomar agua')."""
    habito_id, _ = crear_habito(conexion, "Tomar agua", 3)

    registrar_marca(conexion, habito_id, fecha="hoy")
    registrar_marca(conexion, habito_id, fecha="hoy")
    registrar_marca(conexion, habito_id, fecha="hoy")

    total = conexion.execute(
        "SELECT COUNT(*) FROM marcas WHERE habito_id = ?", (habito_id,)
    ).fetchone()[0]
    assert total == 3


def test_registrar_marca_manana_inserta_fecha_de_manana(conexion):
    """registrar_marca con fecha='mañana' inserta la marca con la
    fecha local del día siguiente."""
    habito_id, _ = crear_habito(conexion, "Estudiar", 5)

    registrar_marca(conexion, habito_id, fecha="mañana")

    fila = conexion.execute(
        "SELECT fecha FROM marcas WHERE habito_id = ?", (habito_id,)
    ).fetchone()
    manana = (date.today() + timedelta(days=1)).isoformat()
    assert fila == (manana,)


def test_registrar_marca_fecha_invalida_lanza_value_error(conexion):
    """Cualquier valor de fecha distinto de 'hoy' o 'mañana' (incluidos
    días pasados) se rechaza."""
    habito_id, _ = crear_habito(conexion, "Estudiar", 5)

    with pytest.raises(ValueError):
        registrar_marca(conexion, habito_id, fecha="ayer")


def test_registrar_marca_fecha_pasada_explicita_lanza_value_error(conexion):
    """Una fecha ISO pasada explícita también se rechaza (no solo la
    palabra 'ayer')."""
    habito_id, _ = crear_habito(conexion, "Estudiar", 5)
    fecha_pasada = (date.today() - timedelta(days=2)).isoformat()

    with pytest.raises(ValueError):
        registrar_marca(conexion, habito_id, fecha=fecha_pasada)


def test_obtener_todos_habitos_vacio_retorna_lista_vacia(conexion):
    """Sin hábitos creados, retorna una lista vacía."""
    assert obtener_todos_habitos(conexion) == []


def test_obtener_todos_habitos_retorna_tuplas_en_orden_de_creacion(conexion):
    """Retorna (id, nombre, frecuencia, fecha_creacion) ordenados por
    fecha_creacion ascendente (más antiguos primero)."""
    id1, fecha1 = crear_habito(conexion, "Estudiar", 5)
    id2, fecha2 = crear_habito(conexion, "Leer", 3)

    resultado = obtener_todos_habitos(conexion)

    assert resultado == [
        (id1, "Estudiar", 5, fecha1),
        (id2, "Leer", 3, fecha2),
    ]


def test_obtener_marcas_hoy_retorna_las_marcas_del_dia_indicado(conexion):
    """Registra 3 marcas hoy y obtiene esas 3 marcas para la fecha
    de hoy."""
    habito_id, _ = crear_habito(conexion, "Tomar agua", 3)
    registrar_marca(conexion, habito_id, fecha="hoy")
    registrar_marca(conexion, habito_id, fecha="hoy")
    registrar_marca(conexion, habito_id, fecha="hoy")

    hoy = date.today().isoformat()
    resultado = obtener_marcas_hoy(conexion, habito_id, hoy)

    assert len(resultado) == 3


def test_obtener_marcas_hoy_no_incluye_marcas_de_otro_dia(conexion):
    """Las marcas de mañana no cuentan al consultar las de hoy."""
    habito_id, _ = crear_habito(conexion, "Estudiar", 5)
    registrar_marca(conexion, habito_id, fecha="hoy")
    registrar_marca(conexion, habito_id, fecha="mañana")

    hoy = date.today().isoformat()
    resultado = obtener_marcas_hoy(conexion, habito_id, hoy)

    assert len(resultado) == 1


def test_obtener_marcas_hoy_sin_marcas_retorna_lista_vacia(conexion):
    """Sin marcas registradas para ese día, retorna lista vacía."""
    habito_id, _ = crear_habito(conexion, "Estudiar", 5)

    hoy = date.today().isoformat()
    assert obtener_marcas_hoy(conexion, habito_id, hoy) == []


def test_crear_habito_fecha_creacion_incluye_offset_de_zona_horaria(conexion):
    """fecha_creacion se almacena en formato ISO 8601 con offset UTC
    explícito (ej: '...+00:00' o '...-05:00'), no en hora ingenua."""
    _, fecha_creacion = crear_habito(conexion, "Estudiar", 5)

    fecha_parseada = datetime.fromisoformat(fecha_creacion)
    assert fecha_parseada.tzinfo is not None
    assert fecha_parseada.utcoffset() is not None


def test_es_nuevo_retorna_true_para_habito_creado_hoy(conexion):
    """Un hábito creado en el día calendario local actual es 'nuevo'."""
    _, fecha_creacion = crear_habito(conexion, "Estudiar", 5)

    assert es_nuevo(fecha_creacion) is True


def test_es_nuevo_retorna_false_para_fecha_de_ayer():
    """Un hábito cuya fecha_creacion es de un día calendario anterior
    ya no es 'nuevo'."""
    ayer = datetime.now().astimezone() - timedelta(days=1)
    fecha_creacion = ayer.isoformat()

    assert es_nuevo(fecha_creacion) is False


def _crear_habito_con_fecha(conexion, nombre, frecuencia, fecha_creacion):
    """Helper de test: inserta un hábito con una fecha_creacion
    controlada (para simular hábitos de días anteriores)."""
    cursor = conexion.execute(
        "INSERT INTO habitos (nombre, frecuencia_esperada, fecha_creacion) "
        "VALUES (?, ?, ?)",
        (nombre, frecuencia, fecha_creacion),
    )
    conexion.commit()
    return cursor.lastrowid


def _marcar_fecha(conexion, habito_id, fecha_iso):
    """Helper de test: inserta una marca directamente con una fecha
    ISO controlada (evita la restricción hoy/mañana de
    registrar_marca)."""
    conexion.execute(
        "INSERT INTO marcas (habito_id, fecha) VALUES (?, ?)",
        (habito_id, fecha_iso),
    )
    conexion.commit()


def test_calcular_racha_actual_habito_de_un_solo_dia_que_cumple(conexion):
    """Hábito creado hoy, frecuencia 1, marcado hoy: racha = 1."""
    habito_id, _ = crear_habito(conexion, "Estudiar", 1)
    registrar_marca(conexion, habito_id, fecha="hoy")

    assert calcular_racha_actual(conexion, habito_id) == 1


def test_calcular_racha_actual_acumula_a_traves_de_varios_dias(conexion):
    """Hábito creado hace 2 días con frecuencia 1:
    - Día de creación: 1 marca -> cumple -> racha 0+1=1
    - Ayer: sin marcas -> incumple -> racha 1-1=0
    - Hoy: sin marcas (aún) -> incumple -> racha 0-1=-1
    calcular_racha_actual debe reflejar el recorrido completo: -1.
    """
    hace_2_dias = (datetime.now().astimezone() - timedelta(days=2)).isoformat()
    ayer = (date.today() - timedelta(days=1)).isoformat()
    hace_2_dias_fecha = (date.today() - timedelta(days=2)).isoformat()

    habito_id = _crear_habito_con_fecha(conexion, "Estudiar", 1, hace_2_dias)
    _marcar_fecha(conexion, habito_id, hace_2_dias_fecha)
    # Sin marcas ayer, sin marcas hoy.

    assert calcular_racha_actual(conexion, habito_id) == -1


def test_calcular_racha_actual_marca_lunes_lista_martes_sin_marcar(conexion):
    """Escenario del 'Hecho cuando' de T23: hábito creado ayer y
    marcado ayer (cumpliendo), hoy sin marcar todavía: la racha
    recalculada refleja el incumplimiento del día de hoy."""
    ayer_creacion = (datetime.now().astimezone() - timedelta(days=1)).isoformat()
    ayer_fecha = (date.today() - timedelta(days=1)).isoformat()

    habito_id = _crear_habito_con_fecha(conexion, "Estudiar", 1, ayer_creacion)
    _marcar_fecha(conexion, habito_id, ayer_fecha)

    # Ayer cumplió (racha 0->1). Hoy sin marcar (racha 1->0).
    assert calcular_racha_actual(conexion, habito_id) == 0
