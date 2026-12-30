# Arquitectura de IA

Propuesta inicial para el asistente de escalada, independiente del proveedor de modelos y del stack. El asistente puede responder consultas y preparar cambios en el plan personal. La API de la aplicación controla el acceso a datos y la ejecución de cambios.

## Orquestador

1. Autentica la solicitud, obtiene del servidor la cuenta activa y comprueba los permisos y las preferencias de IA vigentes.
2. Identifica la intención, elige un rol principal y reúne el contexto mínimo. Si el objetivo es ambiguo y depende de una decisión del usuario, pide aclaración.
3. Selecciona un modelo compatible con la política de datos, el presupuesto y las capacidades de la tarea. El rol recibe instrucciones versionadas y un conjunto acotado de herramientas.
4. Valida las llamadas a herramientas y sus resultados. El contenido ingresado por usuarios o devuelto por herramientas se procesa como datos, sin autoridad para conceder permisos ni cambiar las instrucciones.
5. Valida el resultado final y devuelve una respuesta o una propuesta revisable. Si falta contexto o se agota el presupuesto, comunica la limitación y presenta únicamente información disponible y validada.

Una consulta puede combinar especialidades bajo el mismo orquestador. Por ejemplo, el Analista resume las sesiones recientes y el Planner usa ese resumen para preparar un ajuste. Cada rol recibe solo los datos pertinentes, comparte el presupuesto de la solicitud y devuelve su resultado al orquestador.

## Roles

| Rol | Responsabilidad | Contexto típico |
| --- | --- | --- |
| Coach | Explicar técnica, progresiones y ejercicios para el objetivo actual. | Nivel, objetivo y resumen de la sesión. |
| Planner | Preparar un plan o proponer ajustes por disponibilidad, objetivos y carga reciente. | Plan vigente, días disponibles y resumen de carga. |
| Nutrición | Dar orientación general de hidratación y alimentación asociada al entrenamiento. | Duración e intensidad prevista de la actividad. |
| Analista | Resumir tendencias de frecuencia, volumen e intensidad. Indicar el período y las carencias del historial. | Métricas calculadas sobre las sesiones de la cuenta. |
| Recuperación | Sugerir descanso y ajustes generales de carga. Ante dolor agudo, lesión o síntomas preocupantes, orientar a una consulta profesional. | Carga reciente y descanso disponible. |

Nutrición y Recuperación ofrecen orientación general. Las consultas que requieren diagnóstico, tratamiento o una prescripción individual se derivan a un profesional. El tratamiento de datos de salud queda sujeto a la revisión descrita en [Seguridad y privacidad](security-privacy.md).

## Herramientas

| Herramienta propuesta | Roles habilitados | Resultado |
| --- | --- | --- |
| Consultar contexto de entrenamiento | Coach, Planner, Analista, Recuperación | Campos autorizados del plan e historial dentro de un período acotado. |
| Calcular métricas de carga y progreso | Coach, Planner, Analista, Recuperación | Agregados deterministas con período, unidades y cobertura. |
| Preparar una propuesta de ajuste del plan | Planner | Borrador estructurado para que la aplicación construya la vista previa. |

Cada herramienta tiene un esquema de entrada y salida, límites de volumen y tiempo, y una lista de roles habilitados. El servidor obtiene la identidad de la sesión autenticada, valida la propiedad de los recursos y filtra los campos devueltos. Los permisos se verifican también en cada lectura, incluidas las recuperaciones desde caché. El modelo carece de acceso directo a credenciales, consultas arbitrarias y funciones que modifiquen planes.

## Propuestas con aprobación

1. El servidor valida el borrador, guarda la propuesta pendiente con alcance de cuenta, versión del plan base y vencimiento, y presenta una vista previa con el cambio y su motivo.
2. El usuario puede aprobar o rechazar la propuesta desde la aplicación. La aprobación se vincula al identificador y la versión exacta que vio el usuario. Editar el borrador genera una nueva versión pendiente de aprobación.
3. Al aprobar, la API vuelve a comprobar identidad, propiedad, permisos, vigencia de la propuesta y versión del plan. Si el plan cambió, la propuesta queda invalidada y el usuario puede pedir una nueva vista previa.
4. Con una única transacción, la API aplica el cambio y registra la aprobación efectiva y el resultado. La operación es idempotente por propuesta y versión. Reintentos o aprobaciones simultáneas devuelven el resultado ya registrado sin repetir el cambio. El rechazo y el vencimiento cierran la propuesta pendiente sin aplicarla.

## Abstracción de proveedores

`ai-service/app/llm/` implementa la [ADR 0007](adr/0007-abstraccion-de-proveedores-llm.md). `create_provider` recibe un `ModelSpec` (proveedor, modelo y capacidades) y devuelve un `LLMProvider` con dos operaciones: `generate`, para texto y pedidos de herramientas, y `generate_structured`, que devuelve una instancia validada del esquema Pydantic o lanza un `LLMError`.

Las capacidades se declaran por modelo: herramientas, salida estructurada, ventana de contexto y máximo de tokens de salida. Pedir una capacidad ausente produce `UnsupportedCapabilityError` antes de llamar al proveedor.

| `structured_output` | Comportamiento |
| --- | --- |
| `native` | El proveedor restringe la generación al esquema. OpenAI y Anthropic no admiten objetos con claves libres (`dict[str, int]`), que se informan con `UnsupportedCapabilityError`. |
| `prompt` | Fallback para modelos sin soporte nativo. El esquema se agrega a las instrucciones y se acepta JSON solo o dentro de un bloque de código. |
| `unsupported` | Se informa la incapacidad con `UnsupportedCapabilityError`. |

La salida se valida con Pydantic en todos los modos. Una salida inválida produce `InvalidOutputError` sin reintento automático, porque cada intento consume presupuesto. Los errores indican si conviene reintentar (`retryable`), incluyen el consumo informado y excluyen el contenido generado. Los SDK de OpenAI y Anthropic sí reintentan fallos de red, límites de uso y errores del servidor, hasta `AI_SERVICE_LLM_MAX_RETRIES` veces.

`FakeProvider`, en `app/llm/fake.py`, devuelve un guion fijo sin usar la red. Las pruebas del servicio bloquean toda conexión saliente.

## Ruteo y costos

- Resolver validaciones, reglas y cálculos con código de aplicación. Usar un modelo económico para clasificación o respuestas simples cuando supere sus evaluaciones, y escalar a un modelo más capaz para planes complejos o salidas estructuradas que el primero no pueda resolver con fiabilidad.
- Mantener un catálogo versionado de modelos permitidos por tarea, capacidad de herramientas y política de datos. Un reintento o modelo alternativo debe cumplir los mismos permisos, límites y requisitos de privacidad. Si no queda una ruta autorizada, la solicitud finaliza con un mensaje claro.
- Definir por configuración máximos de tokens, llamadas, reintentos, latencia y gasto estimado por solicitud, más una cuota por cuenta y período. Antes de cada llamada, reservar presupuesto según el máximo estimado y reconciliarlo con el consumo reportado. Contabilizar reintentos y escalamiento dentro de la misma cuota. Si falta información de consumo, mantener la reserva hasta conciliarla.
- Calcular el costo con tokens de entrada y salida, otros cargos aplicables y un tarifario versionado. Medir costo total y por solicitud completada, latencia p95 y frecuencia de escalamiento por intención. Calibrar los límites con la línea base de [evaluaciones](testing-strategy.md).

## Trazas

Un identificador de correlación enlaza la solicitud, el ruteo, las herramientas y, si existe, la propuesta. Registrar rol, modelo, versiones de instrucciones y esquemas, duración, tokens, costo estimado y reportado cuando esté disponible, resultado y motivo categorizado de errores o escalamiento. Las trazas operativas excluyen mensajes completos, argumentos y resultados de herramientas y datos sensibles. Los eventos de autorización y aprobación quedan en el registro de auditoría con los controles de [Seguridad y privacidad](security-privacy.md).
