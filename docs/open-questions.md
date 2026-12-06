# Preguntas abiertas de ClimbApp

Las recomendaciones están pendientes de aprobación. Los responsables se indican por rol para que el equipo asigne a cada persona al revisar el [roadmap](roadmap.md). Cada decisión se puede cerrar anotando la opción elegida, la fecha y la evidencia usada. Las decisiones de arquitectura ya aceptadas en CLIM-4 se toman como base.

## PA-01 · Entorno del piloto

**Pregunta.** ¿Dónde se operará el piloto privado y quién responderá ante una caída o una pérdida de datos?

**Contexto.** Fundaciones necesita un destino reproducible para probar despliegue y restauración. El PRD parte de un despliegue autogestionado y Release 1 ya guarda datos sensibles (RNF-05).

**Opciones.** Equipo propio administrado por el equipo del proyecto, con mantenimiento y conectividad a su cargo. Servidor virtual autogestionado, con costo recurrente y acceso remoto. Entorno local para pruebas y servidor privado recién al habilitar el piloto.

**Recomendación.** Usar un servidor privado autogestionado para el piloto y Docker Compose para reproducir el entorno. Elegir el destino tras verificar quién aplica actualizaciones y demostrar que puede recuperar un respaldo desde una copia independiente.

**Dueño de la decisión.** Responsable técnico de operaciones. **Resolver antes de** aprovisionar el entorno de Fundaciones.

## PA-02 · Alta y elegibilidad adulta

**Pregunta.** ¿Cómo se habilitan cuentas privadas y cómo se confirma que sus titulares son mayores de edad?

**Contexto.** El piloto empieza con una persona adulta. Release 1 requiere aislamiento entre cuentas y bloquear el ingreso con elegibilidad sin confirmar (RNF-01 y RNF-02).

**Opciones.** Alta administrativa con declaración explícita de mayoría de edad. Invitación de un solo uso con la misma declaración. Invitación más verificación de edad mediante un tercero, con más tratamiento de datos.

**Recomendación.** Comenzar con alta administrativa y declaración explícita para el piloto cerrado, sujeto a revisión de privacidad. Registrar el resultado, la fecha y la versión del texto de confirmación. Si la revisión exige una prueba adicional, acordar qué evidencia mínima se conserva antes de implementar el alta.

**Dueño de la decisión.** Product Owner, con revisión de privacidad. **Resolver antes de** diseñar la habilitación de cuentas de Release 1.

## PA-03 · Consentimiento, retención y borrado

**Pregunta.** ¿Qué plazos se aplicarán al borrado de datos activos, registros de auditoría y copias de respaldo?

**Contexto.** El retiro de consentimiento debe detener el procesamiento correspondiente. El usuario también debe poder borrar sus datos y su cuenta, y una restauración puede recuperar registros que ya había borrado (RNF-03–05 y RNF-12).

**Opciones.** Borrado de datos activos al confirmar y vencimiento de respaldos según una ventana fija. Borrado programado con un plazo informado y la misma política de vencimiento. Eliminación selectiva de copias cuando la infraestructura pueda garantizarla.

**Recomendación.** Borrar datos activos al confirmar, limitar la vida de respaldos a una ventana aprobada y reaplicar las bajas pendientes antes de volver a habilitar una restauración. Acordar por escrito los plazos exactos, el alcance de auditoría y qué verá la persona tras retirar el consentimiento o solicitar el borrado.

**Dueño de la decisión.** Responsable de privacidad, con validación operativa. **Resolver antes de** fijar los flujos de datos sensibles y borrado de Release 1.

## PA-04 · Borrador de sesión en móvil

**Pregunta.** ¿Qué puede recuperar la persona después de que se interrumpe el registro de una sesión?

**Contexto.** Release 1 exige un borrador local en móvil (RF-07.01). La persistencia del navegador en un dispositivo compartido introduce decisiones sobre caducidad, cierre de sesión y cambio de cuenta.

**Opciones.** Recuperar el borrador en el mismo navegador y cuenta. Combinar recuperación local con borrador en servidor para recuperar en otro equipo con conexión. Extender el alcance a sincronización offline entre dispositivos.

**Recomendación.** Recuperar en el mismo navegador y cuenta, con expiración acordada y eliminación al guardar, descartar o cerrar sesión. Probar recarga, pérdida temporal de conexión y cambio de cuenta antes de aceptar el flujo.

**Dueño de la decisión.** Product Owner. **Resolver antes de** diseñar el registro móvil de Release 1.

## PA-05 · Reglas de progresión y perfil incompleto

**Pregunta.** ¿Qué reglas de carga y progresión se usarán al inicio y qué datos son indispensables para proponer una sesión?

**Contexto.** El validador necesita límites comprobables. La incorporación manual admite capacidad desconocida y el equipamiento disponible por sí solo no acredita experiencia (RF-02.03, RF-08.03 y RNF-09). CLIM-5 aporta el trabajo sobre perfilado.

**Opciones.** Una política conservadora común con preguntas o evaluaciones cuando falten datos decisivos. Reglas diferenciadas desde el inicio por experiencia y objetivo. Generación limitada a personas con un perfil y una evaluación inicial completos.

**Recomendación.** Empezar con una política conservadora versionada y un mínimo de información por tipo de propuesta. Validar con el referente de entrenamiento ejemplos de progresión admisible, límites y situaciones que obligan a pedir datos, ofrecer alternativas o bloquear la propuesta.

**Dueño de la decisión.** Responsable de metodología de entrenamiento. **Resolver antes de** comprometer el validador y los flujos de incorporación de Release 2.

## PA-06 · Cambios que requieren confirmación

**Pregunta.** ¿Qué se considera un cambio significativo y cómo se pide confirmación sin multiplicar las revisiones del usuario?

**Contexto.** El PRD pide aprobación para modificaciones significativas y confirmación para cambios generados por IA que modifiquen un plan, una meta nutricional o un registro personal (RF-08.04 y RF-16.02).

**Opciones.** Una confirmación por propuesta completa. Confirmación por cada cambio significativo, con aprobación conjunta para los demás cambios. Una confirmación general y una revisión adicional si cambia un objetivo, una fecha clave o la carga.

**Recomendación.** Confirmar el conjunto de cambios de cada propuesta antes de escribir y destacar en la comparación los cambios de objetivo, restricciones, sesiones fijas y carga por encima del umbral acordado. Acordar esos umbrales y los casos de bloqueo junto con las reglas de progresión.

**Dueño de la decisión.** Product Owner, con el responsable de metodología de entrenamiento. **Resolver antes de** comprometer el flujo de aprobación de Release 2.

## PA-07 · Proveedores de IA, consentimiento y presupuesto

**Pregunta.** ¿Qué proveedor queda habilitado por flujo y qué datos se autorizan a enviar fuera del despliegue?

**Contexto.** El PRD exige soporte seleccionable para OpenAI, Anthropic y Ollama, consentimiento explícito para procesamiento externo y un presupuesto mensual configurable (RF-18.03, RNF-08 y RNF-10). CLIM-6 aporta el trabajo de arquitectura de IA.

**Opciones.** Habilitar primero Ollama y sumar APIs externas según evaluación. Habilitar un proveedor externo optativo por flujo y ofrecer Ollama donde cumpla la calidad requerida. Ofrecer los tres desde el primer día, previa evaluación de cada configuración.

**Recomendación.** Evaluar primero Ollama y habilitar cada opción externa después de revisar sus condiciones de tratamiento y retención, medir calidad y costo, acordar qué campos transmite cada flujo y registrar el consentimiento. Acordar el tope mensual, las alertas y el comportamiento al agotarlo antes de habilitar consumo externo.

**Dueño de la decisión.** Product Owner, con revisión de privacidad y datos de costo del responsable técnico de IA. **Resolver antes de** comprometer el enrutamiento de Release 2 y revisar por proveedor antes de habilitarlo.

## PA-08 · Umbrales de evaluación de IA

**Pregunta.** ¿Qué fallos bloquean una release y qué resultados mínimos se piden para calidad, costo y latencia?

**Contexto.** Release 2 incorpora evaluaciones de seguridad, fundamentos de las respuestas, validez estructural y herramientas. Release 3 extiende la evaluación a nutrición y recuperación (RF-18.01–04 y RNF-09–11).

**Opciones.** Umbral agregado de la suite. Criterios separados por gravedad y tipo de flujo. Revisión manual de cada muestra como requisito principal en cada cambio.

**Recomendación.** Exigir cero fallos observados en los casos críticos de aislamiento, consentimiento, seguridad y activación inválida. Usar un conjunto versionado de perfiles y escenarios, y acordar mínimos por flujo para calidad, latencia y costo a partir de la evaluación inicial. Incorporar los casos de nutrición y recuperación antes de aceptar Release 3.

**Dueño de la decisión.** Responsable de calidad, con Product Owner y responsables de los dominios evaluados. **Resolver antes de** comprometer la suite de Release 2.

## PA-09 · Fuentes alimentarias y datos de Argentina

**Pregunta.** ¿Qué fuentes se habilitan primero y cómo se elige entre coincidencias internacionales, regionales y etiquetas aportadas por la persona?

**Contexto.** El PRD contempla USDA FoodData Central, Open Food Facts y etiquetas del usuario. Las fuentes varían en cobertura local, completitud y condiciones de uso (RF-11.01–03 y RF-12.01).

**Opciones.** Priorizar bases generales para alimentos simples y fuentes de marcas para productos envasados. Priorizar etiquetas aportadas para marcas argentinas y recurrir a catálogos aprobados como ayuda. Añadir desde la primera entrega una fuente regional si hay acceso, cobertura y derechos verificables.

**Recomendación.** Evaluar los proveedores con una muestra de alimentos habituales del piloto y acordar la prioridad según el tipo de producto y la calidad de la coincidencia. Mantener etiquetas revisables para casos sin coincidencia confiable. Guardar origen y versión de la composición usada y pedir confirmación si hay ambigüedad.

**Dueño de la decisión.** Product Owner, con revisión nutricional y de derechos de uso. **Resolver antes de** comprometer la búsqueda y resolución de alimentos de Release 3.

## PA-10 · Balance energético y actividades solapadas

**Pregunta.** ¿Cómo se estiman y muestran el gasto y el balance cuando hay información incompleta o actividades solapadas?

**Contexto.** Release 3 debe explicar supuestos, evitar contar más de una vez la misma actividad y mantener el origen de cada estimación (RF-12.03 y RF-13.02).

**Opciones.** Estimar un gasto base y sumar actividad incremental deduplicada. Usar un gasto diario total que ya incluya actividad. Elegir uno u otro según cobertura de datos con una regla explícita para impedir que ambos se sumen.

**Recomendación.** Evaluar primero un método versionado de base más actividad incremental. Acordar los datos mínimos, la precedencia entre registros de un mismo evento, el tratamiento de solapamientos inciertos y cuándo mostrar un rango, un valor estimado o datos insuficientes. Probar con sesiones de escalada y entrenamiento que también figuren en el registro general.

**Dueño de la decisión.** Responsable de metodología nutricional. **Resolver antes de** comprometer el cálculo y las pantallas de balance de Release 3.

## PA-11 · Señales de recuperación y respuesta ante riesgo

**Pregunta.** ¿Qué información se pide en un check-in y qué respuesta corresponde cuando aparecen señales de riesgo o faltan datos?

**Contexto.** Release 3 usa recuperación, fatiga y dolor para informar ajustes. Debe bloquear recomendaciones incompatibles con restricciones conocidas y mostrar incertidumbre cuando faltan señales (RF-09.04, RF-14.01 y RNF-09).

**Opciones.** Check-in breve con campos opcionales y reglas para casos de riesgo. Cuestionario completo obligatorio antes de usar recomendaciones adaptadas. Registro libre que se revisa para confirmar las señales interpretadas.

**Recomendación.** Empezar con un check-in breve, estructurado y opcional, con ejemplos de cuándo pedir aclaración, cuándo ofrecer un ajuste conservador y cuándo bloquear una recomendación. Mantener visibles los datos faltantes y validar la matriz de casos con el responsable de entrenamiento.

**Dueño de la decisión.** Responsable de metodología de entrenamiento. **Resolver antes de** comprometer el check-in y la adaptación por recuperación de Release 3.

## PA-12 · Primer incremento post-MVP

**Pregunta.** ¿Qué mejora justifica la primera inversión después de aceptar Release 3?

**Contexto.** El PRD propone integraciones, RAG, mejoras offline y analítica avanzada. La prioridad depende de qué fricción se observe y de la viabilidad de cada fuente.

**Opciones.** Reducir doble carga con una integración externa. Mejorar la evidencia de recomendaciones con un corpus autorizado. Mejorar captura y recuperación de registros con uso offline más amplio. Priorizar analítica de historial si los registros ya tienen cobertura suficiente.

**Recomendación.** Registrar qué tareas siguen consumiendo tiempo durante el piloto. Tras aceptar Release 3, elegir un incremento con un resultado observable y evaluar viabilidad, derechos de uso y privacidad según el candidato.

**Dueño de la decisión.** Product Owner. **Resolver antes de** comprometer el primer incremento post-MVP.
