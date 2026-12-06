# ADR 0007 · Abstracción de proveedores LLM

## Estado

Aceptado como decisión inicial.

## Contexto

Los proveedores de modelos difieren en sus API, formatos de respuesta y manejo de errores. La generación de un plan necesita un contrato estable aunque cambien el proveedor o el modelo.

## Decisión

Definir dentro de FastAPI una interfaz de generación que reciba la solicitud y devuelva un candidato en el formato común o un error tipificado. Cada proveedor tiene un adaptador responsable de su autenticación, sus parámetros, la traducción del resultado y el mapeo de errores, incluidos tiempo de espera, límite de uso y respuesta inválida.

Seleccionar proveedor y modelo por configuración del servicio. Mantener el contrato con Django independiente de la API de cada proveedor. Registrar el proveedor y modelo usados para diagnóstico. La selección de proveedores habilitados y sus capacidades queda explícita en la configuración. Cualquier cambio de proveedor para un mismo flujo requiere verificar que cumpla el contrato y preserve el manejo autorizado de datos.

## Alternativas consideradas

- **Usar el SDK del proveedor directamente en la lógica de generación.** Tiene menor costo inicial, pero dispersa las decisiones del proveedor por el flujo y encarece el cambio.
- **Adoptar una pasarela multiproveedor como dependencia central.** Reutiliza integraciones, pero agrega una dependencia operativa y condiciona las capacidades disponibles a esa pasarela.

## Consecuencias

- Cambiar el proveedor requiere configuración y un adaptador compatible. El flujo de Django conserva el mismo contrato y aplica la [validación determinística](0006-validacion-deterministica-de-planes.md).
- Cada adaptador requiere pruebas de contrato para resultados válidos, errores y respuestas mal formadas.
- El contrato común estandariza el intercambio. La calidad, la latencia y el costo siguen dependiendo del modelo elegido.
