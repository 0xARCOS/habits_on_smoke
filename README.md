# habits_on_smoke

Práctica de desarrollo guiado por especificaciones (*spec-driven development*): una CLI en Python para registrar hábitos de estudio y calcular rachas, construida a partir de una constitución, una spec, un plan y una lista de tareas.

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![Pytest](https://img.shields.io/badge/Pytest-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white)

## Descripción

El repositorio contiene dos cosas:

- **`habits-cli/`**: la aplicación. Permite crear hábitos con una frecuencia esperada, marcarlos como cumplidos y listar la racha y el estado (`activo` o `roto`) de cada uno. Los datos se guardan en un archivo SQLite local.
- **`samples/`**: plantillas del proceso de trabajo (por ejemplo, una plantilla de `AGENTS.md`).

El flujo seguido fue: principios del proyecto en `docs/constitution.md` → especificación funcional en `specs/001-habits-mvp/spec.md` → plan técnico (`plan.md`) → tareas (`tasks.md`) → implementación con tests primero.

## Características

- Comandos `crear-habito`, `marcar` y `listar`, con todos los mensajes en español.
- Marcas para hoy o mañana (`--fecha mañana`); no se permiten días pasados y se puede marcar varias veces el mismo día.
- La racha no se guarda: se recalcula día a día desde la fecha de creación a partir del historial de marcas. Si un día se cumple la frecuencia, la racha sube 1; si no, baja 1 (puede ser negativa).
- Un hábito creado hoy aparece como `activo` aunque su racha sea 0.
- Base de datos configurable con `--db` (por defecto `habits.db` en el directorio actual).
- Dominio (`core.py`) separado de la persistencia (`storage.py`) y de la CLI (`cli.py`).

## Tecnologías

Python 3.9+, [click](https://click.palletsprojects.com/) para la CLI, `sqlite3` de la biblioteca estándar y pytest + pytest-cov para los tests (objetivo de cobertura: 80 %).

## Estructura

```
.
├── habits-cli/
│   ├── docs/constitution.md      # Principios del proyecto
│   ├── specs/001-habits-mvp/     # spec.md, plan.md, tasks.md
│   ├── habits/
│   │   ├── __main__.py           # Entrada para `python -m habits`
│   │   ├── cli.py                # Comandos click
│   │   ├── core.py               # Lógica de rachas y estado
│   │   └── storage.py            # Esquema y acceso a SQLite
│   ├── tests/                    # Tests de cli, core y storage
│   └── README.md                 # Manual detallado de la CLI
└── samples/                      # Plantillas del proceso
```

## Instalación y uso

```bash
cd habits-cli
python3 -m venv .venv
.venv/bin/pip install click

.venv/bin/python -m habits crear-habito "Estudiar matemáticas" 1
.venv/bin/python -m habits marcar "Estudiar matemáticas"
.venv/bin/python -m habits listar
```

Más ejemplos y la salida de cada comando en [`habits-cli/README.md`](habits-cli/README.md).

## Tests

```bash
cd habits-cli
.venv/bin/pip install pytest pytest-cov
.venv/bin/python -m pytest --cov=habits --cov-report=term-missing
```

## Autor

Ariel Arcos — [@0xARCOS](https://github.com/0xARCOS)
