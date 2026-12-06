# Agenda y restricciones duras y blandas

## Release 1 · Captura y resolución de agenda

Registrar una agenda semanal en hora local con zona IANA y vigencia. Admitir ventanas disponibles, sedes por franja, máxima duración aplicable y actividades como escalada, entrenamiento, otros deportes, descanso y compromisos. Las excepciones por fecha pueden agregar, cerrar o reemplazar franjas. Al expandir la semana para un horizonte concreto, cada excepción explícita tiene prioridad sobre su ocurrencia semanal. Cambiar una ocurrencia fija requiere una edición explícita de la persona autorizada.

Recurrencia y flexibilidad son atributos independientes. Una sesión habitual puede ser flexible y una salida única puede ser fija. Una actividad fija conserva su intervalo y su ubicación registrada. Los usos de entrenamiento de esas actividades se tienen en cuenta en la carga del plan cuando hay datos para estimarlos.

Usar intervalos `[inicio, fin)` con comienzo incluido y fin excluido. Dos franjas que solo comparten un extremo pueden ser consecutivas. Conservar la hora local y zona para recurrencias y comparar ocurrencias concretas como instantes UTC. Para una hora ambigua o inexistente por cambio de huso, pedir que se aclare el desplazamiento o se elija otra hora al resolver la ocurrencia.

| Clase | Ejemplos | Efecto |
| --- | --- | --- |
| Dura de seguridad o contractual | Restricción de movimiento, regla de progresión configurada, cierre de sede, equipo reservado por otra actividad | Excluir candidatos incompatibles. Aplicar la fuente vigente. |
| Dura definida por la persona | Compromiso fijo, descanso obligatorio, franja cerrada, sede excluida, duración máxima, ejercicio excluido | Excluir candidatos incompatibles. Los cambios se registran como decisiones explícitas en la fuente. |
| Blanda | Preferencia horaria, sede habitual, descanso preferido, preferencia de ejercicio | Ordenar candidatos viables. Mostrar el impacto si se cede en una preferencia. |

Cada restricción registra tipo, alcance (por ejemplo, fecha, sesión, sede o movimiento), vigencia y origen. Cuando coinciden varias restricciones duras, se cumplen en conjunto. Entre topes de duración aplicables rige el menor. Una preferencia queda subordinada a una obligación, aunque comparta el mismo alcance.

## Release 2 · Uso en el planificador

- Construir las ventanas candidatas por sede intersectando disponibilidad personal y acceso a la ubicación y recursos. Descontar intervalos ocupados por actividades fijas y descansos obligatorios. Una actividad flexible requiere una propuesta explícita si se quiere mover.
- Calcular el tiempo necesario de la sesión incluyendo preparación, bloques de trabajo, descansos y transiciones prescritas. Exigir que quepa completa en una ventana y dentro del tope aplicable. Una reserva exclusiva añade su propia comprobación de ocupación al confirmar.
- Pasar al [planificador](planificacion-adaptativa.md) ventanas factibles, restricciones con referencias y preferencias ordenadas. Distinguir una agenda sin ventanas disponibles de una agenda sin informar. Ante disponibilidad desconocida, pedir la aclaración necesaria para confirmar la franja.

## Verificación por release

- **R1.** Registrar una actividad ocasional fija y otra semanal flexible, editar una ocurrencia por fecha y comprobar su efecto en la vista semanal.
- **R2.** Una excepción cierra la única franja habitual y la próxima franja dura menos que la sesión. El planificador reporta ambos límites con sus fechas, conserva las actividades fijas y considera una sesión más corta solo si respeta su objetivo y las reglas vigentes.

Referencias de producto `RF-04.01–03` y `RF-08.02–03`.
