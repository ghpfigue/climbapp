# Planificación adaptativa

## Release 1 · Base manual

Crear y revisar planes manualmente con plantillas, macro-, meso- y microciclos, sesiones, progresión, descarga, evaluaciones y alternativas. La agenda indica cuándo se prevé entrenar. Cada ejecución referencia la revisión de la prescripción que se intentó cumplir y conserva los valores realizados, incluso si difieren de lo planificado. El núcleo usa la [validación determinística](validacion-de-planes.md) al confirmar cambios.

## Release 2 · Preparación y adaptación de propuestas

1. Django arma un contexto autorizado con el horizonte y la fecha de referencia, objetivos priorizados, [perfil y capacidades](onboarding-y-perfilado.md), [recursos](equipamiento-y-ubicaciones.md), [agenda](agenda-y-restricciones.md), plan vigente y ejecuciones. Incluye carga histórica, adherencia y señales pertinentes disponibles, como fatiga o dolor reportados en los flujos habilitados. Cada señal conserva procedencia y fecha. La integración sistemática de registros de recuperación corresponde a la Release 3.
2. Django calcula ventanas, compromisos fijos, disponibilidad de recursos y carga conocida. Para el balance de carga, usar lo realizado hasta la fecha de referencia y lo previsto a futuro. Vincular las sesiones realizadas con su revisión para evitar contar también la prescripción de la misma sesión como trabajo realizado. Identificar los períodos con información incompleta.
3. FastAPI propone sesiones o cambios dentro del horizonte y de los límites recibidos. Puede sugerir ajustes del día, redistribución semanal, cambios de progresión, revisión de un mesociclo o macrociclo y reevaluación de objetivos. Disparadores habituales son una sesión omitida o parcial, cambios de equipo o agenda, actividad imprevista, salida próxima, diferencias entre ejecución y prescripción, progreso, retroceso o una nueva restricción. Una sesión omitida solo se redistribuye si hay capacidad de carga y de agenda.
4. Django valida el candidato y calcula la diferencia respecto del plan activo cuando existe. Presentar cambio, motivo, evidencia, efecto esperado sobre objetivos, carga y calendario, y supuestos pendientes. La persona aprueba antes de aplicar cualquier propuesta de IA. La aprobación vuelve a validar con los datos vigentes, publica una nueva revisión si procede y conserva la propuesta, la decisión y las prescripciones utilizadas en el historial.

## Detección y comunicación de conflictos

1. **Antes de generar.** Para cada objetivo, identificar fecha, prioridad y requisitos comprobables con el catálogo y la política vigente: estímulos, sesiones o evaluaciones necesarias, recursos, capacidad acreditada y ventanas de tiempo. Contrastar esos requisitos con la agenda efectiva, los compromisos fijos, límites de carga y restricciones. Registrar el límite exacto, su origen y la parte del objetivo afectada. Si faltan requisitos, evidencia o políticas, marcar factibilidad indeterminada y pedir el dato concreto.
2. **Al evaluar candidatos.** Validar las reglas duras y calcular cobertura de los objetivos en las sesiones válidas, considerando los compromisos que ya aportan al estímulo. Si dos metas compiten por la misma franja o carga, preservar seguridad y restricciones duras, favorecer objetivos primarios en su orden de prioridad y usar los objetivos secundarios y preferencias para ordenar el resto. Si objetivos de igual prioridad son incompatibles y la preferencia determina su cobertura, pedir una elección. El agotamiento de la búsqueda indica que el sistema no encontró una alternativa con el contexto actual. La inviabilidad se afirma cuando hay una contradicción comprobable, como un mínimo de tiempo superior a la disponibilidad total.
3. **Al mostrar resultados.** Para cada conflicto indicar objetivo y fecha, restricción y origen, qué requisito queda sin cubrir, magnitud si es calculable y alternativas validadas con su impacto. Diferenciar un bloqueo duro, una factibilidad indeterminada y una preferencia relegada. Si una alternativa requiere cambiar una meta o editar una restricción personal, mostrarla como decisión pendiente y evaluar la nueva versión después de que la persona confirme el cambio en su origen. Las restricciones de seguridad siguen aplicándose.

Por ejemplo, el objetivo primario «Completar dos bloques de fuerza esta semana» requiere dos sesiones de 40 minutos según la plantilla elegida. Tras descontar la escalada fija y el cierre de la sede, queda una sola franja de 40 minutos con equipamiento compatible. El resultado identifica qué bloque queda sin cubrir y de dónde sale el límite. Puede ofrecer un bloque esta semana y el segundo la próxima si el calendario y la progresión lo permiten, con el efecto sobre el plazo explícito. Si esa opción tampoco pasa la validación, se muestra el motivo y la meta queda pendiente de revisión.

## Sustitución de ejercicios

Filtrar por recursos, tiempo, experiencia, restricciones y parámetros verificables. Entre las opciones viables, ordenar por estímulo, intensidad, patrón de movimiento y potencial de progresión, seguidos por preferencias. Validar de nuevo la sesión, el microciclo y los límites afectados al sustituir. Mostrar los cambios de estímulo, métricas y carga. Si ninguna opción conserva el estímulo dentro de los límites, informar que no se encontró un sustituto y evaluar reprogramar o dejar el bloque pendiente, explicitando el efecto sobre la meta.

## Verificación por release

- **R1.** Editar una prescripción manual y comprobar que una ejecución anterior sigue vinculada a la versión que utilizó.
- **R2.** Probar una meta incompatible con el tiempo disponible, dos metas que compiten por una franja, una preferencia que cede ante una obligación y un dato faltante que impide determinar factibilidad. Verificar el motivo visible y la trazabilidad de una adaptación luego de aprobarla.

Referencias de producto `RF-08.01–04`, `RF-09.01–03` y `RF-16.01–02`. Decisiones relacionadas en los ADR 0002 y 0006.
