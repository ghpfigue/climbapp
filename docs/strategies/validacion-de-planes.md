# Validación determinística de planes

Django valida y confirma planes manuales en la Release 1 y también candidatos y adaptaciones de IA en la Release 2. Los borradores pueden conservar datos incompletos. Un candidato debe pasar la validación para guardarse como utilizable o activarse. En la Release 2, FastAPI devuelve una propuesta estructurada y toda escritura pasa por el núcleo con los permisos y la aprobación correspondiente.

## Entradas y momento de validación

El validador recibe el candidato, la versión de contrato y reglas, y un contexto explícito con fecha de referencia, perfil, agenda expandida, recursos, catálogo y política de carga. Dado el mismo candidato, contexto y versión de reglas, devuelve los mismos hallazgos en orden estable por ruta y código. Si un dato obligatorio falta o no se puede comparar, devuelve el faltante sin asumir un valor.

Validar la estructura y la autorización antes de ejecutar reglas que dependan de ellas. Normalizar magnitudes a unidades canónicas y comprobar versiones de las referencias. Antes de confirmar, repetir la validación con el contexto autorizado vigente. Si una propuesta o su plan base cambió desde la revisión de la persona, exigir una revisión actualizada. La comprobación final y la escritura aplican control de concurrencia sobre las versiones relevantes y resuelven las reservas exclusivas de forma atómica. Ante un error se conserva el plan vigente y sus reservas.

## Reglas determinísticas

| Regla | Comprobación | Código de ejemplo |
| --- | --- | --- |
| Contrato y referencias | Campos, tipos y versiones admitidos. Las referencias existen, corresponden a la persona o al catálogo autorizado y son utilizables en el horizonte. Los identificadores de ítems del candidato son únicos. | `INVALID_SCHEMA`, `INVALID_REFERENCE` |
| Estructura temporal | Fechas e intervalos válidos. Macro-, meso- y microciclos y sesiones quedan dentro del período que los contiene. Las sesiones de la persona no se superponen entre sí ni con ocupaciones incompatibles. | `INVALID_PERIOD`, `SESSION_OVERLAP` |
| Agenda y actividades fijas | Preservar las actividades fijas. La sesión entera cae dentro de una ventana habilitada en la fecha y sede previstas. Aplicar excepciones y descansos obligatorios. | `OUTSIDE_AVAILABILITY`, `FIXED_ACTIVITY_CHANGED` |
| Duración | Duración según el desglose de trabajo, preparación, descansos y transiciones. El total cabe en el intervalo y respeta el máximo aplicable. | `SESSION_DURATION_EXCEEDED` |
| Ubicación y recursos | Sede accesible, piezas requeridas presentes y operativas, intervalos de uso cubiertos y reserva exclusiva disponible cuando corresponde. Los ajustes prescritos están dentro de las opciones reales, incluida su granularidad. | `LOCATION_UNAVAILABLE`, `EQUIPMENT_MISMATCH`, `RESERVATION_CONFLICT` |
| Parámetros de ejercicio | Métricas obligatorias o condicionales presentes y permitidas por la versión del ejercicio. Validar tipo, unidad, rango, incrementos y combinaciones admitidas para series, repeticiones, carga o asistencia, descanso, intensidad y otros parámetros aplicables. | `INVALID_EXERCISE_METRIC` |
| Capacidad y restricciones | Confirmar requisitos de experiencia o capacidad y aplicar exclusiones y restricciones físicas y de movimiento vigentes, según las reglas de dominio. Si la evidencia exigida falta, la prescripción dependiente queda bloqueada. | `PREREQUISITE_UNVERIFIED`, `HARD_CONSTRAINT_VIOLATED` |
| Carga y progresión | Computar carga y cambios en ventanas definidas por una política versionada. Combinar histórico pertinente con el plan y los compromisos ya programados, deduplicar ejecuciones vinculadas y exigir los límites y descansos configurados por dominio. Cuando una regla obligatoria de progresión depende de datos o configuración ausentes, impedir la confirmación de la progresión afectada. | `LOAD_LIMIT_EXCEEDED`, `PROGRESSION_LIMIT_EXCEEDED`, `POLICY_INPUT_MISSING` |
| Consistencia de cambios | Verificar que una adaptación refiere a la revisión base vigente y aplica dentro del horizonte editable. Mantener referencias publicadas de ejecuciones e historial. | `STALE_PLAN_VERSION`, `INVALID_CHANGE_SCOPE` |
| Preferencias y cobertura | Comparar preferencias y requisitos cuantificables de los objetivos con el plan factible y mostrar los que quedan sin cubrir. Un requisito que también sea una restricción dura se evalúa con su regla bloqueante. | `PREFERENCE_UNMET`, `GOAL_PARTIALLY_COVERED` |

Los límites de carga, ventanas, métricas y datos obligatorios vienen de la política versionada aplicable al ejercicio y al perfil. Los parámetros iniciales de progresión se definen antes de habilitar su automatización, según la decisión abierta del PRD. La validación comprueba las reglas configuradas. La evaluación clínica y la eficacia del entrenamiento quedan fuera de ese resultado.

## Feedback estructurado

Cada hallazgo incluye `code` estable, `severity` (`error` o `warning`), `path` como JSON Pointer según el contrato, `messageKey` para traducir el hallazgo, `details` con valores observados y esperados cuando corresponda y `sourceRefs` con referencias autorizadas a las reglas o datos que lo causaron. `resolution` indica `revise_candidate`, `update_context` o `none` y permite al núcleo decidir cuándo tiene sentido reintentar. Las rutas pueden apuntar a la raíz mediante `""` para hallazgos globales. El sobre identifica la versión del contrato de feedback, la de las reglas y el contexto usado.

```json
{
  "schemaVersion": "1",
  "rulesVersion": "r2.1",
  "contextRevision": "ctx-27",
  "valid": false,
  "issues": [
    {
      "code": "SESSION_DURATION_EXCEEDED",
      "severity": "error",
      "path": "/sessions/0/durationSeconds",
      "messageKey": "validation.session_duration_exceeded",
      "details": {"actualSeconds": 3300, "maxSeconds": 2400},
      "sourceRefs": ["availability:slot-12"],
      "resolution": "revise_candidate"
    }
  ]
}
```

`valid` es verdadero si no hay errores. Las advertencias quedan visibles y no bloquean. La interfaz traduce el hallazgo a una explicación accionable, por ejemplo «La sesión del martes requiere 55 minutos y tu franja permite 40 minutos. Acortá o reprogramá la sesión». En referencias no autorizadas, evitar exponer identificadores o datos ajenos. Para corregir con IA, enviar únicamente hallazgos y datos permitidos para ese flujo y proveedor.

## Límite de intentos de corrección

Por solicitud automatizada de la Release 2 se valida **un candidato inicial y hasta dos intentos de corrección** con el mismo alcance y contexto de generación. Cada llamado de corrección consume un intento, aunque venza su plazo o devuelva un candidato mal formado. Validar cada respuesta desde el comienzo. Continuar solo si los errores pueden corregirse en el candidato, el contexto sigue vigente y hay presupuesto y tiempo disponibles. Si una corrección repite un candidato ya evaluado, cerrar el ciclo. Si hay un conflicto duro comprobado o falta un dato que solo puede aportar la persona, devolver ese resultado de inmediato.

Al superar los límites de ejecución, agotar los dos intentos o perder vigencia, devolver el motivo de cierre y los hallazgos pendientes de la última validación disponible. Si el contexto cambió, pedir que se revise la propuesta con el contexto actual. La revalidación al confirmar puede rechazar una propuesta que pasó la revisión inicial y no inicia correcciones automáticas. En los flujos manuales, la persona puede revisar el borrador y volver a presentarlo. Un candidato con errores queda sin activar en todos los flujos.

## Verificación por release

- **R1.** Verificar invariancia del feedback para las mismas entradas, duración exactamente igual al tope y duración que lo supera, referencias de otra cuenta y rechazo al confirmar cuando cambia una reserva entre la revisión y la escritura.
- **R2.** Verificar un candidato corregible que pasa en el segundo intento, un caso con errores corregibles que agota ambos intentos y uno que pide datos sin reintentar. Confirmar que un plan con advertencias permite continuar y que un plan con errores conserva la versión activa.

Referencias de producto `RF-08.01–04`, `RF-18.02–03` y `RNF-07`, `RNF-09–10`. Decisiones relacionadas en los ADR 0002–0006.
