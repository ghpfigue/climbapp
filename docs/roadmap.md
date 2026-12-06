# Roadmap de ClimbApp

ClimbApp empieza como una PWA en español para el uso personal de una persona adulta en Argentina. Desde Release 1 los datos quedan aislados por cuenta. El MVP se completa cuando Release 1, 2 y 3 cumplen sus criterios de salida. La apertura pública, la facturación y las funciones sociales quedan fuera del MVP.

La secuencia sigue el PRD de CLIM-2 (`e762210`), el modelo de dominio de CLIM-3 (`8cfe0f1`) y los ADR de CLIM-4 (`3c345c2`). Los identificadores `RF` y `RNF` remiten al PRD. Las decisiones que condicionan cada fase tienen un responsable y una recomendación en [Preguntas abiertas](open-questions.md).

## Fundaciones

**Entregable.** Base de desarrollo y despliegue para el núcleo modular Django y PostgreSQL y la PWA Vue. Definir los límites y contratos de los módulos, la titularidad de datos, las unidades canónicas, la procedencia y el versionado de registros históricos. Preparar migraciones, configuración por entorno y los primeros casos de prueba con datos ficticios. La integración operativa del servicio FastAPI se incorpora en Release 2.

**Criterios de salida**

- Desde un checkout limpio, el equipo puede iniciar el entorno local, aplicar migraciones y comprobar la comunicación entre la PWA y el núcleo sin credenciales externas.
- CI ejecuta los chequeos de formato y las primeras pruebas de API y persistencia. Los ejemplos de contrato establecen cómo viajan titularidad, unidades y procedencia.
- El entorno de prueba se despliega con configuración reproducible, secretos fuera del repositorio y un respaldo de datos ficticios que se puede restaurar. El equipo acuerda la base operativa antes de aprovisionar infraestructura. [PA-01](open-questions.md#pa-01--entorno-del-piloto)

## Release 1 · Registro y planificación manual

**Entregable.** Alta privada de personas adultas, perfil y objetivos, evaluación inicial manual, inventario por lugar, disponibilidad semanal y excepciones, catálogo de ejercicios con métricas configurables, planes manuales con plantillas y ciclos, y registro de escalada, entrenamiento y otras actividades. Historial y resúmenes básicos con IA desactivada. Cubre los RF de Release 1 y RNF-01–07 y RNF-12.

**Dependencia.** Fundaciones habilita el entorno y los contratos. Resolver [PA-02 a PA-04](open-questions.md#pa-02--alta-y-elegibilidad-adulta) antes de comprometer los flujos afectados.

**Criterios de salida**

- Una persona adulta habilitada puede iniciar sesión, configurar metas y capacidades aunque falten datos, cargar equipamiento y definir agenda, excepciones y compromisos fijos. Una persona menor de edad o con elegibilidad sin confirmar queda bloqueada.
- Con IA desactivada, la persona arma un plan manual por ciclos, guarda una plantilla, registra series e intentos de búlder y deportiva, y carga otra actividad. El sistema conserva el grado y la escala originales (Fontainebleau y francesa) y separa la prescripción vigente al ejecutar de los resultados reales. Una prescripción manual inválida no queda disponible para uso.
- En escritorio y móvil, la persona puede filtrar su historial y comparar lo planificado con lo realizado. En móvil recupera un borrador de sesión después de recargar la PWA. Los flujos principales funcionan en español, con unidades métricas y zona horaria local por defecto, y se verifican la navegación por teclado y los errores de formulario.
- Con dos cuentas de prueba se verifica el aislamiento de lecturas, escrituras y exportaciones. Se comprueba que retirar el consentimiento detiene el procesamiento correspondiente y que el acceso, la corrección, la exportación y el borrado cumplen la política aprobada, incluidos los respaldos. Se verifica el cifrado, la auditoría y una restauración y se deja documentada la protección de datos del piloto.

## Release 2 · Planificación inteligente

**Entregable.** Incorporación asistida, propuestas de planes progresivos, sustituciones y adaptaciones explicadas, evaluaciones físicas comparables, análisis de adherencia y flujos de entrenador y planificador. Django autoriza las operaciones y valida las propuestas antes de activar cambios. FastAPI genera candidatos por contrato interno autenticado. Incluye los RF de Release 2 y RNF-08–11, además de los controles aplicables de Release 1.

**Dependencia.** Release 1 aporta el historial, los recursos, la agenda y las prescripciones. Resolver [PA-05 a PA-08](open-questions.md#pa-05--reglas-de-progresión-y-perfil-incompleto) antes de comprometer los componentes afectados y usar las definiciones aprobadas en las pruebas de salida.

**Criterios de salida**

- Con un perfil de prueba que tenga un día fijo de escalada, restricciones físicas, equipamiento limitado y una duración máxima, la persona obtiene una propuesta que respeta esos datos. Ante un cambio de agenda o equipamiento, recibe una alternativa viable explicada o una indicación del impedimento. Con capacidades incompletas, el sistema explicita qué información falta.
- Una propuesta que incumple una regla devuelve errores accionables, acota los reintentos de corrección y queda bloqueada para activación. La confirmación revalida con el contexto vigente. Un cambio aprobado crea una revisión trazable y conserva las prescripciones vinculadas a ejecuciones anteriores.
- La persona registra evaluaciones de referencia y seguimiento, puede comparar resultados equivalentes e identifica diferencias de protocolo o unidad que limitan la comparación. El análisis de adherencia muestra sus registros de origen y las lagunas que afectan la interpretación.
- Las pruebas de contrato cubren OpenAI, Anthropic y Ollama, incluidas respuestas mal formadas, indisponibilidad y límites. Sin consentimiento externo se verifica que no se transmiten datos a ningún proveedor externo y se usa un modelo local autorizado o se informa la indisponibilidad. Se verifican el aislamiento por cuenta y el rechazo de llamadas de servicio o herramientas sin autorización.
- La suite de evaluación pasa los umbrales aprobados de seguridad, validez y calidad. Se comprueba que bloquea recomendaciones inseguras y que las trazas redactadas permiten verificar versiones, resultados de validación, consumo, límites y alertas de gasto.

## Release 3 · Coaching integrado

**Entregable.** Registro de comidas, recetas y recuperación, interpretación de comidas en lenguaje natural, composición nutricional con fuentes y estimaciones de energía. Los flujos de nutrición y recuperación aportan señales a las propuestas de entrenamiento. Incluye los RF de Release 3 y amplía las verificaciones de privacidad, seguridad y evidencia al nuevo alcance.

**Dependencia.** Releases 1 y 2 aportan actividad, entrenamiento, validación, consentimiento y mecanismos de aprobación. Resolver [PA-09 a PA-11](open-questions.md#pa-09--fuentes-alimentarias-y-datos-de-argentina) antes de comprometer los componentes afectados.

**Criterios de salida**

- La persona describe una comida en lenguaje natural, resuelve coincidencias o cantidades ambiguas y confirma antes de guardar. Puede cargar un alimento de etiqueta y reutilizar una receta. Las fuentes habilitadas cuentan con revisión de sus condiciones y los resultados conservan su procedencia.
- Los totales a partir de porciones y composición versionada coinciden con los cálculos de referencia. Los nutrientes faltantes se muestran como desconocidos. Los balances diarios y semanales explican sus supuestos, marcan la incertidumbre y cuentan una sola vez una actividad presente en más de un registro o componente del gasto.
- La persona registra un check-in y puede ver las señales de recuperación, la carga y los datos faltantes. Una recomendación que combina entrenamiento, ingesta y recuperación explica sus datos y su efecto esperado. Una propuesta de cambio pasa los mismos controles de validación, aprobación y versionado de Release 2.
- Se verifica el aislamiento de nutrición y recuperación entre cuentas y el cumplimiento del consentimiento. Las evaluaciones cubren ambigüedad alimentaria, composición incompleta, duplicación de actividad, restricción calórica extrema y ajustes incompatibles con señales de dolor o fatiga.

## Post-MVP

**Candidatos.** Recuperación de conocimiento especializado (RAG), importaciones de registros de escalada y wearables, sincronización offline completa, aplicaciones nativas, analítica y recuperación avanzadas y coaching proactivo.

**Criterios de salida por incremento**

- Producto selecciona el incremento con evidencia del uso del MVP y acuerda un resultado verificable antes de iniciarlo. [PA-12](open-questions.md#pa-12--primer-incremento-post-mvp)
- Para una integración externa, se verifica acceso, derechos, procedencia y deduplicación si reingresa un registro. Para RAG, se verifica que el corpus está autorizado y que cada cita lleva a la fuente y respalda la afirmación. Para otros incrementos, se demuestra el flujo priorizado con su prueba de aceptación acordada.
- El incremento mantiene los controles de aislamiento, consentimiento y seguridad aplicables y pasa las regresiones de los flujos del MVP que modifica.
