# ADR 0006 · Validación determinística de planes

## Estado

Aceptado como decisión inicial.

## Contexto

Una propuesta generada puede tener una estructura válida y aun así incluir referencias inexistentes, equipamiento no disponible o una programación incompatible con las restricciones registradas. El resultado de aceptar un plan debe ser explicable y repetible.

## Decisión

Validar en Django los planes generados y los planes creados o editados manualmente antes de guardarlos como utilizables. Primero validar su estructura. Luego aplicar reglas de dominio sobre un contexto explícito que incluye los datos relevantes de disponibilidad, equipamiento y restricciones del perfil. Usar los datos autorizados y vigentes al confirmar el guardado. Si cambia un dato relevante desde la generación, volver a evaluar el candidato con el contexto actualizado.

El mismo plan, contexto y versión de reglas producen el mismo resultado. Si una regla depende del tiempo, recibe la fecha o el instante de referencia como entrada. El validador devuelve códigos de error y los campos afectados. Django rechaza la confirmación de un candidato inválido y conserva el plan vigente, si existe.

## Alternativas consideradas

- **Validación por un segundo llamado al LLM.** Puede evaluar descripciones abiertas, pero agrega costo y latencia y puede variar para las mismas entradas.
- **Validación estructural en FastAPI.** Detecta fallas de formato cerca de la generación, pero no cubre reglas que dependen del estado vigente y del control de acceso en Django.

## Consecuencias

- Todos los flujos aplican las mismas reglas y pueden explicar los rechazos con errores comprobables.
- Los cambios en las restricciones requieren actualizar las reglas y probar casos válidos, inválidos y de borde.
- La cobertura se limita a las restricciones expresadas como reglas. Registrar la versión de reglas aplicada permite identificar qué conjunto se usó al aceptar un plan.
