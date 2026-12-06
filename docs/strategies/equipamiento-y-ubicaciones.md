# Equipamiento y ubicaciones

## Release 1 · Inventario por ubicación

| Concepto | Datos y reglas |
| --- | --- |
| Ubicación | Identificador, titular, nombre, zona horaria IANA, estado, horarios de acceso y excepciones. Representa casa, gimnasio, muro u otra sede. |
| Pieza de equipamiento | Identificador, titular, tipo, ubicación, estado y ventanas de acceso propias si corresponde. Una pieza portátil puede estar asignada a diferentes ubicaciones en intervalos distintos. |
| Características por tipo | JSON validado en Django con un JSON Schema versionado. Ejemplos son cargas discretas en kg, niveles de resistencia con su escala, profundidad de regleta en m y agarres permitidos. Cada registro conserva la versión de esquema con la que se validó. |
| Recurso reservable | Pieza o espacio de uso exclusivo cuya ocupación se confirma en agenda. La disponibilidad horaria y la reserva se verifican por separado. |

El catálogo ofrece tipos comunes y admite entradas personalizadas con su descripción. Los parámetros que intervienen en reglas requieren un esquema interpretable por el núcleo. Una migración incompatible valida los registros convertidos explícitamente. Archivar una ubicación o pieza impide su uso futuro y conserva las referencias históricas.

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
