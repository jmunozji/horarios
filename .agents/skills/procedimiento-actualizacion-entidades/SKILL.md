---
name: procedimiento-actualizacion-entidades
description: >-
  Procedimiento estándar para la importación y actualización de entidades (grupos, docentes,
  aulas, materias, etc.) entre ITACA y la base de datos interna (.xghc) en Antigravity Horarios.
---

# Procedimiento Estándar de Actualización de Entidades (ITACA vs Datos Internos .xghc)

Este documento define la arquitectura y el flujo de trabajo obligatorio para la sincronización, comparativa y actualización de cualquier entidad educativa (grupos, aulas, docentes, materias, sesiones) en el sistema.

---

## 1. Principios y Fuentes de Datos

1. **Datos Internos (Base de datos de trabajo / generación)**:
   - Representan el estado de edición real del centro para el curso que se está preparando.
   - **Inicialización y Carga**: Se cargan a partir de un fichero `.xghc` de referencia de Peñalara GHC (o se inician en blanco si el usuario pulsa "Nuevo").
   - **Reemplazo total al cargar**: Al pulsar "Cargar" para abrir un `.xghc`, la tabla de trabajo interna se vacía y se reemplaza al 100% por las entidades contenidas en dicho fichero. Si una entidad se borró del `.xghc`, desaparece de los datos internos; si se borró su clave externa en el `.xghc`, queda vacía en los datos internos (no se auto-rellena con ITACA).
   - **Conservación de ITACA de referencia**: La fuente ITACA previamente cargada en `prep_fuentes` se mantiene intacta para permitir la comparación inmediata contra el nuevo fichero `.xghc`.
   - Es la única fuente que se edita en las tablas de trabajo (`prep_grupos_trabajo`, etc.) y la que se exporta al generar el nuevo fichero `.xghc`.

2. **Carga desde ITACA (`.xml`)**:
   - Representa los datos oficiales exportados del sistema de gestión administrativa escolar (enseñanzas, cursos, grupos, identificadores externos oficiales, plantilla docente, espacios).
   - **Regla de Oro**: La subida de un archivo de ITACA **NUNCA modifica automáticamente los datos internos de trabajo**. Solo almacena o actualiza la fuente de referencia en `prep_fuentes` (`tipo = 'itaca'`).
   - Sirve exclusivamente para contrastar y comparar contra los datos internos vigentes.

---

## 2. Pantalla y Tabla de Comparativa (Importación)

En cada módulo de importación de entidades (ej. *Importación grupos*):

1. **Universo de comparación**:
   - Se contrastan los datos extraídos de la fuente **ITACA** contra los **Datos Internos actuales** de la tabla de trabajo correspondiente.

2. **Estados de Origen y visualización en la Tabla de Importación**:
   - **Orden de columnas estándar**:
     1. Checkbox de selección
     2. Identificador / Código de entidad
     3. Denominación / Nombre
     4. Origen (`En ambos`, `ITACA`, `.xghc`)
     5. **Misma clave** (situada inmediatamente antes de la clave ITACA)
     6. **Clave Externa ITACA**
     7. **Clave Externa .xghc**
     8. Columnas de configuración histórica/interna (aula, tutor, etc.) a modo informativo
   - **Reglas de Coloreado y Contraste**:
     - **`En ambos`**:
       - La entidad existe tanto en ITACA como en los datos internos.
       - Se muestran las dos claves externas: la oficial de ITACA (`#...#`) y la actual de `.xghc`.
       - **Misma clave**:
         - Si ambas claves coinciden exactamente:
           - Badge `En ambos` en **verde** con borde (`bg-emerald-100 text-emerald-800 border-emerald-300 font-bold`).
           - Columna `Misma clave`: Badge verde con **`Si`** (`bg-emerald-100 text-emerald-800 border-emerald-300 font-bold`).
           - Claves externas: Píldoras en verde suave (`bg-emerald-50 text-emerald-700 border-emerald-200 font-mono font-bold`).
         - Si las claves externas difieren:
           - Badge `En ambos` en **rojo** con borde (`bg-red-100 text-red-800 border-red-300 font-bold`).
           - Columna `Misma clave`: Badge rojo con **`No`** (`bg-red-100 text-red-800 border-red-300 font-bold`).
           - Claves externas: Píldoras en rojo suave (`bg-red-50 text-red-700 border-red-200 font-mono font-bold`).
       - Los recursos asignados se muestran a modo informativo tomados de los datos internos.
     - **`ITACA`** (Badge azul cielo):
       - La entidad existe en la exportación de ITACA pero aún no forma parte de los datos internos.
       - Clave externa `.xghc`: `—`.
       - Columna `Misma clave`: vacía.
     - **`.xghc`** (Badge ámbar):
       - La entidad existe en los datos internos, pero ya no figura en ITACA.
       - Clave externa ITACA: `—`.
       - Columna `Misma clave`: vacía.
     - **Nitidez**: Las filas no seleccionadas no deben tener opacidad reducida (`opacity-60`) para preservar al 100% el contraste y la saturación de los colores.

3. **Selección masiva y por bloques (Shift + Clic)**:
   - Toda tabla de importación debe contar con:
     - Checkbox en cabecera para marcar/desmarcar todos los elementos visibles.
     - Botones de acción masiva rápida: «Marcar Todos» y «Desmarcar Todos».
     - **Selección por rangos con Shift + Clic**:
       - Al hacer clic en un primer elemento (checkbox o fila) y posteriormente pulsar `Shift + Clic` en otro elemento, deben seleccionarse o desmarcarse en bloque todos los elementos intermedios según el estado del elemento destino.
       - Debe funcionar tanto en orden descendente (hacia abajo) como ascendente (hacia arriba).
       - Los contadores numéricos y badges de elementos seleccionados deben actualizarse reactivamente.
       - Debe incluirse una etiqueta informativa sutil (ej. badge gris `Shift + Clic: selección por bloques`) junto a los botones de selección para guiar al usuario.
       - Se debe limpiar cualquier selección accidental de texto del navegador producida al hacer Shift+Clic.

---

## 3. Pantalla y Tabla de Edición Interna (<entidad>)

En cada módulo de edición de entidades (ej. *Edición de grupos*, *Edición de docentes*):

1. **Columnas esenciales y limpias**:
   - Solo incluir columnas que aporten valor real a la gestión interna.
   - En la pantalla de **Grupos** (tanto en Edición como en Importación), se muestra la columna **Denominación Curso** (con el nombre pedagógico legible del curso, resolviendo dinámicamente contra la tabla de cursos de trabajo o el fichero base, ej. *1º Bachillerato de Humanidades y Ciencias Sociales*), además del identificador del grupo, clave externa, aula y tutor.
2. **Edición manual en línea (Inline Editing)**:
   - Permitir modificar el nombre o código de la entidad directamente en un campo de texto `<input>` dentro de la tabla.
   - Al cambiar el valor (`change` o `Enter`), se invoca `PUT /api/preparacion/<entidad>/{codigoOriginal}` con `{ nuevo_codigo, nombre }`.
   - El backend valida colisiones de clave primaria y retorna error 400 descriptivo si ya existe.
   - Feedback visual inmediato (icono de guardado con éxito o aviso de error).
3. **Sincronización Bidireccional entre Pestañas**:
   - Al cambiar de nombre una entidad interna para que coincida con ITACA (ej. renombrar `1ESO-A` a `1ESOA`), al cambiar a la pestaña de "Importación", la tabla de comparativa debe refrescarse automáticamente y reconocer la correspondencia (`En ambos`).
4. **Sincronización en la Exportación a `.xghc`**:
   - Si una entidad fue renombrada en los datos internos, el exportador a `.xghc` debe eliminar del XML base el nodo antiguo que ya no existe en la base de datos interna e insertar o actualizar el nuevo nodo con sus atributos actualizados.

---

## 4. Botón y Acción "Actualizar <entidad>"

En lugar de sustituir o machacar datos, el botón de acción principal de la tabla de importación debe llamarse **"Actualizar <entidad>"** (por ejemplo, **"Actualizar grupos"**).

Al seleccionar entidades mediante sus checkboxes y pulsar el botón, el procedimiento aplica estrictamente 3 reglas:

### Regla A: Entidades solo en ITACA
- **Acción**: Se **añaden** a la base de datos interna de trabajo (`INSERT`).
- **Campos**: Se registran con sus datos identificativos, su clave externa oficial de ITACA y una plantilla de disponibilidad por defecto (100% disponible).
- **Asignaciones**: Aulas y docentes asignados comienzan vacíos para su posterior configuración en la pantalla de edición.

### Regla B: Entidades en ambos
- **Acción**: Se **actualiza** su clave externa oficial de ITACA (`UPDATE`).
- **Conservación absoluta**: **Se preservan intactos** los datos ya configurados en los datos internos:
  - Aula de referencia asignada
  - Tutor / docente asignado
  - Plantilla semanal de disponibilidad (`plantilla_json`)

### Regla C: Entidades solo en .xghc
- **Acción**: **NO se borran** de la base de datos interna.
- **Aviso informativo**: El sistema muestra una alerta o mensaje al usuario indicando que dichas entidades solo existen en los datos internos y no se eliminarán automáticamente. Si el usuario desea eliminarlas definitivamente, debe hacerlo expresamente desde la pantalla de edición de la entidad.

---

## 5. Prevención de Caché en el Frontend

Para asegurar que cualquier cambio en las tablas o scripts JS sea visible de inmediato para el usuario:
1. **Headers HTTP**: En los endpoints que sirven páginas HTML (ej. `/preparacion`), incluir cabeceras `Cache-Control: no-cache, no-store, must-revalidate`, `Pragma: no-cache`, `Expires: 0`.
2. **Meta tags HTML**: Incluir meta tags equivalentes en el `<head>`.
3. **Query versioning en scripts**: Cargar scripts estáticos con parámetro de versión (ej. `<script src="/static/js/preparacion.js?v=..."></script>`).

---

## 6. Aplicación y Entidades Soportadas

El procedimiento estándar rige de forma idéntica en:
- **Grupos**: Grupos de ITACA vs grupos de `.xghc` (edición manual de nombre y sincronización bidireccional).
- **Cursos**: 
  - En ITACA, el `curso_id` numérico puede cambiar entre cursos académicos, pero su identidad curricular permanece en `(codigo_itaca, ensenanza_id, jerarquia)`.
  - La clave oficial de ITACA sigue el formato `#<codigo>#<ensenanza>#<curso_id>#<rama_jerarquica>#`.
  - En Peñalara `.xghc`, cada `<curso>` tiene `<nombre>` (el ID numérico del curso) y `<nombreCompleto>`. Cada `<grupo>` referencia a su curso mediante `<cursoPerteneciente>`.
  - **Propagación y sincronización de claves**: Al actualizar cursos en *Importación cursos* (Regla B) o editar claves externas de cursos, si se modifica la clave externa o el `curso_id` del curso, cualquier grupo que tenía la clave/ID antigua actualiza automáticamente su referencia (`curso_id`, `curso_codigo` y `curso_nombre`).
  - **Filtro inteligente de cabeceras espurias**: Al parsear o cargar `.xghc`, descartar automáticamente cursos que correspondan a cabeceras de columnas importadas accidentalmente en Peñalara GHC (ej. `"Se imparte en cursos"`), y purgar sus nodos XML al volver a exportar a `.xghc`.
  - Al exportar a `.xghc`, `<cursoPerteneciente>` en cada grupo se exporta estrictamente con el nuevo `<nombre>` activo del curso correspondiente para que Peñalara GHC lo reconozca de inmediato y no lo deje en blanco.
- **Ocupaciones / Tareas**:
  - En ITACA, las ocupaciones docentes, complementarias, guardias y reuniones se estructuran por etapa educativa (`ensenanza`), con clave externa oficial `#<ocupacion_id>#<nombre_cas>#<ensenanza>#`.
  - En Peñalara `.xghc`, se modelan bajo el nodo `<tareas>` con `<nombre>`, `<nombreCompleto>`, `<claveDeExportacion>` y una cuadrícula semanal de restricciones `<plantilla>`.
  - Soporta tanto tareas estándar del catálogo oficial como tareas personalizadas creadas por el centro (ej. `G` para guardias, `RDP` para reunión de departamento, `RT` para reunión de tutores, `BIBLIOTECA`, `CONVIVENCIA`, `XARXA LLIBRES`, etc.).
  - **Detección inteligente de alias de centro**: Si una tarea personalizada de centro no coincide por código o ID numérico pero tiene una clave externa con formato `#<id>#<nombre_oficial>#<etapa>#`, el comparador analiza la tupla `(nombre_oficial, etapa)` contra el catálogo de ITACA. Si el ID de ITACA ha cambiado de un año a otro, la tarea se detecta en la comparativa como *En ambos* con discrepancia (`misma_clave = False`) y se visualiza con su vinculación oficial (ej. `Vinculada a: LECTIVAS AUTORIZADAS (FP)`).
  - **Propagación automática en cascada**: Al actualizar una ocupación oficial de ITACA en *Importación ocupaciones*, cualquier tarea de centro que compartía su clave externa antigua se actualiza automáticamente en cascada a la nueva clave oficial, garantizando que ninguna tarea quede huérfana.
  - **Conservación de restricciones (Regla B)**: Al actualizar claves oficiales de ITACA (directamente o en cascada), se preserva íntegramente la plantilla semanal de restricciones (`plantilla_json` / `<plantilla>`) configurada en el generador de horarios.
  - **Edición inline y sincronización en exportación**: Permite modificar la denominación de la tarea con guardado automático y sincronización directa en el nodo `<tareas>` del XML `.xghc`. En la pantalla de edición, la columna *Ocupación Oficial ITACA* diagnostica el estado de la vinculación (sincronizada, desactualizada o no reconocida).
- **Sesiones / Tramos horarios**: Sesiones de ITACA vs marco horario de `.xghc` (orden, horas de entrada/salida y clave `#<t_id>#<dia>#<sesion>#<desde>#<hasta>#`).
- **Docentes**: Profesores de ITACA vs profesores del `.xghc`.
- **Aulas**: Espacios y aulas de ITACA vs aulas del `.xghc`.
- **Materias / Asignaturas**: Materias de ITACA vs materias del `.xghc`.

Se debe seguir idéntico patrón de importación, edición, coloreado, claves externas y actualización conservativa.


