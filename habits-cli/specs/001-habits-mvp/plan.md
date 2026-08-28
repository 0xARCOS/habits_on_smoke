# Plan — Hábitos MVP

## Decisiones arquitectónicas

### 1. Separación lógica: Dominio vs CLI

**Principio:** La lógica de negocio (cálculo de rachas, evaluación de estados) es **pura** y NO conoce la CLI.

**Estructura de módulos:**

- **`core.py`** (dominio puro)
  - Funciones puras sin side effects: evaluación de racha, cálculo de estado, validaciones.
  - Entrada: datos escalares (frecuencia, marcas de un día, es_nuevo).
  - Salida: racha nueva, estado nuevo.
  - Cero conocimiento de `click`, BD, o interfaz.

- **`storage.py`** (persistencia)
  - Interfaz única para leer/escribir en SQLite.
  - Funciones: crear hábito, registrar marca, listar hábitos, obtener marcas de un día.
  - Maneja zona horaria local: convierte fechas a strings ISO (UTC offset), almacena como strings.
  - NO calcula rachas (eso es responsabilidad de `core`).

- **`cli.py`** (interfaz)
  - Comandos `click`: `crear-habito`, `marcar`, `listar`.
  - Orquesta: obtiene datos de storage → los pasa a `core` → guarda resultados.
  - Todos los mensajes al usuario en español.
  - Maneja argumentos, validaciones de entrada, formatos de salida.

### 2. Flujo de datos

**Crear hábito:**
```
Usuario → CLI (click) → storage.crear_habito() → BD
         ← CLI (click) ← Confirmación
```

**Marcar hábito:**
```
Usuario → CLI (click) → storage.registrar_marca() → BD
         ← CLI (click) ← Confirmación
```

**Listar hábitos (crítico para evaluación):**
```
Usuario → CLI (click) 
       → storage.obtener_todos_habitos() 
       → Para cada hábito:
           - storage.obtener_marcas_hoy() 
           - core.evaluar_racha(frecuencia, marcas_hoy, racha_anterior, es_nuevo)
           - core.calcular_estado(racha_nueva, es_nuevo)
       → Mostrar tabla
```

**Evaluación al cierre del día:**
- No hay "evaluación automática" en MVP. La racha se recalcula **cada vez que se lista** (evaluación lazy).
- Alternativa futura: daemon que evalúe a medianoche local.

### 3. Persistencia: Schema SQLite

**Tabla `habitos`:**
```
id              INTEGER PRIMARY KEY
nombre          TEXT UNIQUE NOT NULL
frecuencia_esperada INTEGER NOT NULL (> 0)
fecha_creacion  TEXT NOT NULL (ISO 8601, ej: "2025-08-28T14:30:00-05:00")
```

**Tabla `marcas`:**
```
id              INTEGER PRIMARY KEY
habito_id       INTEGER NOT NULL (FK → habitos.id)
fecha           TEXT NOT NULL (ISO 8601, ej: "2025-08-28")
```

**Nota sobre zona horaria:**
- `fecha_creacion` en `habitos`: almacena timestamp con offset (ej: `2025-08-28T14:30:00-05:00`).
- `fecha` en `marcas`: almacena solo fecha local en formato ISO (ej: `2025-08-28`).
- Permite recalcular "es hoy" y "es nuevo" basado en zona horaria local del usuario.

### 4. Cálculo de racha (lógica pura en `core.py`)

**Inputs:**
- `frecuencia_esperada`: int (ej: 5)
- `marcas_hoy`: list de fechas/timestamps registrados hoy
- `racha_anterior`: int (puede ser negativa)
- `es_nuevo`: bool (¿se creó hoy?)

**Lógica:**
```
marcas_hoy_count = len(marcas_hoy)

SI marcas_hoy_count == frecuencia_esperada:
    racha_nueva = racha_anterior + 1

SINO SI marcas_hoy_count < frecuencia_esperada:
    racha_nueva = racha_anterior - 1

SINO (marcas_hoy_count > frecuencia_esperada):
    racha_nueva = racha_anterior + 1  # Permitir "sobrepasar" la frecuencia

RETORNA racha_nueva
```

**Cálculo de estado:**
```
SI (racha_nueva > 0) O es_nuevo:
    estado = "activo"
SINO:
    estado = "roto"

RETORNA estado
```

### 5. Determinación de "es_nuevo"

**En `storage.py`:**
- Cuando se obtiene un hábito, comparar `fecha_creacion` con "hoy" en zona local.
- `es_nuevo = (fecha_creacion_dia == hoy_dia)`

**Implicación:**
- Hábito creado hoy a las 23:00 → es_nuevo = true (hasta medianoche).
- Hábito creado ayer a las 23:00 → es_nuevo = false (desde hoy medianoche).

### 6. Manejo de zona horaria

**Almacenamiento:**
- `fecha_creacion` incluye offset UTC (ej: `-05:00`).
- `fecha` en marcas usa fecha local (sin offset en el valor, solo para referencia).

**Recálculo por cambio de zona:**
- Si usuario cambia zona: releer `fecha_creacion` con nueva zona.
- Determinar si "es_nuevo" y "cuáles marcas pertenecen a qué día" con nueva zona.
- Re-evaluar rachas para todos los hábitos.

**En MVP:**
- No hay lógica de "detectar cambio de zona automático".
- Implementación: user debe ejecutar `listar` nuevamente; el sistema asume zona actual.
- Nota para futuro: agregar comando `recalcular-zona` si es necesario.

### 7. Validaciones

**En CLI (`cli.py`):**
- Nombre no vacío, no solo espacios.
- Frecuencia > 0 y es número entero.
- Hábito existe (al marcar).

**En Storage (`storage.py`):**
- Nombre único (error UNIQUE constraint).

**En Core (`core.py`):**
- Cero validaciones. Solo recibe datos válidos.

### 8. Testing strategy

**Estructura de tests:**

- **`tests/test_core.py`:**
  - Prueba `evaluar_racha()` con combinaciones: frecuencia 1-10, racha_anterior -5 a +10, marcas_hoy 0-15, es_nuevo true/false.
  - Prueba `calcular_estado()` con todos los casos.
  - Casos límite: racha negativa, frecuencia muy alta, hábito nuevo con 0 marcas.

- **`tests/test_storage.py`:**
  - BD en memoria (SQLite `:memory:`).
  - Crear hábito, obtener, listar.
  - Registrar marca (hoy, mañana). Rechaza días pasados.
  - Obtener marcas de un día.
  - Validar nombre único.

- **`tests/test_cli.py`:**
  - Mock de storage.
  - Testar sintaxis de comandos.
  - Mensajes de error en español (búsqueda de patrones).

**Cobertura mínima: 80%**

### 9. Decisiones sobre features fuera del MVP

- No hay reseteo manual de rachas.
- No hay edición de hábitos (nombre, frecuencia).
- No hay eliminación de hábitos.
- No hay historial o gráficos.
- No hay notificaciones.
- Evaluación es **lazy** (al listar), no automática a medianoche.

### 10. Dependencias externas

- **Python stdlib:**
  - `sqlite3`: Persistencia.
  - `datetime`: Manejo de zonas horarias (`zoneinfo` en Python 3.9+, fallback a `datetime.timezone`).
  - `json`: Serialización (si es necesario).

- **Externos permitidos:**
  - `click`: CLI.

- **No permitidos:**
  - ORM (SQLAlchemy, etc.).
  - Date libraries (pytz, pendulum, etc.). Solo stdlib.

---

## Orden de implementación

1. **Fase 1: Dominio puro**
   - Implementar `core.py` con funciones de evaluación y cálculo.
   - 100% coverage en `test_core.py`.

2. **Fase 2: Persistencia**
   - Crear schema SQLite.
   - Implementar `storage.py`.
   - Coverage en `test_storage.py`.

3. **Fase 3: CLI**
   - Implementar `cli.py` con tres comandos.
   - Orquestación de storage + core.
   - Mensajes en español.
   - Coverage en `test_cli.py`.

4. **Fase 4: Integración**
   - E2E manual.
   - Revisión de cobertura total (≥ 80%).

---

## Notas importantes

- **Cada cambio parte de un test que falla** (TDD). Implementar test primero.
- **Zona horaria:** Usar `datetime.now(datetime.timezone.utc).astimezone()` para obtener hora local con offset.
- **Estado es calculado, no almacenado.** Evita inconsistencias.
- **Racha puede ser negativa.** No hay "mínimo 0".
- **Evaluación lazy:** No hay cron/daemon. Racha se recalcula al listar.
