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
