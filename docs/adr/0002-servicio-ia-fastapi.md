# ADR 0002 · Servicio de IA separado en FastAPI

## Estado

Aceptado como decisión inicial.

## Contexto

La generación de propuestas depende de modelos externos con latencias y fallas distintas a las del núcleo. Para generar una propuesta, la IA necesita parte del contexto de planificación y debe respetar el control de acceso que ejerce Django sobre esos datos.

## Decisión

Ejecutar la generación en un servicio FastAPI separado. Django lo llama mediante una API interna con contratos versionados y le envía el contexto mínimo de una solicitud previamente autorizada. FastAPI carece de credenciales, permisos y conectividad a la base de datos de Django. Si cambia el contexto requerido, se modifica el contrato y Django prepara los datos permitidos.

FastAPI devuelve un candidato estructurado o un error. Django aplica la [validación determinística](0006-validacion-deterministica-de-planes.md) y controla la persistencia. El llamado usa la [autenticación servicio a servicio](0008-autenticacion-servicio-a-servicio.md).

## Alternativas consideradas

- **Generación dentro de Django.** Evita una comunicación de red interna, pero comparte el despliegue y los recursos del núcleo con las dependencias de generación.
- **Servicio separado con acceso de lectura a la base.** Simplifica algunas consultas de contexto a costa de acoplar el generador al esquema y ampliar los datos a los que puede acceder.

## Consecuencias

- La generación se puede desplegar y escalar de forma independiente. Su operación agrega un servicio y una llamada de red.
- Las solicitudes a IA necesitan un tiempo límite y un resultado de error que Django pueda manejar. Ante un fallo de generación, Django conserva el estado previo del plan.
- Los cambios incompatibles del contrato requieren coordinar las versiones de ambos servicios.
