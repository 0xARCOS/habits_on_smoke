"""Persistencia: schema y acceso a SQLite.

Este módulo no calcula rachas ni estados (eso vive en habits.core).
Solo crea la conexión, el schema y expone operaciones de lectura y
escritura. Ver docs/constitution.md, principios 3 y 5.
"""

import sqlite3
from datetime import date, datetime, timedelta

from habits import core

_SCHEMA = """
CREATE TABLE IF NOT EXISTS habitos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL UNIQUE,
    frecuencia_esperada INTEGER NOT NULL,
    fecha_creacion TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS marcas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    habito_id INTEGER NOT NULL,
    fecha TEXT NOT NULL,
    FOREIGN KEY (habito_id) REFERENCES habitos (id)
);
"""


def crear_conexion(ruta_bd):
    """Crea (si no existe) el schema y retorna una conexión SQLite.

    ruta_bd puede ser ":memory:" (para tests) o una ruta de archivo.
    """
    conexion = sqlite3.connect(ruta_bd)
    conexion.execute("PRAGMA foreign_keys = ON")
    conexion.executescript(_SCHEMA)
    conexion.commit()
    return conexion


def crear_habito(conexion, nombre, frecuencia_esperada):
    """Crea un hábito y retorna (id, fecha_creacion).

    Lanza ValueError si el nombre ya existe.
    """
    fecha_creacion = datetime.now().astimezone().isoformat()
    try:
        cursor = conexion.execute(
            "INSERT INTO habitos (nombre, frecuencia_esperada, fecha_creacion) "
            "VALUES (?, ?, ?)",
            (nombre, frecuencia_esperada, fecha_creacion),
        )
        conexion.commit()
    except sqlite3.IntegrityError:
        raise ValueError(f"Ya existe un hábito con el nombre '{nombre}'")
    return cursor.lastrowid, fecha_creacion


def registrar_marca(conexion, habito_id, fecha="hoy"):
    """Registra una marca de cumplimiento para un hábito.

    fecha admite únicamente "hoy" o "mañana" (no se permiten días
    pasados). Lanza ValueError para cualquier otro valor.
    """
    if fecha == "hoy":
        fecha_local = date.today()
    elif fecha == "mañana":
        fecha_local = date.today() + timedelta(days=1)
    else:
        raise ValueError(
            "Solo se puede marcar un hábito para 'hoy' o 'mañana'"
        )
    conexion.execute(
        "INSERT INTO marcas (habito_id, fecha) VALUES (?, ?)",
        (habito_id, fecha_local.isoformat()),
    )
    conexion.commit()


def obtener_todos_habitos(conexion):
    """Retorna todos los hábitos como tuplas
    (id, nombre, frecuencia_esperada, fecha_creacion),
    ordenados por fecha_creacion ascendente (más antiguos primero).
    """
    cursor = conexion.execute(
        "SELECT id, nombre, frecuencia_esperada, fecha_creacion "
        "FROM habitos ORDER BY fecha_creacion ASC"
    )
    return cursor.fetchall()


def es_nuevo(fecha_creacion):
    """Determina si un hábito fue creado en el día calendario local
    actual, a partir de su fecha_creacion (ISO 8601 con offset)."""
    fecha_creacion_local = datetime.fromisoformat(fecha_creacion).astimezone()
    return fecha_creacion_local.date() == datetime.now().astimezone().date()


def obtener_marcas_hoy(conexion, habito_id, fecha):
    """Retorna la lista de fechas de las marcas de un hábito para el
    día indicado (formato ISO, ej: '2025-08-28')."""
    cursor = conexion.execute(
        "SELECT fecha FROM marcas WHERE habito_id = ? AND fecha = ?",
        (habito_id, fecha),
    )
    return [fila[0] for fila in cursor.fetchall()]


def calcular_racha_actual(conexion, habito_id):
    """Recalcula la racha actual de un hábito recorriendo, día por
    día, desde su fecha de creación hasta hoy (inclusive).

    No hay racha almacenada: siempre se deriva del historial de
    marcas (evaluación lazy, ver docs/constitution.md principio 5).
    """
    fila = conexion.execute(
        "SELECT frecuencia_esperada, fecha_creacion FROM habitos WHERE id = ?",
        (habito_id,),
    ).fetchone()
    frecuencia_esperada, fecha_creacion = fila

    fecha_de_creacion = datetime.fromisoformat(fecha_creacion).astimezone().date()
    hoy = date.today()

    racha = 0
    dia = fecha_de_creacion
    while dia <= hoy:
        marcas_del_dia = obtener_marcas_hoy(conexion, habito_id, dia.isoformat())
        racha = core.evaluar_racha(
            frecuencia=frecuencia_esperada,
            marcas_hoy=marcas_del_dia,
            racha_anterior=racha,
            es_nuevo=(dia == fecha_de_creacion),
        )
        dia += timedelta(days=1)

    return racha
