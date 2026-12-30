# Modelo de dominio de ClimbApp

Este modelo lógico define qué módulo mantiene cada dato y qué contratos pueden consumir los demás. Las tablas describen entidades y relaciones preliminares. La tecnología de persistencia y los límites de despliegue quedan abiertos.

## Contextos y dependencias permitidas

La columna «Puede depender de» indica los contextos cuyos contratos públicos puede consumir cada módulo para consultar datos, validar referencias o mantener proyecciones. El grafo es acíclico. Cada contexto valida y escribe sus propios agregados. Los demás usan identificadores opacos y contratos versionados. Una referencia de dominio entre contextos se valida mediante el contrato del propietario y se conserva en los registros históricos. Los identificadores de procedencia e idempotencia se guardan como metadatos opacos para que el contexto de destino pueda aplicarlos sin depender del módulo emisor. Dentro de un contexto se pueden usar restricciones y transacciones de la propia persistencia.

| Contexto | Responsabilidad y agregados | Puede depender de |
| --- | --- | --- |
| `identity` | Identidad, autenticación y estado de acceso. `Account` contiene `ExternalIdentity`. | Ninguno |
| `profile` | Preferencias y datos declarados de la persona. `AthleteProfile`. | `identity` |
| `resources` | Lugares y recursos reservables. `Facility` contiene `ReservableResource`. | `identity` |
| `scheduling` | Agenda y ocupación de recursos. `CalendarEntry` contiene `ResourceReservation`. | `identity`, `profile`, `resources` |
| `exercises` | Catálogo y versiones de ejercicios. `Exercise` contiene `ExerciseVersion`. | `identity` |
| `training` | Prescripción de entrenamiento y registro de lo ejecutado. `TrainingPlan` contiene `PlanPhase` y `PlannedSession`, y esta contiene `PrescribedExercise`. `TrainingPrescription` contiene `TrainingPrescriptionRevision`. `TrainingSession` contiene `PerformedSet`. | `identity`, `resources`, `exercises`, `scheduling` |
| `climbing` | Catálogo de vías, objetivos de escalada e intentos. `ClimbingRoute` contiene `RouteVersion`. `ClimbingPrescription` contiene `ClimbingPrescriptionRevision` y `ClimbingTarget`. `ClimbingSession` contiene `ClimbingAttempt`. | `identity`, `resources`, `scheduling` |
| `activity` | Registro de otras actividades y vista cronológica de lo realizado. `GeneralActivity`. | `identity`, `scheduling`, `training`, `climbing` |
| `assessments` | Definiciones de pruebas y resultados de una evaluación. `AssessmentProtocol` contiene `AssessmentProtocolVersion`. `Assessment` contiene `AssessmentResult`. | `identity`, `exercises` |
| `nutrition` | Ingestas y referencias alimentarias vigentes al registrarlas. `FoodItem` contiene `FoodItemVersion`. `Intake` contiene `IntakeItem`. | `identity` |
| `recovery` | Sueño y observaciones de recuperación. `SleepRecord` y `RecoveryCheckIn`. | `identity` |
| `ai-proposals` | Generación, revisión y seguimiento de propuestas. `AiProposal` contiene `ProposalDecision`. | `identity`, `profile`, `resources`, `scheduling`, `exercises`, `training`, `climbing`, `activity`, `assessments`, `nutrition`, `recovery` |

Las integraciones que coordinan comandos de varios módulos viven en la capa de aplicación. Si una acción tiene varios pasos, esa capa guarda su progreso, reintenta con una clave idempotente y expone los fallos parciales. `activity` construye su vista a partir de ejecuciones publicadas por sus propietarios, con clave única `(sourceContext, sourceId)` y versión de origen. Reprocesar un evento repite el mismo resultado y una corrección sustituye solo una versión anterior. La vista conserva el acceso del registro de origen.

El contexto dueño autoriza lecturas y escrituras. La persona titular y el actor que registra o corrige un dato se guardan por separado. El acceso de un tercero requiere una autorización explícita en el contexto propietario. La capa de aplicación limita los datos enviados a una generación de IA a los autorizados para ese fin, excluye credenciales y documenta las referencias usadas.

## Convenciones del modelo de datos

- **Identidad y tiempos.** Cada fila tiene `id`, `createdAt` y, si es mutable, `updatedAt`. Los campos `*Id` son referencias opacas, los `*At` son instantes UTC y las fechas civiles se almacenan como `YYYY-MM-DD` junto con la zona IANA cuando representan el día de la persona. Los intervalos temporales son `[inicio, fin)`.
- **Propiedad.** El encabezado de cada sección identifica al único módulo escritor. La columna «Titular» identifica a la persona o responsable del registro. Los hijos heredan el titular de su raíz. `athleteId`, `ownerAccountId` y los identificadores de actores referencian `Account`. Si el titular es el catálogo, el actor que escribió el dato se guarda en la auditoría.
- **Unidades.** Se usa s para duraciones, m para distancia horizontal y desnivel, mm para la profundidad de regletas y agarres, kg para cargas o masa corporal, g para masa de alimentos y nutrientes, mL para volumen de bebidas, kcal para energía, N para fuerza, ° para ángulos y latidos/min para frecuencia cardíaca. Los conteos son enteros sin dimensión. Una medida con protocolo conserva su unidad y definición versionadas. Las escalas ordinales conservan identificador y puntuación. Los grados de escalada conservan sistema y etiqueta (p. ej., `Font: 7A` o `V: V6`). La conversión desde un formato de origen se hace al ingresar el dato y conserva el valor y la unidad originales cuando difieren.
- **Procedencia.** Cada valor de dominio puede llevar `kind`, `recordedAt`, `recordedByAccountId` si aplica y `sourceRef` si se conoce. El enum compartido `Provenance` define los valores de `kind`.
  - `self_reported` (autorreportado) identifica un dato declarado por una persona.
  - `measured` (medido) identifica un dato obtenido con un instrumento o una prueba.
  - `estimated` (estimado) identifica una aproximación sin IA.
  - `imported` (importado) identifica un dato recibido de un sistema externo. `originalKind` conserva la procedencia informada por el proveedor, si existe.
  - `calculated` (calculado) identifica un valor derivado de entradas conocidas. Se registran fórmula o versión y referencias a las entradas.
  - `ai_inferred` (inferido por IA) identifica un resultado de un modelo. Se registran modelo, versión disponible y propuesta cuando corresponda.
  - `unknown` (desconocido) indica que el valor está ausente o que su origen es incierto.
- **Lectura de las tablas.** La última columna indica procedencias típicas para el contenido, con las denominaciones en español. La procedencia describe el dato, independientemente de su estado o aprobación. Se puede declarar una procedencia común a un grupo de campos y sobreescribirla por campo cuando conviven orígenes distintos. IDs, claves, estados de flujo y marcas de auditoría son metadatos del sistema. Un valor ausente se representa con `null` donde se admite ausencia, con procedencia `unknown`. El cero representa una cantidad conocida.
- **Revisiones.** Las revisiones y sus hijos quedan fijos al publicarse. Los cambios crean una revisión nueva. Cada `(id de raíz, número de revisión)` es único. Los registros referenciados pueden archivarse y siguen resolviendo en el historial. Un evento de corrección en una ejecución conserva su identidad y se publica con una versión superior.

### `identity`

| Entidad | Campos clave | Titular | Unidades y escalas | Procedencia del contenido |
| --- | --- | --- | --- | --- |
| `Account` | `id`, `email`, `status`, `verifiedAt?` | La cuenta | Sin magnitudes | Correo `autorreportado` al registrarse o `importado` de un proveedor. `verifiedAt` lo emite el flujo de verificación. |
| `ExternalIdentity` | `id`, `accountId`, `issuer`, `subject`, `linkedAt` | Cuenta | Sin magnitudes | Par `issuer` y `subject` `importado` del proveedor y único en el sistema. |

### `profile`

| Entidad | Campos clave | Titular | Unidades y escalas | Procedencia del contenido |
| --- | --- | --- | --- | --- |
| `AthleteProfile` | `id`, `athleteId` único, `displayName`, `timeZone`, `birthDate?`, `height?`, `preferredGradeSystem?` | Deportista | Zona IANA, fecha civil, altura en m, sistema de grado | Preferencias y datos personales `autorreportado`. Altura `medido` con instrumento, `autorreportado` si declarada o `importado`. |

### `resources`

| Entidad | Campos clave | Titular | Unidades y escalas | Procedencia del contenido |
| --- | --- | --- | --- | --- |
| `Facility` | `id`, `ownerAccountId`, `name`, `timeZone`, `address?`, `status` | Cuenta administradora | Zona IANA | Nombre, zona y dirección `autorreportado` por la administración o `importado`. |
| `ReservableResource` | `id`, `facilityId`, `name`, `kind`, `status` | Administración de la sede | Tipo categórico, recurso de uso exclusivo por reserva | Nombre y tipo `autorreportado` o `importado`. |

### `scheduling`

| Entidad | Campos clave | Titular | Unidades y escalas | Procedencia del contenido |
| --- | --- | --- | --- | --- |
| `RecurringActivity` | `id`, `athleteId`, `type`, `weekdays`, `startsOn`, `endsOn?`, `startTime`, `timeZone`, `durationS`, `locationId?`, `flexibility`, `isLocked` | Deportista | Días ISO (1 = lunes), hora local, zona IANA, s | Regla semanal `autorreportado`. |
| `OccasionalActivity` | `id`, `athleteId`, `type`, `date`, `startTime`, `timeZone`, `durationS`, `locationId?`, `flexibility`, `isLocked` | Deportista | Fecha y hora locales, zona IANA, s | Actividad única `autorreportado`. |
| `TemporaryModification` | `id`, `athleteId`, `recurringActivityId?`, `action`, `startsOn`, `endsOn`, `startTime?`, `durationS?`, `locationId?` | Deportista | Fechas y hora locales de la regla, s | Cambio temporal `autorreportado`. |
| `OccurrenceCompletion` | `id`, `athleteId`, `recurringActivityId?`, `recurringDate?`, `occasionalActivityId?` | Deportista | Fecha local de la regla | Marca de realizada gestionada por el sistema al guardar el registro que la completa. |
| `ScheduleConstraint` | `id`, `athleteId`, `type`, `severity`, `parameters` | Deportista | Días ISO, hora local de la zona del perfil, s | Restricción dura o preferencia blanda `autorreportado`. |
| `CalendarEntry` | `id`, `athleteId`, `startsAt`, `endsAt`, `timeZone`, `status` | Deportista | Instantes UTC, zona IANA | Franja `autorreportado` al elegirla, `importado` desde un calendario o `inferido_por_ia` si proviene de una propuesta aceptada. |
| `ResourceReservation` | `id`, `calendarEntryId`, `resourceId`, `status` | Deportista de la entrada | Intervalo UTC heredado de la entrada | Recurso elegido `autorreportado` o `importado` con la reserva. El intervalo conserva la procedencia de la entrada. |

`RecurringActivity` guarda la regla, no sus ocurrencias. El planificador no puede quitar, reemplazar ni reprogramar una actividad bloqueada, aunque sea flexible. Una actividad fija sin bloquear tampoco se reprograma. La persona titular siempre puede editar su agenda.

`TemporaryModification` cancela ocurrencias recurrentes o cambia su horario, duración o ubicación entre dos fechas inclusive, sin tocar la regla. Se aplica al resolver la agenda, por lo que al terminar el rango vuelven los valores habituales. Sin `recurringActivityId` cancela todas las actividades recurrentes del rango y conserva las ocasionales. Si varias alcanzan la misma ocurrencia, una cancelación prevalece y, entre cambios, rige el valor más nuevo de cada campo. Para pasar una ocurrencia a otro día se la cancela y se agrega una `OccasionalActivity`.

Al expandir la agenda, cada ocurrencia se convierte a instantes concretos en la zona del perfil y se marca con cuáles se solapa. La duración es tiempo real transcurrido. Si un cambio de huso vuelve ambigua la hora local de inicio, se toma el primer instante; si la hora no existe, se adelanta lo mismo que el reloj. En ambos casos la ocurrencia lo indica para que la persona pueda elegir otra hora. Las ocurrencias no se guardan.

`OccurrenceCompletion` marca una ocurrencia como realizada, una sola vez. Una recurrente se identifica por su regla y su fecha local; una ocasional, por su actividad, y sigue realizada si se corrige la fecha. El registro de lo realizado apunta a la marca, de modo que `scheduling` no depende de los módulos que registran. Al borrar o desvincular el registro se borra la marca. Al borrar la actividad de la agenda, el registro se conserva sin vínculo.

`ScheduleConstraint` valida `parameters` según `type` y los guarda normalizados. Cualquier tipo admite severidad `hard` (el planificador debe cumplirla) o `soft` (preferencia que puede ceder).

| `type` | `parameters` | Reglas |
| --- | --- | --- |
| `rest_days` | `weekdays` | Al menos un día. |
| `max_duration` | `max_daily_s?`, `max_weekly_s?` | Al menos uno, y el diario no supera el semanal. Una sola por severidad. La semana va de lunes a domingo. |
| `time_window` | `weekdays` (por defecto, todos), `start_time`, `end_time` | Intervalo `[inicio, fin)` dentro del mismo día. `end_time` `00:00` indica el fin del día. |

El tiempo libre de un día es lo que queda entre sus actividades, tanto fijas como flexibles, después de aplicar las restricciones `hard`:

- Un día de descanso no tiene franjas libres.
- Si una o más ventanas horarias alcanzan el día, las franjas se limitan a la unión de esas ventanas. Un día que ninguna ventana alcanza no se limita.
- La duración máxima no recorta las franjas: se informa cuánto tiempo de entrenamiento queda según el tope más estricto, y si no queda nada no hay franjas. Cuentan todas las actividades salvo las de descanso, y el tiempo solapado cuenta una vez.

El intervalo exige `startsAt < endsAt`. Confirmar o mover una entrada con reserva valida que el recurso esté activo y que el intervalo no se superponga con otra reserva confirmada del mismo recurso. La comprobación y la escritura son atómicas incluso cuando compiten dos solicitudes. Cancelar libera la ocupación y conserva la referencia histórica.

### `exercises`

| Entidad | Campos clave | Titular | Unidades y escalas | Procedencia del contenido |
| --- | --- | --- | --- | --- |
| `Exercise` | `id`, `ownerAccountId?`, `status` | Cuenta creadora o catálogo | Sin magnitudes | Identidad de catálogo creada por el sistema. |
| `ExerciseVersion` | `id`, `exerciseId`, `revision`, `name`, `instructions`, `supportedMetrics` | Titular del ejercicio | Cada métrica declara su unidad canónica, p. ej., repeticiones, kg o s | Nombre, instrucciones y métricas `autorreportado` por el autor o `importado` de otro catálogo. |

Cada ejercicio declara los parámetros que prescribe y registra: series, repeticiones, carga, asistencia, duración, descanso, RPE, RIR, tempo, agarre y profundidad de regleta, según correspondan. Cada parámetro expone su tipo (entero, decimal, elección o texto), su unidad canónica y el rango aceptado, e indica si el ejercicio queda incompleto sin él. El rango propio de un ejercicio puede acotar el del catálogo y nunca ampliarlo: RPE admite valores de 1 a 10 y RIR de 0 a 10, así que un RPE de 11 o un RIR negativo se rechazan siempre. Una prescripción o un resultado registrado solo admite parámetros que el ejercicio soporta y valores de su tipo, unidad y rango; cada parámetro recibe sus propios errores. La presencia de los parámetros obligatorios la comprueba el contexto que registra la prescripción o el resultado.

### `training`

| Entidad | Campos clave | Titular | Unidades y escalas | Procedencia del contenido |
| --- | --- | --- | --- | --- |
| `TrainingPlan` | `id`, `ownerAccountId`, `name`, `description`, `startsOn`, `endsOn`, `status`, `origin` | Deportista | Fechas civiles | Contenido `autorreportado`, o `inferido_por_ia` desde una propuesta aceptada. `origin` indica si se creó a mano (`manual`), desde una plantilla (`template`) o con IA (`ai`). |
| `PlanPhase` | `id`, `planId`, `parentId?`, `type`, `name`, `description`, `startsOn`, `endsOn` | Deportista, a través del plan | Fechas civiles | Igual que el plan que la contiene. |
| `PlannedSession` | `id`, `planId`, `date`, `locationId`, `name`, `notes`, `estimatedDuration` | Deportista, a través del plan | Fecha civil, s | Igual que el plan que la contiene. |
| `TrainingPrescription` | `id`, `athleteId`, `createdByAccountId`, `status`, `currentRevisionId?` | Deportista | Sin magnitudes | Identidad y estado gestionados por el sistema. El contenido se registra en las revisiones. |
| `TrainingPrescriptionRevision` | `id`, `prescriptionId`, `revision`, `calendarEntryId?`, `objective?`, `publishedAt?` | Deportista | La hora prevista se consulta en la entrada de agenda | Objetivo y selección de agenda `autorreportado`, `importado` o `inferido_por_ia` desde una propuesta aceptada. |
| `PrescribedExercise` | `id`, `plannedSessionId`, `exerciseId`, `block`, `position`, `parameters`, `notes` | Deportista, a través del plan | Orden y conteos. Cada magnitud de `parameters` guarda su valor y su unidad canónica; la carga, en kg o en % del máximo | Selección y metas `autorreportado`, `estimado`, `importado` o `inferido_por_ia` desde una propuesta aceptada. |
| `TrainingSession` | `id`, `athleteId`, `plannedSessionId?`, `date`, `duration?`, `rpe?`, `painNotes?`, `provenance` | Deportista | Fecha civil, duración en s, RPE de 1 a 10 | Una procedencia común a la sesión y sus series: `autorreportado` en el registro manual. |
| `PerformedSet` | `id`, `sessionId`, `exerciseId`, `position`, `metrics` | Deportista | Orden y valores por código de parámetro, en la unidad canónica de cada uno | La de su sesión. |

Cada `PerformedSet` es una sola serie y se valida contra los parámetros de su ejercicio, incluida la presencia de los obligatorios. El parámetro `sets` no se registra: la cantidad de series surge de contarlas. Un valor en otra unidad compatible se convierte antes de guardarse.

Una `TrainingSession` puede ser ad hoc o indicar con `plannedSessionId` la sesión planificada que ejecuta. Registrar, corregir o borrar lo realizado nunca modifica lo planificado. Por ahora `plannedSessionId` es una referencia opaca a `PlannedSession`: no se comprueban su existencia ni su titular.

Un plan se divide en macrociclos, cada macrociclo en mesociclos y cada mesociclo en microciclos, sin saltear niveles. Las fechas de fin son inclusivas. Cada fase queda dentro del período que la contiene (el plan o la fase superior) y no comparte días con otra del mismo nivel y contenedor; puede haber huecos entre ellas. Tampoco se puede acortar un plan o una fase si deja afuera fases que contiene.

Una sesión planificada pertenece a un plan y su fecha queda dentro de él; tampoco se puede acortar un plan si deja afuera sesiones. No guarda la fase: es la que cubre su fecha. Un día admite varias sesiones.

Los ejercicios de una sesión se reparten en tres bloques, en este orden: calentamiento (`warm_up`), principal (`main`) y vuelta a la calma (`cool_down`). `position` es consecutiva desde 1 dentro de cada bloque. Reordenar envía la disposición completa de la sesión y se aplica entera o se rechaza. Los parámetros se validan contra los que admite el ejercicio, incluidos los obligatorios. La carga es absoluta (se guarda en kg) o relativa al máximo del deportista en ese ejercicio (`%`, de 1 a 200); el rango propio del ejercicio está en kg y solo limita las cargas absolutas.

Un plan empieza en `draft`. Al activarlo pasa a `active` y el que estaba activo pasa a `archived`, en la misma transacción: cada deportista tiene como máximo un plan activo. Un plan archivado se puede volver a activar. El estado y el origen no se editan directamente.

### `climbing`

| Entidad | Campos clave | Titular | Unidades y escalas | Procedencia del contenido |
| --- | --- | --- | --- | --- |
| `ClimbingRoute` | `id`, `ownerAccountId`, `facilityId?`, `status` | Cuenta que administra la vía | Sin magnitudes | Selección de la sede `autorreportado` o `importado`. |
| `RouteVersion` | `id`, `routeId`, `revision`, `name`, `discipline`, `gradeSystem?`, `gradeLabel?`, `length?` | Administración de la vía | Disciplina categórica, par sistema y grado, longitud en m | Nombre y disciplina `autorreportado` o `importado`. Grado `estimado` por quien equipa, `autorreportado` o `importado`. Longitud `medido`, `estimado` o `importado`. |
| `ClimbingPrescription` | `id`, `athleteId`, `createdByAccountId`, `status`, `currentRevisionId?` | Deportista | Sin magnitudes | Identidad y estado gestionados por el sistema. El contenido se registra en las revisiones. |
| `ClimbingPrescriptionRevision` | `id`, `prescriptionId`, `revision`, `calendarEntryId?`, `objective?`, `publishedAt?` | Deportista | La hora prevista se consulta en la entrada de agenda | Objetivo y selección de agenda `autorreportado`, `importado` o `inferido_por_ia` desde una propuesta aceptada. |
| `ClimbingTarget` | `id`, `prescriptionRevisionId`, `routeVersionId?`, `discipline`, `gradeSystem?`, `gradeLabel?`, `targetAttempts` | Deportista | Par sistema y grado, conteo de intentos | Selección y metas `autorreportado`, `estimado`, `importado` o `inferido_por_ia` desde una propuesta aceptada. |
| `ClimbingSession` | `id`, `athleteId`, `prescriptionRevisionId?`, `startedAt`, `endedAt?`, `status`, `notes?`, `externalRecordKey?` | Deportista | Instantes UTC | Horas `medido` por temporizador, `autorreportado` o `importado`. Notas `autorreportado` o `importado`. |
| `ClimbingAttempt` | `id`, `sessionId`, `climbingTargetId?`, `routeVersionId?`, `discipline`, `gradeSystem?`, `gradeLabel?`, `attemptedAt?`, `outcome`, `duration?` | Deportista | Par sistema y grado, instante UTC, resultado categórico, s | Hora y duración `medido`, `autorreportado` o `importado`. Vía, grado y resultado `autorreportado` o `importado`, con grado `estimado` cuando corresponde. |

### `activity`

| Entidad | Campos clave | Titular | Unidades y escalas | Procedencia del contenido |
| --- | --- | --- | --- | --- |
| `GeneralActivity` | `id`, `athleteId`, `type`, `date`, `durationS`, `distanceM?`, `rpe?`, `provenance`, `source`, `externalId?`, `completionId?` | Deportista | Tipo categórico, fecha civil, s, m, RPE de 1 a 10 | Común a todo el registro: `autorreportado` si se ingresa a mano, `medido` por un dispositivo, `importado`, `calculado` o `estimado`. |

`(athleteId, source, externalId)` es único y un registro repetido se rechaza. Sin `externalId` no se deduplica. Un `rpe` nulo significa intensidad desconocida.

La vista cronológica es una proyección de lectura de `GeneralActivity`, `TrainingSession` y `ClimbingSession`. Lleva `athleteId`, `sourceContext`, `sourceId`, `sourceVersion`, `kind`, `startedAt`, `endedAt?` y conserva la procedencia de los campos copiados. La clave de un registro externo, si existe, incluye proveedor e identificador externo y es única por `(athleteId, externalRecordKey)` en el contexto que acepta la importación. La capa de aplicación enruta el registro a su contexto de origen según el tipo de actividad.

### `assessments`

| Entidad | Campos clave | Titular | Unidades y escalas | Procedencia del contenido |
| --- | --- | --- | --- | --- |
| `AssessmentProtocol` | `id`, `ownerAccountId?`, `status` | Cuenta autora o catálogo | Sin magnitudes | Identidad de catálogo creada por el sistema. |
| `AssessmentProtocolVersion` | `id`, `protocolId`, `revision`, `name`, `instructions`, `exerciseVersionId?`, `metricDefinitions` | Titular del protocolo | Por métrica, código, tipo y unidad o escala, p. ej., fuerza en N, tiempo en s, repeticiones | Definición `autorreportado` por el autor o `importado`. |
| `Assessment` | `id`, `athleteId`, `protocolVersionId`, `performedAt`, `assessorAccountId?`, `notes?` | Deportista | Instante UTC | Fecha y observaciones `autorreportado` o `importado`. Fecha `medido` si la registra el instrumento. |
| `AssessmentResult` | `id`, `assessmentId`, `metricCode`, `value` | Deportista | Unidad o escala fijada por la versión del protocolo | Valor `medido`, `autorreportado`, `estimado` o `importado`. |

### `nutrition`

| Entidad | Campos clave | Titular | Unidades y escalas | Procedencia del contenido |
| --- | --- | --- | --- | --- |
| `FoodItem` | `id`, `ownerAccountId?`, `status` | Cuenta autora o catálogo | Sin magnitudes | Identidad de catálogo creada por el sistema. |
| `FoodItemVersion` | `id`, `foodItemId`, `revision`, `name`, `basisUnit`, `energy`, `protein`, `carbohydrate`, `fat` | Titular del alimento | Energía en kcal y nutrientes en g por 100 g o por 100 mL, según `basisUnit` | Composición `importado` de una etiqueta o base, `medido` por análisis, `autorreportado` o `estimado` si se aproxima. |
| `Intake` | `id`, `athleteId`, `consumedAt`, `timeZone`, `notes?` | Deportista | Instante UTC, zona IANA | Hora y notas `autorreportado` o `importado`. |
| `IntakeItem` | `id`, `intakeId`, `foodItemVersionId?`, `label?`, `quantity`, `quantityUnit` | Deportista | Cantidad en g o mL | Alimento `autorreportado` o `importado`. Cantidad `medido`, `autorreportado`, `estimado` o `importado`. |

Los totales de nutrientes se calculan a partir de cantidad y composición versionada. Si falta la composición o una conversión entre masa y volumen, el total correspondiente queda ausente. Un cálculo requiere una conversión de unidad con un factor conocido y registra la procedencia derivada.

### `recovery`

| Entidad | Campos clave | Titular | Unidades y escalas | Procedencia del contenido |
| --- | --- | --- | --- | --- |
| `SleepRecord` | `id`, `athleteId`, `startedAt`, `endedAt`, `timeZone`, `asleepDuration?`, `qualityScore?` | Deportista | Instantes UTC, zona IANA, s, calidad de 1 (muy mala) a 5 (muy buena) | Intervalo y duración `medido`, `autorreportado`, `estimado` o `importado`. Calidad `autorreportado` o `importado`. |
| `RecoveryCheckIn` | `id`, `athleteId`, `observedAt`, `fatigueScore?`, `sorenessScore?`, `restingHeartRate?`, `notes?` | Deportista | Instante UTC, fatiga y dolor muscular de 1 (muy bajo) a 5 (muy alto), latidos/min | Escalas y notas `autorreportado` o `importado`. Pulso `medido`, `autorreportado` o `importado`. |

### `ai-proposals`

| Entidad | Campos clave | Titular | Unidades y escalas | Procedencia del contenido |
| --- | --- | --- | --- | --- |
| `AiProposal` | `id`, `athleteId`, `requestedByAccountId`, `targetContext`, `proposalType`, `payloadSchemaVersion`, `proposedPayload`, `evidenceRefs`, `model`, `modelVersion?`, `generatedAt`, `status` | Deportista | Unidades y escalas del contrato de destino, instante UTC | Contenido sugerido `inferido_por_ia`. Cada referencia apunta al dato de origen y conserva el identificador de la versión usada cuando existe. |
| `ProposalDecision` | `id`, `proposalId`, `decidedByAccountId`, `decidedAt`, `decision`, `reason?`, `appliedReference?` | Deportista | Instante UTC, decisión categórica | Decisión y motivo `autorreportado`. La referencia del resultado la registra la aplicación al completarse el comando. |

Una propuesta permanece pendiente hasta una decisión humana autorizada. La aceptación puede iniciar la aplicación de un comando soportado por el contexto de destino. Ese contexto aplica sus propias reglas y deduplica el comando por `proposalId` y `decisionId`. La propuesta distingue aceptación de aplicación exitosa y guarda la referencia al agregado resultante. Los campos sugeridos que se incorporan conservan `inferido_por_ia` y la referencia a la propuesta. Las correcciones manuales registran su propia procedencia.

## Prescripción, agenda y ejecución

| Dominio | Planificado | Realizado | Vínculo |
| --- | --- | --- | --- |
| Entrenamiento | `TrainingPrescriptionRevision` y `PrescribedExercise` | `TrainingSession` y `PerformedSet` | `TrainingSession.prescriptionRevisionId` y, por serie, `PerformedSet.prescribedExerciseId` |
| Escalada | `ClimbingPrescriptionRevision` y `ClimbingTarget` | `ClimbingSession` y `ClimbingAttempt` | `ClimbingSession.prescriptionRevisionId` y, por intento, `ClimbingAttempt.climbingTargetId` |

- Una sesión referencia como máximo una revisión publicada del mismo deportista. Una revisión admite cero o más sesiones para registrar ejecuciones parciales o repetidas. Una sesión espontánea tiene `prescriptionRevisionId = null`.
- Si una serie o un intento indica un ítem prescrito, ese ítem pertenece a la revisión vinculada a la sesión. El vínculo señala el objetivo que se intentó cumplir. Los campos realizados guardan el ejercicio o vía y los valores efectivamente registrados, incluso si hubo una sustitución o un desvío. Un ítem ejecutado fuera de la prescripción puede quedar sin vínculo individual.
- La revisión puede apuntar a una `CalendarEntry` del mismo deportista, que expresa cuándo se prevé realizarla y permite reservar recursos. Los cambios de agenda afectan esa entrada. Los cambios de objetivos publican otra revisión. Las sesiones conservan su revisión y sus horas reales aunque se mueva o cancele la agenda.
- Los informes comparan ítems vinculados de la revisión utilizada con los resultados de la ejecución. Pueden distinguir metas pendientes, resultados parciales e ítems adicionales. La finalización y la duración real se determinan con los datos de la sesión. Un protocolo de evaluación define cómo medir, y `Assessment` registra una evaluación efectuada. Nutrición y recuperación registran observaciones en este alcance preliminar.
