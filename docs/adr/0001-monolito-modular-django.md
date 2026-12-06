# ADR 0001 · Monolito modular Django

## Estado

Aceptado como decisión inicial.

## Contexto

La aplicación necesita compartir reglas y datos entre perfiles, equipamiento y planificación. En esta etapa conviene poder cambiar esos límites y mantener la consistencia de las operaciones con un despliegue sencillo del núcleo.

## Decisión

Implementar el núcleo como un monolito Django, organizado en módulos de dominio. Cada módulo es dueño de sus modelos, migraciones y reglas. Si otro módulo necesita realizar una operación sobre esos datos, usa la interfaz del módulo propietario para que se apliquen las mismas reglas en todos los flujos. Los módulos comparten la base de datos de Django y pueden participar en una misma transacción cuando una operación requiere actualizar más de un dominio.

La generación mediante IA se ejecuta en el servicio definido en el [ADR 0002](0002-servicio-ia-fastapi.md). Django conserva la autoridad sobre los datos y los planes guardados.

## Alternativas consideradas

- **Aplicación Django con un único módulo.** Reduce la estructura inicial, pero hace más difícil identificar qué parte del código puede cambiar un dato y qué reglas debe aplicar.
- **Microservicios por dominio.** Permiten desplegar y escalar cada dominio por separado a cambio de contratos remotos, observabilidad distribuida y coordinación para las operaciones que cruzan dominios.

## Consecuencias

- El núcleo se desarrolla y despliega como una unidad. También se escala y se revierte como una unidad.
- Las transacciones compartidas facilitan la consistencia, aunque las dependencias entre módulos requieren revisión para evitar ciclos y escrituras que eludan las reglas del módulo propietario.
- Los límites de dominio se pueden ajustar dentro del repositorio a medida que aparezcan casos de uso reales.
