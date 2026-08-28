# Spec — Hábitos MVP

## Contexto y objetivo

**habits-cli** es una herramienta de línea de comandos para registrar hábitos de estudio y calcular rachas de días consecutivos. El MVP cubre la creación de hábitos, el registro diario de cumplimiento y la visualización del progreso actual.

**Objetivo:** Permitir que un usuario registre sus hábitos de forma simple y vea de un vistazo cuáles mantiene activos y cuáles ha dejado caer.

---

## Usuarios

- **Estudiante junior:** Persona que quiere rastrear hábitos de estudio (ej: "Estudiar matemáticas 5 veces por semana") sin complejidad innecesaria.
- **Desarrollador junior (mantenedor):** Quien debe entender y mantener el código en español con estructura clara.

---

## Historias de usuario

### HU-1: Crear un nuevo hábito
**Como** usuario, **quiero** crear un hábito dándole un nombre y una frecuencia esperada, **para que** pueda comenzar a registrar mi progreso.

### HU-2: Marcar un hábito como completado
**Como** usuario, **quiero** marcar un hábito como hecho (una o varias veces en el mismo día), **para que** se registre mi cumplimiento.

### HU-3: Visualizar mis hábitos y rachas
**Como** usuario, **quiero** listar todos mis hábitos con su racha actual, frecuencia esperada y estado, **para que** vea de un vistazo cuáles están activos y cuáles están rotos.

---

## Requisitos funcionales

### RF-1: Crear un hábito
**Dado** que el usuario ejecuta el comando de creación,  
**Cuando** proporciona un nombre y una frecuencia esperada (número de veces por semana),  
**Entonces** el hábito se crea con racha inicial en 0, marcado como "nuevo" (solo para este día calendario), y se guarda en la BD.

**Criterios de aceptación:**
- El nombre es obligatorio, no puede estar vacío, y puede contener cualquier carácter excepto saltos de línea.
- La frecuencia esperada es un número entero > 0. Sin límite máximo.
- Si el nombre ya existe, rechazar con mensaje de error.
- El hábito se almacena con: `id, nombre (único), frecuencia_esperada, fecha_creacion`.
- El hábito se marca como "nuevo" desde su creación hasta las 23:59:59 de ese día calendario en zona horaria local.

### RF-2: Registrar cumplimiento diario
**Dado** que existe un hábito,  
**Cuando** el usuario marca el hábito como hecho (con fecha implícita: hoy o mañana),  
**Entonces** se registra una marca con la fecha en zona horaria local del usuario.

**Criterios de aceptación:**
- Se permite marcar el mismo hábito múltiples veces en un mismo día.
- Se puede marcar un hábito para hoy o mañana (máximo +1 día en zona local).
- No se puede marcar un hábito para días pasados.
- Si el hábito no existe, rechazar con mensaje de error.
- Cada marca se almacena con: `habito_id, fecha (en zona local)`.
- Las marcas registradas "para mañana" se cuentan en la evaluación de racha de mañana, no de hoy.

### RF-3: Evaluar rachas automáticamente
**Dado** que llega la medianoche local (00:00) en la zona horaria del usuario,  
**Cuando** el sistema evalúa si cumplió la frecuencia esperada para ese día,  
**Entonces** actualiza la racha según el criterio estricto y calcula el estado.

**Criterios de aceptación:**
- **Criterio estricto:** Si el total de marcas para ese día = frecuencia esperada, la racha incrementa en 1. Si < frecuencia esperada, la racha se reinicia a 0 o decrece en 1 (racha puede ser negativa).
- **Estado calculado:** Se deriva automáticamente:
  - "activo" = (racha > 0) O (hábito fue creado hoy).
  - "roto" = (racha ≤ 0) Y (hábito NO fue creado hoy).
- **Zona horaria:** La evaluación ocurre a las 00:00 en la zona horaria local del usuario.
- **Cambio de zona:** Si el usuario cambia de zona horaria, todos los "días" históricos se recalculan según la nueva zona.
- **Racha negativa:** Se permite. Una penalización por incumplimiento es racha actual - 1 (puede ser -1, -2, etc.).

### RF-4: Listar hábitos con información actual
**Dado** que existen hábitos registrados (o no),  
**Cuando** el usuario lista los hábitos,  
**Entonces** muestra: nombre, racha actual, frecuencia esperada y estado (calculado según RF-3).

**Criterios de aceptación:**
- El listado muestra todos los hábitos ordenados por fecha de creación (más antiguos primero).
- Si no hay hábitos, muestra: "No hay hábitos registrados. Crea uno con `crear-habito`."
- Por cada hábito: nombre | racha | frecuencia | estado (activo/roto).
- El estado se calcula dinámicamente en el momento del listado según RF-3.
- El formato es legible en terminal (tabla o lista).

---

## Requisitos no funcionales

- **Idioma:** Todo código, mensajes CLI y documentación en español. Validación: revisión manual en PR.
- **Persistencia:** Datos guardados en SQLite local. Schema mínimo:
  - Tabla `habitos`: `id (PK), nombre (UNIQUE), frecuencia_esperada, fecha_creacion`.
  - Tabla `marcas`: `id (PK), habito_id (FK), fecha (zona local)`.
- **Simplicidad:** Solo Python stdlib + click + sqlite3. Sin ORM ni dependencias externas.
- **Mantenibilidad:** Lógica de dominio (evaluación de racha, cálculo de estado) separada de CLI (click commands).
- **Testabilidad:** Todas las funciones testables. Cobertura mínima 80%. Especialmente: evaluación de racha con diferentes frecuencias, cambio de zona horaria, racha negativa.

---

## Casos límite

1. **Crear hábito con nombre duplicado:** Rechazar, no permitir duplicados.
2. **Marcar un hábito que no existe:** Rechazar con error.
3. **Frecuencia esperada = 0 o negativa:** Rechazar (no válida).
4. **Nombre vacío o solo espacios:** Rechazar.
5. **Nombre con caracteres especiales:** Permitir cualquier carácter excepto saltos de línea (\\n, \\r).
6. **Usuario intenta marcar un hábito para hace 2 días:** Rechazar (solo hoy y mañana permitidos).
7. **Primer día de un hábito:** Racha inicia en 0, es "nuevo". Al cierre del día (medianoche local): si cumple frecuencia, racha → 1 y estado → "activo". Si no, racha → 0 y estado → "roto".
8. **Hábito con frecuencia > 7:** Permitido. Sin límite máximo.
9. **Hábito con frecuencia = 1:** Si cumple 1 vez al día, racha incrementa. Si no, racha decrementa (puede ser negativa).
10. **Múltiples marcas en un segundo:** Todas se cuentan para ese día.
11. **Cambio de zona horaria:** Todos los "días" se recalculan según la nueva zona. Rachas se reevalúan.
12. **Racha negativa:** Permitida. Si incumples, racha = racha actual - 1.

---

## Fuera de alcance (MVP)

- Editar o eliminar hábitos.
- Modificar frecuencia esperada de un hábito existente.
- Resetear rachas o editar registros históricos.
- Estadísticas avanzadas (porcentaje de cumplimiento, gráficos).
- Sincronización en la nube.
- Notificaciones o recordatorios.
- Autenticación multiusuario.

---

## Criterios de finalización

El MVP está **completado** cuando:

1. ✓ Se pueden crear hábitos (nombre + frecuencia). Nombres únicos, sin vacíos, caracteres especiales permitidos.
2. ✓ Se pueden registrar marcas (múltiples por día, solo hoy/mañana). Rechaza días pasados.
3. ✓ Las rachas se evalúan automáticamente al cierre del día (00:00 local, medianoche).
4. ✓ Criterio estricto: racha incrementa si marcas = frecuencia, decrementa si < frecuencia.
5. ✓ El estado "activo"/"roto" se calcula dinámicamente: "activo" = (racha > 0) O (nuevo); "roto" = (racha ≤ 0) Y (NO nuevo).
6. ✓ Se pueden listar hábitos (nombre, racha, frecuencia, estado). Orden: fecha creación. Mensaje si vacío.
7. ✓ Cambio de zona horaria: se recalculan todos los "días" e impactan rachas.
8. ✓ Racha negativa permitida. Hábito roto permanece "roto" históricamente pero racha puede crecer.
9. ✓ Todos los mensajes de error en español (revisión manual).
10. ✓ Datos persisten en SQLite con schema definido. Inspeccionable por usuario.
11. ✓ Cobertura de tests ≥ 80%. Tests para casos límite críticos.
12. ✓ Lógica de dominio separada de CLI (click). Módulo `core` con funciones puras.

---

## Dudas resueltas

- ✓ **Cierre de día:** Medianoche local (00:00) en zona horaria del usuario.
- ✓ **Orden del listado:** Por fecha de creación (más antiguos primero).
- ✓ **Marcas para mañana:** Se cuentan en evaluación de mañana, no de hoy.
- ✓ **Estado calculado:** Derivado de racha + "es nuevo", no un flag guardado.
- ✓ **Racha negativa:** Permitida.
- ✓ **Caracteres especiales:** Cualquier carácter excepto saltos de línea.
- ✓ **Cambio de zona:** Se recalculan todos los "días" e impactan rachas.
- ✓ **Hábitos rotos:** Son permanentes históricamente, pero racha puede crecer.

## Dudas abiertas

(Ninguna — todas resueltas.)
