# ADR 0003 · Unidades canónicas

## Estado

Aceptado como decisión inicial.

## Contexto

Las personas pueden ingresar y consultar medidas en distintas unidades. Las reglas de planificación necesitan comparar medidas equivalentes con la misma precisión, independientemente de cómo se ingresaron o se muestran.

## Decisión

Almacenar, intercambiar entre servicios y evaluar las medidas del dominio en unidades canónicas. Usar metros para longitud, kilogramos para masa, segundos para duración y grados sexagesimales para ángulos. Cada contrato explicita la unidad de sus campos. Las magnitudes adicionales deben declarar su unidad canónica al incorporarse al dominio.

Convertir las entradas desde su unidad explícita antes de validar las reglas del dominio y convertir las salidas a la unidad de presentación al mostrarlas. Usar representación decimal para las medidas y definir por campo la precisión y el redondeo de almacenamiento. Aplicar el redondeo de presentación sin modificar el valor persistido. Una unidad desconocida o incompatible con la magnitud produce un error de validación.

## Alternativas consideradas

- **Conservar cada valor en la unidad de origen.** Preserva la representación ingresada, pero obliga a convertir en cada comparación, consulta o cálculo.
- **Normalizar según la preferencia de cada persona.** Simplifica algunas vistas, pero hace que un cambio de preferencia afecte los datos existentes o requiera conversiones adicionales.

## Consecuencias

- Las reglas y los intercambios internos usan una sola escala por magnitud. Las interfaces deben identificar la unidad de entrada y aplicar la conversión correspondiente.
- La precisión de cada campo y las conversiones necesitan pruebas con valores límite, equivalencias y redondeos.
- Los grados de dificultad se rigen por su propio modelo, según el [ADR 0004](0004-sistemas-de-grado.md).

## Uso en el backend

`shared_kernel.measurements.Quantity.from_value` recibe un `Decimal`, un entero o una cadena decimal, y una unidad explícita. Por defecto, normaliza lb a kg, min a s y kJ a kcal con los factores exactos 1 lb = 0,45359237 kg, 1 min = 60 s y 1 kcal = 4,184 kJ. Para un campo de alimentos que almacena en gramos, se indica `canonical_unit="g"`. Los milímetros se conservan salvo que el campo indique `canonical_unit="m"`. Los campos que reciben entradas de usuario pueden explicitar siempre su unidad canónica para rechazar entradas de otra magnitud. Una unidad desconocida o incompatible produce `UnsupportedUnitError`.

Cada campo indica sus decimales de almacenamiento con `decimal_places` y elige la precisión de presentación al llamar a `Quantity.to`. En ambos casos, los empates se redondean al par. La ida y vuelta acumula hasta media unidad del último decimal de almacenamiento, convertida a la escala de salida, más media unidad del último decimal de presentación. Por ejemplo, con seis decimales canónicos se pueden recuperar entradas en lb, min y kJ de hasta tres decimales al presentarlas con esa misma precisión.

`Measurement.as_storage()` entrega el decimal en la unidad canónica del campo y la cadena de procedencia. Un campo que admite nulos puede persistir ese par directamente. Si la cantidad está ausente, entrega `None` y `unknown`. Si se conoce el valor, se conserva incluso cuando es cero o su origen es incierto. El contrato de procedencia está en el [modelo de dominio](../domain-model.md#convenciones-del-modelo-de-datos). `canonical_unit(unit)` resuelve una unidad que se almacena tal cual, como `kg` o `m`, y rechaza con `UnsupportedUnitError` las que solo sirven para ingresar o presentar datos, como `lb`.
