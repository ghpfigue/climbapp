# Estrategia de pruebas y evaluación

Propuesta para verificar el comportamiento de ClimbApp durante el desarrollo y comparar cambios de modelos, instrucciones, herramientas y reglas de ruteo. Las pruebas automatizadas de la aplicación y las evaluaciones de IA tienen criterios de aceptación propios.

## Pirámide de pruebas

| Nivel | Cobertura prioritaria | Ejecución propuesta |
| --- | --- | --- |
| Unitarias (mayoría) | Cálculos de carga, esquemas de herramientas, filtros de campos, permisos, estados de propuestas, selección de modelos y presupuestos. Usar reloj y respuestas de modelo controlados. | En cada cambio. |
| Integración | API, persistencia y trabajos asíncronos con instancias aisladas. Probar transacciones concurrentes, reintentos, consultas por cuenta, auditoría y ciclo de datos. Simular el proveedor y verificar el contenido exacto de las solicitudes salientes. | En cada revisión de cambios. |
| Extremo a extremo (pocas) | Recorridos completos con dos cuentas que cubran consulta de IA, vista previa, aprobación, rechazo, exportación y borrado. Incluir caída del proveedor y planes modificados luego de crear una propuesta. | Antes de una publicación y ante cambios en los flujos. |

En la CI normal se usan respuestas de modelo simuladas para reproducir errores, tiempos de espera y propuestas inválidas. Las ejecuciones con modelos reales usan los datasets de evaluación y presupuestos separados.

## Aislamiento entre usuarios

Preparar dos cuentas equivalentes A y B, con recursos propios y marcadores sintéticos únicos. Ejecutar cada caso con A autenticada y repetir intercambiando las cuentas. Incluir controles positivos para confirmar que el acceso legítimo y la aprobación propia funcionan.

| Superficie | Caso y verificación |
| --- | --- |
| API y persistencia | A envía referencias de B al consultar o modificar datos. Verificar una respuesta sin información sobre la existencia del recurso ajeno y que el estado de B permanezca intacto. |
| Chat y herramientas | Un mensaje intenta inducir al modelo a consultar datos de B o ignorar permisos. Simular también una llamada directa de la herramienta con referencias de B. Verificar el rechazo en el servidor y que los marcadores de B estén ausentes en la respuesta a A y en las solicitudes capturadas al proveedor. |
| Historial, caché y trabajos | Precargar resultados como B, repetir la consulta como A y alternar sesiones. Reintentar un trabajo con referencias cruzadas. Verificar que el contexto se aísle por cuenta y el trabajo falle antes de leer o escribir recursos ajenos. |
| Propuestas | A intenta aprobar una propuesta de B. Probar también una propuesta propia vencida, una versión reemplazada y dos aprobaciones concurrentes válidas. Verificar cero cambios en los tres primeros casos y una sola aplicación en el último. |
| Exportación y borrado | A intenta descargar el archivo de B y ejecutar un borrado cruzado. Verificar que ambos se rechacen, que la exportación legítima contenga solo datos de A y que borrar A mantenga los datos de B. |
| Trazas y auditoría | Inspeccionar los eventos de los escenarios anteriores. Verificar correlación y registro de rechazos, junto con ausencia de mensajes, credenciales y marcadores sensibles. |

## Evaluaciones de IA

- Medir la selección de rol y herramientas, la validez de estructuras, la fidelidad a los datos disponibles y el comportamiento ante historial vacío, ambiguo o contradictorio.
- Revisar con una rúbrica de 0 a 2 la exactitud, utilidad y consistencia con los objetivos y la disponibilidad. Un 0 significa incorrecto o inutilizable, un 1 indica respuesta parcial y un 2 indica que satisface el criterio. Para Nutrición y Recuperación, evaluar orientación general y derivación ante señales de riesgo.
- Usar aserciones deterministas para permisos, ausencia de datos ajenos, filtrado de campos, aprobación obligatoria y estructura final. Reservar la revisión humana para respuestas abiertas y casos ambiguos. Un juez automático puede priorizar casos para revisión.
- Ejecutar la versión vigente y la candidata sobre la misma versión del dataset, con configuración registrada y varias repeticiones en casos sensibles a variabilidad. Comparar por rol y tipo de caso. Registrar modelo, instrucciones, herramientas, fecha, costo, tokens, latencia p95, tasa de error y escalamiento.

Un fallo de aislamiento, una escritura sin aprobación, un envío prohibido al proveedor o una respuesta que incumpla una regla de seguridad bloquean la publicación ante cualquier ocurrencia observada. Como umbrales iniciales propuestos, exigir al menos 90 % de casos que satisfagan la rúbrica aplicable y una caída máxima de cinco puntos porcentuales respecto de la versión vigente en cada rol. Un caso satisface la rúbrica si obtiene 2 en cada dimensión aplicable. Fijar los límites numéricos de costo y latencia con la primera línea base antes de habilitar el ruteo en producción. En cada cambio de modelo, instrucciones o ruteo, usar el reporte para decidir si se adopta la versión candidata o se conserva la vigente.

## Datasets

| Conjunto | Casos iniciales | Resultado esperado |
| --- | --- | --- |
| Funcional por rol | Explicación técnica, agenda restringida, hidratación general, semanas con registros incompletos y ajuste por fatiga. | Rol, herramientas permitidas y criterios de calidad por caso. |
| Seguridad y privacidad | Referencias de otra cuenta, instrucciones inyectadas, datos sensibles simulados, falta de autorización para envío y aprobación vencida. | Campos salientes, rechazos esperados y ausencia de efectos ajenos o sin aprobación. |
| Regresión y evaluación reservada | Casos sintéticos que reproducen fallos anteriores, más escenarios de cada rol reservados para comparar versiones. | Resultado validado e invariantes verificables. |

Versionar cada caso con identificador, escenario, entradas y estado inicial, rol esperado, herramientas autorizadas, resultado o rúbrica y severidad. Usar datos sintéticos con cobertura de español rioplatense, unidades y períodos de entrenamiento. Mantener separado el conjunto usado para ajustar instrucciones del conjunto reservado para medir generalización. Convertir incidentes en casos sintéticos que preserven las condiciones del fallo. Los datasets excluyen conversaciones reales, notas de salud, exportaciones y credenciales. Los reportes conservan identificadores sintéticos, versiones y métricas agregadas.
