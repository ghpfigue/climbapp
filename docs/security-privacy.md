# Seguridad y privacidad

Propuesta de controles para los datos de cuenta, sesiones de escalada, planes, conversaciones y resultados de IA. La API autentica y autoriza cada operación con alcance de cuenta. Los controles se extienden a cachés, colas, archivos, índices y copias de seguridad.

## Información y consentimiento

- Informar antes de recolectar datos quién es el responsable y cómo contactarlo, para qué se usarán los datos, qué campos son obligatorios o facultativos, las consecuencias de facilitarlos u omitirlos, quiénes pueden recibirlos y cómo ejercer los derechos de acceso, rectificación y supresión.
- Solicitar una acción afirmativa para activar la personalización opcional por IA. Explicar el rol de los proveedores externos y registrar cuenta, finalidad, versión del aviso, fecha y decisión. Si cambia la finalidad o el alcance consentido, solicitar una nueva decisión antes de aplicar el cambio.
- Permitir retirar el consentimiento desde la configuración. La retirada corta los nuevos usos cubiertos, invalida el contexto guardado para esa finalidad y cancela los trabajos pendientes. Verificar el estado vigente al encolar, ejecutar y justo antes de una transferencia. Ante un procesamiento ya iniciado, tramitar la cancelación y la supresión según la política del proveedor y la base aplicable.
- Clasificar antes del lanzamiento tanto los campos explícitos como lo que pueda inferirse de texto libre. Mantener deshabilitados el almacenamiento deliberado de datos de salud, su inferencia y su envío a proveedores hasta revisar su habilitación jurídica y sus controles específicos. Una aceptación de la función de IA se registra por su finalidad y no habilita por sí sola el tratamiento de datos sensibles.

## Minimización hacia proveedores externos

| Tipo de dato | Regla de salida propuesta |
| --- | --- |
| Nombre, correo, credenciales e identificadores persistentes | Excluir de las solicitudes al modelo. Usar un identificador técnico de solicitud sin identificador de cuenta cuando haga falta correlación. |
| Sesiones, objetivos y disponibilidad | Enviar solo los campos permitidos para la tarea, preferentemente agregados. Por ejemplo, volumen semanal y días disponibles para sugerir un ajuste. |
| Texto libre e historial de chat | Construir el contexto a partir de campos permitidos y el fragmento indispensable. Eliminar identificadores directos y bloquear el envío si el filtrado no permite satisfacer la política. |
| Datos sensibles, incluido contenido de salud | Bloquear el envío por defecto. Habilitar un caso específico solo después de una revisión jurídica y de privacidad documentada. |

Aplicar la política de salida en el servidor justo antes de cada llamada, incluidos reintentos y cambios de modelo. Denegar proveedores y finalidades que no estén habilitados. Antes de incorporar un proveedor, revisar contrato, ubicación del procesamiento, subencargados, transferencias internacionales y capacidades de borrado. Exigir condiciones verificables de retención y exclusión del uso de datos de la aplicación para entrenamiento. Los agregados y seudónimos siguen sujetos a controles de datos personales si pueden vincularse con una persona.

## Controles de acceso

- Usar privilegio mínimo para servicios y personal de soporte. La identidad y el alcance de cuenta se resuelven en el servidor a partir de la sesión autenticada y se verifican en las lecturas y escrituras, incluidas las de herramientas. Restringir y auditar accesos administrativos excepcionales.
- Proteger datos y copias de seguridad mediante cifrado en tránsito y en reposo. Aislar secretos de proveedores en el servidor, con rotación y acceso restringido. Separar entornos y usar datos sintéticos en pruebas y evaluaciones.

## Exportación y rectificación

Desde la cuenta, permitir solicitar acceso y descargar una exportación después de verificar nuevamente la identidad. Incluir perfil, sesiones, planes, conversaciones conservadas, resultados de IA vinculados, estados de propuestas y preferencias de consentimiento. Entregar datos estructurados en JSON con una guía legible de los campos, finalidades y destinatarios. Generar la exportación con alcance de cuenta, cifrar el archivo temporal y verificar nuevamente su propiedad en la descarga mediante un enlace de corta vigencia. Registrar el pedido y el resultado. Ofrecer corrección de los datos editables y un canal para gestionar correcciones en los demás registros pertinentes.

## Borrado

1. Verificar identidad y confirmar la solicitud. Marcar la cuenta o los datos seleccionados como pendientes de eliminación, impedir nuevos usos del material afectado y cancelar trabajos y exportaciones que lo incluyan.
2. Eliminar los datos alcanzados y sus derivados en almacenamiento activo, índices, cachés y archivos temporales. Solicitar la supresión al proveedor cuando corresponda y registrar la confirmación o la incidencia. Los trabajos de borrado se reintentan de forma idempotente y se verifica el resultado por destino antes de cerrar el pedido.
3. Restringir las copias de seguridad al proceso de recuperación hasta su vencimiento. Si se restaura una copia, reaplicar las eliminaciones pendientes antes de habilitar acceso. Mantener el registro mínimo necesario para ello hasta que caduque la última copia afectada.
4. Informar el estado, el alcance y, si existe, el motivo concreto de una conservación excepcional. Una excepción requiere fundamento documentado, acceso restringido y fecha o condición de revisión.

## Retención

Política inicial propuesta para validar antes del lanzamiento. Los plazos operativos se aplican sin perjuicio de las obligaciones y los plazos aplicables a las solicitudes de los titulares.

| Categoría | Retención propuesta |
| --- | --- |
| Perfil, sesiones, planes e historial guardado por el usuario | Mientras la cuenta esté activa y siga vigente la finalidad. Borrado a pedido o al cerrar la cuenta, sujeto a una excepción documentada. |
| Propuestas de IA | El contenido de propuestas pendientes se conserva hasta resolverlas o vencerlas. Se conserva el cambio aplicado como parte del plan y el evento mínimo de resolución según el plazo de auditoría. |
| Contexto temporal de IA | Durante la solicitud, con vencimiento máximo de 24 horas para trabajos que necesiten retomarlo. |
| Exportaciones temporales | Hasta 24 horas desde su creación, con un enlace de descarga de menor duración. |
| Trazas operativas | Hasta 30 días desde el evento. |
| Evidencias de consentimiento y eventos de auditoría | Hasta 180 días para eventos cerrados como punto de partida. Conservar la evidencia mínima de un consentimiento vigente durante el tratamiento asociado. Validar el alcance y el plazo definitivo según la finalidad y las obligaciones aplicables. |
| Copias de seguridad | Ventana rotativa de hasta 35 días desde la creación de cada copia. |

Automatizar vencimientos por categoría y supervisar su ejecución. Las excepciones siguen un proceso de autorización y revisión con responsables identificados.

## Auditoría

Conservar eventos con fecha, actor o referencia interna mínima, acción, recurso, resultado y correlación. Cubrir cambios de consentimiento, denegaciones, accesos privilegiados, aprobaciones, exportaciones y borrados, incluido el resultado por destino. Registrar las salidas a proveedores por categoría de campos, proveedor y decisión de política. Excluir secretos y contenido de conversaciones, sesiones y exportaciones. Proteger el registro contra alteraciones, restringir y auditar su consulta y alertar sobre intentos de acceso cruzado o pedidos de borrado sin completar.

## Referencia normativa argentina

La Ley 25.326 orienta esta propuesta, en particular la calidad y finalidad de los datos (art. 4), el consentimiento y el deber de informar (arts. 5 y 6), el tratamiento de datos sensibles (arts. 7 y 8), la seguridad y confidencialidad (arts. 9 y 10), la cesión y transferencia internacional (arts. 11 y 12), los derechos de acceso, rectificación y supresión (arts. 14 a 16) y la prestación de servicios informatizados por terceros (art. 25). [Texto oficial actualizado de la Ley 25.326](https://www.argentina.gob.ar/normativa/nacional/ley-25326-64790/actualizacion).

Antes de habilitar estos flujos, la revisión jurídica debe determinar la normativa aplicable, las bases para cada finalidad, las condiciones de las transferencias y los plazos para atender solicitudes. Este documento describe controles propuestos y deja la determinación de cumplimiento sujeta a esa revisión y a la verificación de los controles implementados.
