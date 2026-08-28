"""Tests de la interfaz de línea de comandos."""

import sqlite3
from datetime import date, datetime, timedelta

import pytest
from click.testing import CliRunner

from habits.cli import cli

# Palabras en inglés que no deben aparecer en mensajes propios del CLI.
PALABRAS_PROHIBIDAS = [
    "traceback",
    "exception",
    "invalid",
    "not found",
    "cannot",
    "unable",
    "failed",
    "success",
    "warning",
]


def test_crear_habito_con_nombre_y_frecuencia_no_lanza_error():
    """El comando crear-habito acepta nombre y frecuencia como
    argumentos posicionales."""
    runner = CliRunner()
    with runner.isolated_filesystem():
        resultado = runner.invoke(
            cli, ["--db", "test.db", "crear-habito", "Test", "5"]
        )
        assert resultado.exit_code == 0


def test_crear_habito_sin_frecuencia_falla():
    """Si falta el argumento de frecuencia, el comando rechaza la
    llamada (código de salida distinto de 0)."""
    runner = CliRunner()
    resultado = runner.invoke(cli, ["crear-habito", "Test"])
    assert resultado.exit_code != 0


def test_crear_habito_guarda_en_la_base_de_datos():
    """Tras ejecutar el comando, el hábito existe en la BD indicada."""
    runner = CliRunner()
    with runner.isolated_filesystem():
        runner.invoke(cli, ["--db", "test.db", "crear-habito", "Estudiar", "5"])

        conexion = sqlite3.connect("test.db")
        fila = conexion.execute(
            "SELECT nombre, frecuencia_esperada FROM habitos WHERE nombre = ?",
            ("Estudiar",),
        ).fetchone()
        conexion.close()
        assert fila == ("Estudiar", 5)


def test_crear_habito_muestra_mensaje_de_confirmacion_en_espanol():
    """El mensaje de éxito está en español."""
    runner = CliRunner()
    with runner.isolated_filesystem():
        resultado = runner.invoke(
            cli, ["--db", "test.db", "crear-habito", "Estudiar", "5"]
        )
        assert "creado" in resultado.output.lower()


def test_crear_habito_duplicado_muestra_error_en_espanol():
    """Si el nombre ya existe, el mensaje de error está en español y
    el código de salida indica fallo."""
    runner = CliRunner()
    with runner.isolated_filesystem():
        runner.invoke(cli, ["--db", "test.db", "crear-habito", "Estudiar", "5"])
        resultado = runner.invoke(
            cli, ["--db", "test.db", "crear-habito", "Estudiar", "3"]
        )
        assert resultado.exit_code != 0
        assert "ya existe" in resultado.output.lower()


def test_crear_habito_con_nombre_vacio_falla():
    """Un nombre vacío se rechaza con mensaje de error en español."""
    runner = CliRunner()
    with runner.isolated_filesystem():
        resultado = runner.invoke(cli, ["--db", "test.db", "crear-habito", "", "5"])
        assert resultado.exit_code != 0
        assert resultado.output.startswith("Error:")


def test_crear_habito_con_nombre_solo_espacios_falla():
    """Un nombre compuesto solo de espacios se rechaza."""
    runner = CliRunner()
    with runner.isolated_filesystem():
        resultado = runner.invoke(
            cli, ["--db", "test.db", "crear-habito", "   ", "5"]
        )
        assert resultado.exit_code != 0
        assert resultado.output.startswith("Error:")


def test_crear_habito_con_frecuencia_cero_falla():
    """Una frecuencia de 0 no es válida (debe ser > 0)."""
    runner = CliRunner()
    with runner.isolated_filesystem():
        resultado = runner.invoke(
            cli, ["--db", "test.db", "crear-habito", "Estudiar", "0"]
        )
        assert resultado.exit_code != 0
        assert resultado.output.startswith("Error:")


def test_crear_habito_con_frecuencia_negativa_falla():
    """Una frecuencia negativa no es válida. Se usa '--' para que
    click no interprete '-3' como una opción."""
    runner = CliRunner()
    with runner.isolated_filesystem():
        resultado = runner.invoke(
            cli, ["--db", "test.db", "crear-habito", "Estudiar", "--", "-3"]
        )
        assert resultado.exit_code != 0
        assert resultado.output.startswith("Error:")


def test_crear_habito_con_caracteres_especiales_en_nombre_no_lanza_error():
    """Cualquier carácter (excepto saltos de línea) es válido en el
    nombre, incluidos acentos, símbolos y emojis."""
    runner = CliRunner()
    with runner.isolated_filesystem():
        resultado = runner.invoke(
            cli, ["--db", "test.db", "crear-habito", "Estudiar (2025) 📚 #1", "5"]
        )
        assert resultado.exit_code == 0


def test_crear_habito_con_salto_de_linea_en_nombre_falla():
    """Un nombre que contiene un salto de línea (\\n) se rechaza,
    según el criterio explícito de RF-1."""
    runner = CliRunner()
    with runner.isolated_filesystem():
        resultado = runner.invoke(
            cli, ["--db", "test.db", "crear-habito", "Linea1\nLinea2", "5"]
        )
        assert resultado.exit_code != 0
        assert resultado.output.startswith("Error:")


def test_crear_habito_con_retorno_de_carro_en_nombre_falla():
    """Un nombre que contiene un retorno de carro (\\r) también se
    rechaza."""
    runner = CliRunner()
    with runner.isolated_filesystem():
        resultado = runner.invoke(
            cli, ["--db", "test.db", "crear-habito", "Linea1\rLinea2", "5"]
        )
        assert resultado.exit_code != 0
        assert resultado.output.startswith("Error:")


def test_marcar_habito_existente_sin_fecha_no_lanza_error():
    """El comando marcar acepta solo el nombre; por defecto usa hoy."""
    runner = CliRunner()
    with runner.isolated_filesystem():
        runner.invoke(cli, ["--db", "test.db", "crear-habito", "Estudiar", "5"])
        resultado = runner.invoke(cli, ["--db", "test.db", "marcar", "Estudiar"])
        assert resultado.exit_code == 0


def test_marcar_habito_existente_con_fecha_manana_no_lanza_error():
    """El comando marcar acepta --fecha mañana."""
    runner = CliRunner()
    with runner.isolated_filesystem():
        runner.invoke(cli, ["--db", "test.db", "crear-habito", "Estudiar", "5"])
        resultado = runner.invoke(
            cli, ["--db", "test.db", "marcar", "Estudiar", "--fecha", "mañana"]
        )
        assert resultado.exit_code == 0


def test_marcar_habito_inexistente_falla():
    """Marcar un hábito que no existe rechaza con código de error."""
    runner = CliRunner()
    with runner.isolated_filesystem():
        resultado = runner.invoke(cli, ["--db", "test.db", "marcar", "Fantasma"])
        assert resultado.exit_code != 0


def test_marcar_cumpliendo_frecuencia_registra_marca_y_muestra_racha():
    """Con frecuencia 1, marcar hoy una vez cumple la frecuencia:
    la racha evaluada es 1 y se muestra en el mensaje."""
    runner = CliRunner()
    with runner.isolated_filesystem():
        runner.invoke(cli, ["--db", "test.db", "crear-habito", "Estudiar", "1"])
        resultado = runner.invoke(cli, ["--db", "test.db", "marcar", "Estudiar"])

        assert resultado.exit_code == 0
        assert "Racha: 1" in resultado.output


def test_marcar_incumpliendo_frecuencia_muestra_racha_negativa():
    """Con frecuencia 2, marcar hoy una sola vez no cumple: la racha
    evaluada es -1 (racha_anterior 0 decrementada en 1)."""
    runner = CliRunner()
    with runner.isolated_filesystem():
        runner.invoke(cli, ["--db", "test.db", "crear-habito", "Estudiar", "2"])
        resultado = runner.invoke(cli, ["--db", "test.db", "marcar", "Estudiar"])

        assert resultado.exit_code == 0
        assert "Racha: -1" in resultado.output


def test_marcar_registra_la_marca_en_la_base_de_datos():
    """Marcar inserta efectivamente una fila en la tabla marcas."""
    runner = CliRunner()
    with runner.isolated_filesystem():
        runner.invoke(cli, ["--db", "test.db", "crear-habito", "Estudiar", "1"])
        runner.invoke(cli, ["--db", "test.db", "marcar", "Estudiar"])

        conexion = sqlite3.connect("test.db")
        total = conexion.execute("SELECT COUNT(*) FROM marcas").fetchone()[0]
        conexion.close()
        assert total == 1


def test_listar_muestra_encabezados_de_las_4_columnas():
    """El comando listar muestra una tabla con nombre, racha,
    frecuencia y estado."""
    runner = CliRunner()
    with runner.isolated_filesystem():
        runner.invoke(cli, ["--db", "test.db", "crear-habito", "Estudiar", "5"])
        resultado = runner.invoke(cli, ["--db", "test.db", "listar"])

        assert resultado.exit_code == 0
        salida = resultado.output.lower()
        assert "nombre" in salida
        assert "racha" in salida
        assert "frecuencia" in salida
        assert "estado" in salida


def test_listar_muestra_una_fila_por_habito():
    """El comando listar incluye el nombre y la frecuencia de cada
    hábito registrado."""
    runner = CliRunner()
    with runner.isolated_filesystem():
        runner.invoke(cli, ["--db", "test.db", "crear-habito", "Estudiar", "5"])
        runner.invoke(cli, ["--db", "test.db", "crear-habito", "Leer", "3"])
        resultado = runner.invoke(cli, ["--db", "test.db", "listar"])

        assert "Estudiar" in resultado.output
        assert "5" in resultado.output
        assert "Leer" in resultado.output
        assert "3" in resultado.output


def test_marcar_manana_no_afecta_racha_de_hoy_en_listar():
    """RF-2: una marca registrada para 'mañana' no cuenta en la
    evaluación de la racha de hoy al listar."""
    runner = CliRunner()
    with runner.isolated_filesystem():
        runner.invoke(cli, ["--db", "test.db", "crear-habito", "Estudiar", "1"])
        runner.invoke(
            cli, ["--db", "test.db", "marcar", "Estudiar", "--fecha", "mañana"]
        )

        resultado = runner.invoke(cli, ["--db", "test.db", "listar"])
        linea = [l for l in resultado.output.splitlines() if "Estudiar" in l][0]
        # Sin marcas de hoy, la racha de hoy sigue siendo -1 (incumplida).
        assert linea.strip().split()[1] == "-1"


def test_listar_muestra_racha_recalculada_tras_marcar():
    """La racha mostrada en listar refleja las marcas del día, no un
    valor almacenado estático: se recalcula en cada llamada."""
    runner = CliRunner()
    with runner.isolated_filesystem():
        runner.invoke(cli, ["--db", "test.db", "crear-habito", "Estudiar", "1"])

        antes = runner.invoke(cli, ["--db", "test.db", "listar"])
        assert "-1" in antes.output

        runner.invoke(cli, ["--db", "test.db", "marcar", "Estudiar"])

        despues = runner.invoke(cli, ["--db", "test.db", "listar"])
        lineas = [l for l in despues.output.splitlines() if "Estudiar" in l]
        assert len(lineas) == 1
        assert " 1 " in lineas[0] or lineas[0].strip().split()[1] == "1"


def test_listar_habito_recien_creado_sin_marcar_se_muestra_activo():
    """RF-3: un hábito creado hoy y sin marcar aún es 'activo'
    (es_nuevo), no 'roto', aunque su racha sea 0 o negativa."""
    runner = CliRunner()
    with runner.isolated_filesystem():
        runner.invoke(cli, ["--db", "test.db", "crear-habito", "Estudiar", "5"])
        resultado = runner.invoke(cli, ["--db", "test.db", "listar"])

        linea = [l for l in resultado.output.splitlines() if "Estudiar" in l][0]
        assert "activo" in linea.lower()
        assert "roto" not in linea.lower()


def test_marcar_habito_recien_creado_incumpliendo_frecuencia_muestra_activo():
    """RF-3: al marcar (aunque no cumpla la frecuencia) un hábito
    creado hoy, el estado reportado sigue siendo 'activo' por ser
    nuevo, pese a tener racha negativa."""
    runner = CliRunner()
    with runner.isolated_filesystem():
        runner.invoke(cli, ["--db", "test.db", "crear-habito", "Estudiar", "5"])
        resultado = runner.invoke(cli, ["--db", "test.db", "marcar", "Estudiar"])

        assert "Racha: -1" in resultado.output
        assert "Estado: activo" in resultado.output


def test_listar_sin_habitos_muestra_mensaje_exacto():
    """Sin hábitos registrados, listar muestra el mensaje amigable
    exacto definido en la spec (RF-4)."""
    runner = CliRunner()
    with runner.isolated_filesystem():
        resultado = runner.invoke(cli, ["--db", "test.db", "listar"])

        assert resultado.exit_code == 0
        assert (
            "No hay hábitos registrados. Crea uno con `crear-habito`."
            in resultado.output
        )


def test_crear_habito_duplicado_mensaje_empieza_con_error_y_resto_en_espanol():
    """El mensaje de error usa el prefijo 'Error:' seguido de texto
    en español (sin palabras en inglés prohibidas)."""
    runner = CliRunner()
    with runner.isolated_filesystem():
        runner.invoke(cli, ["--db", "test.db", "crear-habito", "Estudiar", "5"])
        resultado = runner.invoke(
            cli, ["--db", "test.db", "crear-habito", "Estudiar", "3"]
        )
        assert resultado.output.startswith("Error:")
        salida = resultado.output.lower()
        for palabra in PALABRAS_PROHIBIDAS:
            assert palabra not in salida


def test_marcar_habito_inexistente_mensaje_en_espanol():
    """El mensaje de error al marcar un hábito inexistente está en
    español y usa el prefijo 'Error:'."""
    runner = CliRunner()
    with runner.isolated_filesystem():
        resultado = runner.invoke(cli, ["--db", "test.db", "marcar", "Fantasma"])
        assert resultado.output.startswith("Error:")
        salida = resultado.output.lower()
        for palabra in PALABRAS_PROHIBIDAS:
            assert palabra not in salida


@pytest.mark.parametrize(
    "argumentos",
    [
        ["--db", "test.db", "crear-habito", "Estudiar", "5"],
        ["--db", "test.db", "marcar", "Fantasma"],
        ["--db", "test.db", "listar"],
    ],
)
def test_ningun_mensaje_del_cli_contiene_palabras_en_ingles_prohibidas(argumentos):
    """Ningún mensaje emitido por los tres comandos contiene palabras
    en inglés de la lista prohibida."""
    runner = CliRunner()
    with runner.isolated_filesystem():
        resultado = runner.invoke(cli, argumentos)
        salida = resultado.output.lower()
        for palabra in PALABRAS_PROHIBIDAS:
            assert palabra not in salida


def _backdatear_habito(db_path, nombre, dias_atras):
    """Helper de test E2E: retrocede la fecha_creacion de un hábito
    ya creado (simula que fue creado hace N días)."""
    fecha_pasada = (
        datetime.now().astimezone() - timedelta(days=dias_atras)
    ).isoformat()
    conexion = sqlite3.connect(db_path)
    conexion.execute(
        "UPDATE habitos SET fecha_creacion = ? WHERE nombre = ?",
        (fecha_pasada, nombre),
    )
    conexion.commit()
    conexion.close()


def _insertar_marca_directa(db_path, nombre, dias_atras):
    """Helper de test E2E: inserta una marca en una fecha pasada
    (bypassa la restricción hoy/mañana de 'marcar', para simular
    días históricos ya cerrados)."""
    fecha = (date.today() - timedelta(days=dias_atras)).isoformat()
    conexion = sqlite3.connect(db_path)
    habito_id = conexion.execute(
        "SELECT id FROM habitos WHERE nombre = ?", (nombre,)
    ).fetchone()[0]
    conexion.execute(
        "INSERT INTO marcas (habito_id, fecha) VALUES (?, ?)", (habito_id, fecha)
    )
    conexion.commit()
    conexion.close()


def test_e2e_flujo_completo_crear_marcar_listar_a_traves_de_3_dias():
    """Test E2E (RF-1, RF-2, RF-3, RF-4): crea un hábito, simula su
    historial a lo largo de 3 días (creación + ayer + hoy) y verifica
    que 'listar' reporta racha y estado acumulados correctamente tras
    marcar hoy con el comando real 'marcar'.

    Guión (frecuencia = 1 vez por día):
    - Día -2 (creación): 1 marca -> cumple -> racha 0 -> 1
    - Día -1 (ayer):     0 marcas -> incumple -> racha 1 -> 0
    - Día 0 (hoy):       se marca vía CLI -> cumple -> racha 0 -> 1
    Racha final esperada: 1. Estado: activo.
    """
    runner = CliRunner()
    with runner.isolated_filesystem():
        db = "test.db"

        # RF-1: crear hábito.
        resultado_crear = runner.invoke(
            cli, ["--db", db, "crear-habito", "Estudiar", "1"]
        )
        assert resultado_crear.exit_code == 0

        # Simula que el hábito fue creado hace 2 días, con su marca
        # de ese día (cumple) y sin marca el día -1 (incumple).
        _backdatear_habito(db, "Estudiar", dias_atras=2)
        _insertar_marca_directa(db, "Estudiar", dias_atras=2)
        # (día -1 se deja sin marcas a propósito)

        # RF-2: marcar hoy a través del comando real de la CLI.
        resultado_marcar = runner.invoke(cli, ["--db", db, "marcar", "Estudiar"])
        assert resultado_marcar.exit_code == 0
        assert "Racha: 1" in resultado_marcar.output
        assert "Estado: activo" in resultado_marcar.output

        # RF-2: marcar también "mañana" no debe alterar la racha de hoy.
        runner.invoke(cli, ["--db", db, "marcar", "Estudiar", "--fecha", "mañana"])

        # RF-4: listar refleja la racha y el estado acumulados.
        resultado_listar = runner.invoke(cli, ["--db", db, "listar"])
        assert resultado_listar.exit_code == 0
        linea = [
            l for l in resultado_listar.output.splitlines() if "Estudiar" in l
        ][0]
        columnas = linea.split()
        assert columnas[0] == "Estudiar"
        assert columnas[1] == "1"  # racha
        assert columnas[2] == "1"  # frecuencia
        assert columnas[3] == "activo"  # estado
