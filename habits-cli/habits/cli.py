"""Interfaz de línea de comandos.

Orquesta storage.py y core.py. Todos los mensajes al usuario están
en español. Ver docs/constitution.md, principios 3 y 6.
"""

import click

from habits import core, storage


@click.group()
@click.option(
    "--db",
    "db_path",
    default="habits.db",
    help="Ruta al archivo de base de datos SQLite.",
)
@click.pass_context
def cli(ctx, db_path):
    """habits-cli: registra hábitos de estudio y calcula rachas."""
    ctx.obj = {"db_path": db_path}


@cli.command("crear-habito")
@click.argument("nombre")
@click.argument("frecuencia", type=int)
@click.pass_context
def crear_habito_comando(ctx, nombre, frecuencia):
    """Crea un hábito nuevo con NOMBRE y FRECUENCIA esperada (veces por semana)."""
    if not nombre.strip():
        click.echo("Error: El nombre del hábito no puede estar vacío", err=True)
        raise SystemExit(1)
    if "\n" in nombre or "\r" in nombre:
        click.echo(
            "Error: El nombre del hábito no puede contener saltos de línea",
            err=True,
        )
        raise SystemExit(1)
    if frecuencia <= 0:
        click.echo("Error: La frecuencia esperada debe ser mayor que cero", err=True)
        raise SystemExit(1)

    conexion = storage.crear_conexion(ctx.obj["db_path"])
    try:
        storage.crear_habito(conexion, nombre, frecuencia)
    except ValueError as error:
        click.echo(f"Error: {error}", err=True)
        raise SystemExit(1)
    finally:
        conexion.close()
    click.echo(f"Hábito '{nombre}' creado con frecuencia {frecuencia} veces por semana.")


def _buscar_habito(conexion, nombre):
    """Busca (id, frecuencia_esperada, fecha_creacion) de un hábito
    por nombre. Retorna None si no existe.
    """
    return conexion.execute(
        "SELECT id, frecuencia_esperada, fecha_creacion FROM habitos WHERE nombre = ?",
        (nombre,),
    ).fetchone()


@cli.command("marcar")
@click.argument("nombre")
@click.option(
    "--fecha",
    type=click.Choice(["hoy", "mañana"]),
    default="hoy",
    help="Día para el que se registra la marca (hoy o mañana).",
)
@click.pass_context
def marcar_comando(ctx, nombre, fecha):
    """Marca el hábito NOMBRE como hecho para hoy o mañana."""
    conexion = storage.crear_conexion(ctx.obj["db_path"])
    try:
        habito = _buscar_habito(conexion, nombre)
        if habito is None:
            click.echo(f"Error: No existe un hábito con el nombre '{nombre}'", err=True)
            raise SystemExit(1)
        habito_id, _frecuencia_esperada, fecha_creacion = habito

        storage.registrar_marca(conexion, habito_id, fecha=fecha)

        habito_es_nuevo = storage.es_nuevo(fecha_creacion)
        racha = storage.calcular_racha_actual(conexion, habito_id)
        estado = core.calcular_estado(racha, es_nuevo=habito_es_nuevo)
    finally:
        conexion.close()

    click.echo(f"Marca registrada para '{nombre}'. Racha: {racha}. Estado: {estado}.")


@cli.command("listar")
@click.pass_context
def listar_comando(ctx):
    """Lista todos los hábitos con su racha, frecuencia y estado."""
    conexion = storage.crear_conexion(ctx.obj["db_path"])
    try:
        habitos = storage.obtener_todos_habitos(conexion)

        if not habitos:
            click.echo("No hay hábitos registrados. Crea uno con `crear-habito`.")
            return

        encabezado = f"{'Nombre':<20} {'Racha':>6} {'Frecuencia':>10} {'Estado':<8}"
        click.echo(encabezado)
        for habito_id, nombre, frecuencia_esperada, fecha_creacion in habitos:
            habito_es_nuevo = storage.es_nuevo(fecha_creacion)
            racha = storage.calcular_racha_actual(conexion, habito_id)
            estado = core.calcular_estado(racha, es_nuevo=habito_es_nuevo)
            click.echo(
                f"{nombre:<20} {racha:>6} {frecuencia_esperada:>10} {estado:<8}"
            )
    finally:
        conexion.close()
