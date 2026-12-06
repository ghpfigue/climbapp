# ADR 0005 · Equipamiento extensible por esquema

## Estado

Aceptado como decisión inicial.

## Contexto

Distintos tipos de equipamiento necesitan atributos distintos. El inventario y las reglas de planificación deben poder interpretar esos atributos de forma consistente a medida que se agregan tipos o evolucionan sus definiciones.

## Decisión

Modelar propiedades comunes, como el identificador y el tipo de equipamiento, como campos relacionales. Guardar los atributos específicos como un objeto JSON que se valida contra un JSON Schema por tipo y versión. Cada registro conserva la versión con la que se validó. Django mantiene los esquemas bajo control de versiones y aplica la validación en cada alta o modificación.

Los esquemas definen los atributos admitidos, sus tipos, los campos obligatorios y las restricciones de forma. Las magnitudes usan las [unidades canónicas](0003-unidades-canonicas.md). Las reglas de planificación interpretan los atributos admitidos de cada tipo y versión. Cuando una regla requiere una capacidad que el sistema todavía no sabe interpretar, el equipamiento queda sin validar para esa regla.

## Alternativas consideradas

- **Modelo relacional por tipo.** Permite restricciones y consultas específicas en la base, pero requiere tablas y migraciones para cambios de atributos.
- **Objeto JSON libre.** Facilita agregar propiedades, pero dificulta distinguir datos incompletos, campos mal escritos y cambios de significado.

## Consecuencias

- Agregar atributos o tipos puede requerir cambios de esquema sin modificar las tablas. Si un tipo interviene en una regla, esa regla debe incorporar su significado.
- Los registros existentes conservan su esquema. Adoptar una versión incompatible requiere una migración explícita con validación de los registros convertidos.
- Las consultas frecuentes sobre atributos específicos pueden necesitar índices o promover esos atributos a campos relacionales.
