# ADR 0004 · Sistemas de grado con mapeos aproximados

## Estado

Aceptado como decisión inicial.

## Contexto

La dificultad de una escalada se registra con escalas propias de cada disciplina, como V o Fontainebleau en búlder. La correspondencia entre escalas puede abarcar varios grados y depende de la tabla de referencia.

## Decisión

Guardar como dato principal la disciplina, el sistema y el grado original. Validar los grados y su orden con un catálogo por sistema. Usar ese orden para comparar grados dentro de la misma disciplina y escala.

Para mostrar una estimación entre escalas de una misma disciplina, usar tablas explícitas por par y dirección de conversión. Cada tabla identifica su versión y fuente. Un mapeo puede devolver un grado aproximado, un rango o indicar que no hay correspondencia disponible. La interfaz identifica la estimación como aproximada y mantiene visible el grado original. Las reglas que requieren un límite exacto usan la escala del grado original y requieren datos comparables en esa escala.

## Alternativas consideradas

- **Índice universal de dificultad.** Simplifica el ordenamiento global, pero atribuye una precisión común a escalas y disciplinas con criterios diferentes.
- **Escalas independientes sin estimaciones.** Conserva toda la información original y evita mantener tablas, pero dificulta interpretar un grado desde una escala familiar.

## Consecuencias

- Actualizar una tabla puede cambiar una estimación sin alterar los grados registrados. Si se guarda una estimación, se guarda también la versión de la tabla que la produjo.
- Las tablas requieren curación y cobertura explícita. Una consulta entre escalas puede devolver un rango o quedar sin estimación.
- El orden de los grados y los códigos válidos se definen por sistema. La comparación alfabética de las etiquetas queda fuera de las reglas de dificultad.
