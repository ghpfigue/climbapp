# Equipamiento y ubicaciones

## Release 1 · Inventario por ubicación

| Concepto | Datos y reglas |
| --- | --- |
| Ubicación | Identificador, titular, nombre, zona horaria IANA, estado, horarios de acceso y excepciones. Representa casa, gimnasio, muro u otra sede. |
| Pieza de equipamiento | Identificador, titular, tipo, ubicación, estado y ventanas de acceso propias si corresponde. Una pieza portátil puede estar asignada a diferentes ubicaciones en intervalos distintos. |
| Características por tipo | JSON validado en Django con un JSON Schema versionado. Ejemplos son cargas discretas en kg, niveles de resistencia con su escala, profundidad de regleta en m y agarres permitidos. Cada registro conserva la versión de esquema con la que se validó. |
| Recurso reservable | Pieza o espacio de uso exclusivo cuya ocupación se confirma en agenda. La disponibilidad horaria y la reserva se verifican por separado. |

El catálogo ofrece tipos comunes y admite entradas personalizadas con su descripción. Los parámetros que intervienen en reglas requieren un esquema interpretable por el núcleo. Una migración incompatible valida los registros convertidos explícitamente. Archivar una ubicación o pieza impide su uso futuro y conserva las referencias históricas.

### Disponibilidad temporal

`AvailabilityWindow` y `AvailabilityException` se asocian a una ubicación o a una pieza de equipamiento, nunca a ambas.

- **Ventana semanal.** Días ISO (1 lunes a 7 domingo), horario `[inicio, fin)` y vigencia opcional con ambas fechas incluidas. Un fin de `00:00` representa el final del día. Una ventana que cruza la medianoche se registra como dos.
- **Excepción.** Rango de días completos, con ambos extremos incluidos, en el que el recurso no está disponible. Tiene prioridad sobre las ventanas. Dos excepciones pueden superponerse porque ambas indican lo mismo.
- **Conflicto.** Dos ventanas del mismo recurso que comparten algún momento de una misma fecha se contradicen sobre su horario. Django rechaza la segunda con HTTP 409 y devuelve las ventanas en conflicto. Las ventanas consecutivas se admiten.

Las fechas y horas son locales y se guardan sin zona. Un recurso sin ventanas no tiene restricciones semanales informadas. Las ventanas de una pieza no se comparan con las de su ubicación al guardarlas: al consultar, el acceso resulta de la intersección de ambas.

### Consulta de recursos disponibles

`available_resources(location, moment)` indica si la ubicación está disponible en un instante y qué piezas se pueden usar en ella. El instante debe incluir su zona y se convierte a la zona horaria del perfil del titular antes de compararlo con días, horarios y vigencias.

- Una ubicación archivada, con una excepción ese día o fuera de sus ventanas no está disponible y no ofrece piezas.
- Una pieza está disponible si lo están su ubicación y ella misma según sus propias ventanas y excepciones.
- Un recurso sin ventanas está disponible, salvo excepciones. Si tiene ventanas pero ninguna está vigente en esa fecha, no está disponible.

La consulta responde por un instante. No verifica que el acceso cubra una sesión completa ni si la pieza está reservada.

## Release 2 · Compatibilidad por sesión

1. Resolver el intervalo y la ubicación elegida a partir de la [agenda](agenda-y-restricciones.md). Para cada ejercicio, consultar sus requisitos obligatorios y opcionales en la versión correspondiente del catálogo.
2. Buscar piezas activas en esa ubicación cuyo acceso, junto con el de la sede, cubra todo el intervalo de uso. Usar el intervalo completo de la sesión si el plan carece de horarios por ejercicio. Si el recurso exige reserva, verificar que esté libre para reservar o que la misma sesión ya lo tenga reservado. Confirmar la ocupación al aplicar el plan de forma atómica.
3. Evaluar cada ajuste prescrito contra valores admitidos por la pieza. Para un requisito obligatorio, resolver todos los atributos y ajustes que deben coexistir en la misma pieza. Una característica obligatoria ausente o de interpretación desconocida impide validar esa combinación. Las características opcionales influyen en la selección y se comprueban cuando la prescripción pretende usarlas.
4. Ante un faltante, informar cuál es y dónde ocurre. Evaluar un ajuste admitido, otro equipo compatible, un cambio de sede o franja, o una [sustitución de ejercicio](planificacion-adaptativa.md#sustitución-de-ejercicios). Cada alternativa vuelve a pasar las reglas de agenda, recursos y plan.

Por ejemplo, una mancuerna que solo admite 8, 10 y 12 kg falla para una prescripción de 9 kg aunque el valor esté dentro del rango. El planificador puede explorar 8 o 10 kg si el estímulo y las reglas de progresión lo permiten, e informar el cambio de carga.

## Verificación por release

- **R1.** Registrar dos sedes, una pieza personalizada y una excepción de acceso. Verificar que una característica de catálogo fuera de su esquema se rechace y que archivar una pieza preserve su referencia en el historial.
- **R2.** Verificar carga discreta, equipo en otra sede, accesos parciales y dos confirmaciones de reserva incompatibles. Solo una confirmación puede ocupar un recurso exclusivo para el mismo intervalo.

Referencias de producto `RF-03.01–02` y `RF-06.01–02`. Decisiones relacionadas en los ADR 0003 y 0005.
