# Tasks — Hábitos MVP

## Fase 1: Dominio puro (core.py)

### T1: Función evaluar_racha — caso básico (cumple frecuencia)
- [x] Implementar `evaluar_racha(frecuencia, marcas_hoy, racha_anterior, es_nuevo)` que retorna racha incrementada en 1 si `len(marcas_hoy) == frecuencia`.
- **RF:** RF-3
- **Hecho cuando:** Test pasa: `evaluar_racha(5, ["m1","m2","m3","m4","m5"], 3, False) == 4`

### T2: Función evaluar_racha — caso incumple (decrementada)
- [x] Extender `evaluar_racha()` para decrementar racha en 1 si `len(marcas_hoy) < frecuencia`.
- **RF:** RF-3
- **Hecho cuando:** Test pasa: `evaluar_racha(5, ["m1","m2"], 3, False) == 2` y `evaluar_racha(5, [], 0, False) == -1`

### T3: Función evaluar_racha — caso sobrecumple
- [x] Extender `evaluar_racha()` para incrementar racha en 1 si `len(marcas_hoy) > frecuencia`.
- **RF:** RF-3
- **Hecho cuando:** Test pasa: `evaluar_racha(5, ["m1","m2","m3","m4","m5","m6"], 0, False) == 1`

### T4: Función calcular_estado — criterio "activo"
- [x] Implementar `calcular_estado(racha, es_nuevo)` que retorna "activo" si `racha > 0` O `es_nuevo == True`.
- **RF:** RF-3, RF-4
- **Hecho cuando:** Tests pasan: `calcular_estado(1, False) == "activo"`, `calcular_estado(0, True) == "activo"`, `calcular_estado(-1, False) == "roto"`

### T5: Tests core.py — 15 casos de evaluación
- [x] Agregar tests parametrizados: frecuencias 1-7, rachas -2 a +5, marcas 0-10, es_nuevo true/false.
- **RF:** RF-3 (cobertura)
- **Hecho cuando:** `pytest tests/test_core.py -v` pasa todos; cobertura de core.py ≥ 95%

---

## Fase 2: Persistencia (storage.py)

### T6: Schema SQLite — crear tablas
- [x] Crear schema: tabla `habitos` (id, nombre UNIQUE, frecuencia_esperada, fecha_creacion) y tabla `marcas` (id, habito_id FK, fecha).
- **RF:** RF-1, RF-2 (persistencia)
- **Hecho cuando:** Script ejecutado, BD en memoria contiene dos tablas con columnas correctas

### T7: Función crear_habito
- [x] Implementar `crear_habito(nombre: str, frecuencia: int)` → retorna `(habito_id, fecha_creacion)` o lanza excepción si nombre existe.
- **RF:** RF-1
- **Hecho cuando:** Test pasa: `crear_habito("Estudiar", 5)` retorna ID y fecha; segundo call con mismo nombre lanza `ValueError`

### T8: Función registrar_marca — hoy
- [x] Implementar `registrar_marca(habito_id: int, fecha: str = "hoy")` → inserta marca con fecha local ISO.
- **RF:** RF-2
- **Hecho cuando:** Test pasa: marca insertada, `obtener_marcas_hoy(habito_id, "2025-08-28")` retorna ≥ 1 marca

### T9: Función registrar_marca — mañana
- [x] Extender `registrar_marca()` para aceptar `fecha = "mañana"` (fecha_local + 1 día).
- **RF:** RF-2
- **Hecho cuando:** Test pasa: marca insertada con fecha = tomorrow; error si intenta fecha < hoy

### T10: Función obtener_todos_habitos
- [x] Implementar `obtener_todos_habitos()` → retorna lista de tuplas (id, nombre, frecuencia, fecha_creacion).
- **RF:** RF-4
- **Hecho cuando:** Test pasa: retorna todos los hábitos en orden fecha_creacion ASC

### T11: Función obtener_marcas_hoy
- [x] Implementar `obtener_marcas_hoy(habito_id: int, fecha: str)` → retorna lista de fechas de marcas para ese día.
- **RF:** RF-3 (evaluación)
- **Hecho cuando:** Test pasa: registra 3 marcas hoy, retorna 3 elementos

### T12: Tests storage.py — 10 casos de persistencia
- [x] Tests: crear hábito, marcar (hoy/mañana), rechazar días pasados, nombre duplicado, obtener hábitos.
- **RF:** RF-1, RF-2 (cobertura)
- **Hecho cuando:** `pytest tests/test_storage.py -v` pasa todos; cobertura storage.py ≥ 90%

---

## Fase 3: CLI (cli.py)

### T13: Comando crear-habito — argumentos y parsing
- [x] Implementar comando `crear-habito <nombre> <frecuencia>` con decorador click; parsea y valida inputs.
- **RF:** RF-1
- **Hecho cuando:** `python -m habits crear-habito "Test" 5` no lanza error; rechaza `crear-habito "Test"` (falta frecuencia)

### T14: Comando crear-habito — llamada a storage
- [x] Orquestar: CLI → `storage.crear_habito()` → mensajes en español.
- **RF:** RF-1
- **Hecho cuando:** Ejecuta comando, BD tiene hábito guardado, mensajes contienen solo español (sin "Error", solo "Error" es en inglés → cambiar a "Error" o mensaje español)

### T15: Comando marcar — argumentos y parsing
- [x] Implementar comando `marcar <nombre> [--fecha hoy|mañana]` (defecto: hoy).
- **RF:** RF-2
- **Hecho cuando:** `python -m habits marcar "Test"` funciona; `marcar "Test" --fecha mañana` funciona; rechaza hábito que no existe

### T16: Comando marcar — integración con storage y core
- [x] Orquestar: CLI → `storage.registrar_marca()` + `storage.obtener_marcas_hoy()` → `core.evaluar_racha()` + `core.calcular_estado()` → mensajes.
- **RF:** RF-2, RF-3
- **Hecho cuando:** Marca registrada, racha actualizada, mensaje confirma "Racha: 5" (ejemplo)

### T17: Comando listar — tabla básica
- [x] Implementar comando `listar` que obtiene todos los hábitos y muestra tabla: nombre | racha | frecuencia | estado.
- **RF:** RF-4
- **Hecho cuando:** Ejecuta `listar`, muestra tabla formateada en terminal con 4 columnas

### T18: Comando listar — evaluación lazy de rachas
- [x] Para cada hábito en listar, calcular racha actual usando storage + core (reevalúa al listar).
- **RF:** RF-3, RF-4
- **Hecho cuando:** Marca, luego lista, racha mostrada es correcta (no de BD, sino recalculada)

### T19: Comando listar — mensaje si sin hábitos
- [x] Si no hay hábitos, mostrar: "No hay hábitos registrados. Crea uno con `crear-habito`."
- **RF:** RF-4
- **Hecho cuando:** Ejecuta `listar` sin hábitos, muestra mensaje exacto en español

### T20: Tests CLI — validación de mensajes en español
- [x] Tests que verifican: crear error → mensaje "Error: ..." en español; no contiene "Error", "Traceback" (inglés).
- **RF:** RF-1, RF-2, RF-4 (idioma)
- **Hecho cuando:** `pytest tests/test_cli.py -v` pasa; búsqueda de palabras clave en inglés no encuentra en mensajes

### T21: Manejo de zona horaria — fecha_creacion con offset
- [x] Almacenar `fecha_creacion` con offset UTC (ej: `2025-08-28T14:30:00-05:00`). Función helper en storage.
- **RF:** RF-1, RF-3
- **Hecho cuando:** Hábito creado, BD contiene timestamp con offset; `es_nuevo()` retorna true si mismo día calendario

---

## Fase 4: Integración y finales

### T22: Función es_nuevo en storage
- [x] Implementar `es_nuevo(habito_id: int, zona_horaria: tzinfo = None) → bool`. Retorna true si hábito creado hoy en zona local.
  - Implementada como `es_nuevo(fecha_creacion: str) → bool` (T21) para mantener la función sin acceso a BD; ya integrada en `marcar_comando` y `listar_comando`.
- **RF:** RF-3
- **Hecho cuando:** Test pasa: hábito creado hoy → true; mismo hábito mañana → false (después de medianoche simulada)

### T23: Recálculo de rachas al listar (completo)
- [x] Función `calcular_racha_actual(habito_id) → int` que obtiene racha almacenada (si la hay) y la recalcula según hoy.
  - No hay racha almacenada (por diseño, ver plan.md): recorre día por día desde `fecha_creacion` hasta hoy aplicando `core.evaluar_racha`. Integrada en `marcar_comando` y `listar_comando`, reemplazando la evaluación de un solo día.
- **RF:** RF-3
- **Hecho cuando:** Marca lunes, lista martes, racha recalculada correctamente (decrementada si no marca martes)

### T24: Tests E2E — flujo completo
- [x] Test E2E: crear hábito → marcar (hoy, mañana) → listar → verificar estado y racha.
- **RF:** RF-1, RF-2, RF-3, RF-4
- **Hecho cuando:** Test pasa; simula 3 días, verifica racha incrementa/decrece según marcas

### T25: Cobertura mínima 80%
- [x] Ejecutar `pytest --cov=habits --cov-report=term-missing`, revisar cobertura ≥ 80%.
  - Resultado: `TOTAL 118 0 100%`.
- **RF:** (cobertura)
- **Hecho cuando:** Comando retorna "TOTAL ... 80%" (mínimo)

### T26: Revisión manual — mensajes en español
- [x] Revisar archivo `cli.py`: todos los print/click.echo contienen solo español. Docstrings en español.
  - Checklist: ✓ 8/8 click.echo en español · ✓ docstrings en español · ✓ 0 coincidencias de Warning/Success/Cannot/Unable/Failed/Invalid/Not found/Traceback/Exception.
- **RF:** RF-1, RF-2, RF-4 (idioma)
- **Hecho cuando:** PR checklist: ✓ Sin "Error", "Warning", "Success" (en inglés); todos en español

### T27: Documentación — README mínimo
- [x] Escribir README: cómo instalar, tres comandos, ejemplo de uso.
  - Se completó `habits/__main__.py` (estaba vacío; `python -m habits` no funcionaba) para que los ejemplos del README sean reales y verificados a mano.
- **RF:** (documentación)
- **Hecho cuando:** README legible, contiene ejemplo de `crear-habito`, `marcar`, `listar`

### T28: Validación contra constitution.md
- [x] Revisar: (1) Stack mínimo (click + sqlite3), (2) Lógica separada, (3) Tests TDD, (4) Schema inspectable, (5) Todo en español.
  - ✓ x 6 (se incluyó también el principio "Spec viva"). Ver detalle en la conversación.
- **RF:** (constitution)
- **Hecho cuando:** Checklist completada: ✓ x 5

---

## Resumen de dependencias

```
T1 → T2 → T3 → T4 → T5 (Fase 1 completa)
                      ↓
                    T6 → T7 → T8 → T9 → T10 → T11 → T12 (Fase 2 completa)
                                                          ↓
                T13 → T14 → T15 → T16 → T17 → T18 → T19 → T20 → T21 (Fase 3 completa)
                                                                      ↓
                                T22 → T23 → T24 → T25 → T26 → T27 → T28 (Fase 4 completa)
```

**Duración estimada:** 28 tareas × 20 min = ~560 min (~9-10 horas de desarrollo + tests).
