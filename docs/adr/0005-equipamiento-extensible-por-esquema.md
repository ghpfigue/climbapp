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

## Uso en el backend

`EquipmentType` guarda los tipos comunes, cuyo titular es el catálogo, y los propios de cada atleta. Cada versión de su esquema es una fila inmutable de `EquipmentTypeSchemaVersion`, numerada desde 1. La versión vigente valida los registros nuevos y cada registro conserva la versión con la que se validó. `apps.resources.catalog` define los tipos comunes como datos y una migración de datos los carga; registrar un tipo nuevo o publicar otra versión de su esquema no requiere migraciones.

Los esquemas son JSON Schema con un objeto en la raíz y `additionalProperties: false`. Las propiedades numéricas llevan la extensión `x-unit` con una unidad canónica del kernel, como `kg`, `m` o `°`. Un `type: number` exige esa unidad, mientras que un entero sin unidad representa un conteo. Django rechaza los esquemas que no cumplen estas reglas al registrarlos y valida las propiedades de cada registro contra la versión correspondiente, devolviendo un error por cada campo que falla.

`EquipmentItem` es la pieza que un atleta tiene en una ubicación. Antes de validar, Django convierte cada magnitud a la unidad de su `x-unit` y la redondea a seis decimales. Una magnitud se ingresa como número en la unidad canónica o como `{"value": 10, "unit": "mm"}`, y siempre se guarda y devuelve como número. La conversión recorre `properties` e `items` del esquema. Modificar las propiedades o el tipo de una pieza la valida contra la versión vigente; los demás cambios conservan la versión registrada.

### Tipos personalizados

Cada atleta crea, modifica y elimina sus propios tipos en `/api/equipment-types`; solo su titular los ve y los usa, y los tipos comunes son de solo lectura. Django genera el `slug`, de modo que dos atletas pueden usar el mismo nombre. Cambiar el esquema publica otra versión y las piezas existentes conservan la suya. Un tipo con piezas no se puede eliminar.

El esquema de un tipo personalizado lo escribe una persona, así que se limita a un subconjunto de JSON Schema: un objeto plano de propiedades `string`, `number`, `integer`, `boolean` o listas de ellas, con límites, opciones, título y descripción. Quedan fuera las referencias y las expresiones regulares, que podrían provocar descargas externas o validaciones muy costosas. Django completa `$schema`, `type` y `additionalProperties: false` si faltan. Estas propiedades son descriptivas: una regla de planificación no las interpreta hasta que incorpore su significado.
