# habits-cli

CLI en Python para registrar hábitos de estudio y calcular rachas de días
consecutivos.

## Instalación

Requiere Python 3.9+ y `click`.

```bash
python3 -m venv .venv
.venv/bin/pip install click
```

## Comandos

### `crear-habito` — crear un hábito

```bash
python -m habits crear-habito "Estudiar matemáticas" 1
```

```
Hábito 'Estudiar matemáticas' creado con frecuencia 1 veces por semana.
```

El primer argumento es el nombre (obligatorio, no puede estar vacío) y el
segundo es la frecuencia esperada: cuántas veces por día debe marcarse el
hábito para mantener la racha (entero mayor que cero).

### `marcar` — registrar que se cumplió hoy

```bash
python -m habits marcar "Estudiar matemáticas"
```

```
Marca registrada para 'Estudiar matemáticas'. Racha: 1. Estado: activo.
```

Por defecto marca el día de hoy. También se puede marcar para mañana:

```bash
python -m habits marcar "Estudiar matemáticas" --fecha mañana
```

Se permite marcar un mismo hábito varias veces en un día (útil para hábitos
como "tomar agua"). No se puede marcar para días pasados.

### `listar` — ver todos los hábitos

```bash
python -m habits listar
```

```
Nombre                Racha Frecuencia Estado
Estudiar matemáticas      1          1 activo
```

Muestra nombre, racha actual, frecuencia esperada y estado (`activo` o
`roto`) de cada hábito, recalculado en el momento de listar.

## Base de datos

Los datos se guardan en un archivo SQLite local (`habits.db` por defecto,
en el directorio actual). Se puede indicar otra ruta con `--db`:

```bash
python -m habits --db mis_habitos.db listar
```

El archivo es inspeccionable directamente con cualquier cliente SQLite.

## Desarrollo

```bash
.venv/bin/pip install pytest pytest-cov
.venv/bin/python -m pytest --cov=habits --cov-report=term-missing
```

Ver `docs/constitution.md` para los principios del proyecto y
`specs/001-habits-mvp/` para la especificación completa.
