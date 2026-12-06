# ADR 0008 · Autenticación servicio a servicio

## Estado

Aceptado como decisión inicial.

## Contexto

El servicio de IA recibe datos de planificación y cada llamado puede consumir recursos externos. La red interna por sí sola no identifica al servicio que llama ni autoriza la operación.

## Decisión

Django llama a FastAPI por HTTPS con un token de acceso firmado, de corta vigencia y emitido para su identidad de servicio. Usar JWT con firma asimétrica emitido por un emisor de confianza administrado en el despliegue. Django obtiene el token mediante su identidad de servicio. FastAPI valida la firma con claves públicas del emisor y un algoritmo permitido configurado, el emisor, la audiencia del servicio de IA y la vigencia. Luego comprueba que la identidad y los permisos del token habiliten la operación solicitada.

Django autentica a la persona y autoriza el acceso a sus datos antes de preparar la solicitud. FastAPI autentica la identidad de Django y rechaza las llamadas con credenciales inválidas o permisos insuficientes antes de iniciar la generación.

## Alternativas consideradas

- **Clave compartida de larga vigencia.** Es simple de provisionar, pero ofrece un período de exposición mayor ante una filtración y exige coordinar la rotación del secreto.
- **TLS mutuo.** Identifica a los extremos en el transporte, a cambio de operar certificados de cliente y mapear esas identidades a permisos de aplicación.

## Consecuencias

- El despliegue necesita emitir tokens para la identidad de Django, proveer las claves de verificación a FastAPI y contemplar la rotación y la sincronización de relojes.
- FastAPI puede verificar la firma con las claves vigentes sin consultar al emisor para cada llamada. La emisión y renovación siguen siendo necesarias para mantener el acceso.
- Los registros operativos pueden identificar al servicio llamante y el resultado de autorización. Los tokens quedan fuera de los registros.
