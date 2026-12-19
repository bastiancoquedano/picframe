# Especificación 004 · Selección conservadora de fotos de carrera

**Fecha** 17 de diciembre de 2026 · **Estado** Clarificación completada. Validación fotográfica pendiente

El fotógrafo quiere revisar menos tomas repetidas y conservar la oportunidad de entregar al menos una foto de cada corredor. Apartar significa excluir de la selección propuesta. Todos los originales permanecen intactos.

## Clarifications

### Session 2026-12-17

- Q: ¿Qué tan parecidas deben ser dos fotografías para apartar una? → A: Opción A, conservadora. Solo se apartan tomas prácticamente idénticas. Se conserva cada zancada distinta al comparar por similitud.
- Q: ¿Puede una foto de otra pasada sustituir un parpadeo? → A: Opción B. Solo sirve otra toma utilizable con ojos abiertos del mismo corredor y del mismo momento. Compartir ráfaga no basta.
- Q: ¿Cuándo apartar una foto grupal por parpadeo? → A: Opción B. Solo con otra toma equivalente en la que los mismos integrantes salgan bien y todos tengan los ojos abiertos.
- Q: ¿Cómo tratar los ojos ocultos por lentes, jockey o sombras? → A: Opción A. Omitir la evaluación ocular cuando no se vean claramente, sin revisión por ese solo motivo. Mantener la comparación de tomas casi idénticas.
- Q: ¿Cómo aprobar los resultados? → A: Opción B. Mostrar los descartes, permitir restaurarlos individualmente y aprobar todo el lote con un clic, sin exigir revisión foto por foto.

## Escenarios de usuario y pruebas

### Historia 1 — Elegir la mejor toma casi idéntica (P1)

Como fotógrafo quiero comparar solo las diferencias que importan al corredor. Esta etapa se puede probar por separado con ráfagas ya clasificadas a mano.

1. Dadas tres tomas equivalentes con ojos abiertos, al seleccionar se conserva la más nítida en el protagonista y se vinculan las otras dos con ella.
2. Si cambia la zancada, el saludo, la expresión, el encuadre de forma apreciable o aparece otro corredor, se conservan los momentos distintos aunque coincidan fondo y ropa.
3. Si A se parece a B y B a C, pero A y C son diferentes, B no justifica descartar A y C. Cada toma apartada requiere comparación directa con la elegida.
4. En una ráfaga con ojos abiertos, 001 y 002 muestran la pierna derecha adelante con movimiento mínimo e igual calidad, 003 muestra ambos pies en el aire y 004 y 005 muestran la pierna izquierda adelante, con mayor nitidez en 005. Se conservan 001, 003 y 005. Se apartan 002 en favor de 001 y 004 en favor de 005.

### Historia 2 — Proteger al corredor con una sola foto (P1)

Como fotógrafo quiero apartar los parpadeos solo cuando puedo ofrecer una alternativa. Prueba independiente con retratos de una misma persona y de corredores parecidos.

1. Con una única foto de ojos cerrados se conserva. Con dos momentos distintos y ambos con ojos cerrados se conservan ambos. Si son casi idénticos se aplica la historia 1.
2. Si el corredor saluda con ojos cerrados en el km 3 y corre con ojos abiertos en el km 7, se conservan ambas. Si otra toma del mismo saludo en el km 3 muestra los ojos abiertos y es utilizable, se aparta la del parpadeo.
3. En una ráfaga equivalente, una foto utilizable con ojos abiertos gana frente a otra más nítida con ojos cerrados. Una alternativa ilegible o con el rostro tapado no basta.
4. Dos personas con igual camiseta no bastan para confirmar identidad. Ante dudas sobre quién aparece, conservar sin pedir revisión. Entrecerrar los ojos al sol no prueba un parpadeo.
5. Con dos fotos prácticamente idénticas de un corredor con lentes oscuros, conservar la más nítida sin evaluar los ojos. Con otra zancada, conservar ambas sin revisión por los lentes. Aplicar lo mismo cuando un jockey o la sombra impidan ver los ojos.
6. Si en una alternativa grupal un integrante tiene los ojos ocultos, esa toma no confirma que todos estén con los ojos abiertos. No usarla para apartar por parpadeo.

7. En una ráfaga normal–saludo–normal, conservar el saludo aunque sea la única toma con ojos cerrados. Solo otra toma equivalente del saludo puede sustituirla.

### Historia 3 — Comprobar y revertir (P1)

Como fotógrafo quiero ver la razón de cada decisión antes de aceptarla. Prueba independiente con una selección propuesta y sus alternativas.

1. Al revisar un descarte se muestran juntas la foto apartada y su alternativa final, con el motivo. Restaurar la primera la incluye sin quitar la segunda.
2. Si la alternativa deja de estar disponible se reincorporan las fotos que dependían de ella hasta comprobar otra alternativa válida.
3. En tres tomas equivalentes del mismo trío, todos salen bien con ojos abiertos en 001, uno parpadea en 002 y dos en 003. Conservar 001 y vincular ambos descartes directamente a 001.
4. Si en 001 otro corredor sustituye a un integrante, 001 ya no sirve de reemplazo para 002 ni 003. Conservar las tres si los parpadeos son distintos. Tampoco sustituir una foto de grupo combinando retratos individuales.
5. Con 2.900 fotos legibles y 400 propuestas para apartar, se muestran 2.500 incluidas. Al restaurar una pasan a 2.501 incluidas y 399 apartadas. Un clic aprueba el lote completo sin abrir cada miniatura. Aprobar no inicia la copia.

### Casos límite

- Un lote vacío termina sin descartes. Una entrada ilegible se informa individualmente y nunca sirve de reemplazo.
- Cancelar deja el resultado identificado como incompleto. Ninguna propuesta parcial se aplica automáticamente.
- Si una toma vendida aparece entre las apartadas en la prueba, el fotógrafo revisa el motivo antes de aceptar esta etapa.

## Requisitos

### Requisitos funcionales

- **RF-01** Analizar localmente el lote JPG/JPEG explícitamente elegido, sin alterar originales, encuadre, color ni resolución. Mostrar progreso y permitir cancelar.
- **RF-02** Usar únicamente dos motivos de descarte propuesto, casi idéntica u ojos cerrados. La nitidez solo sirve para comparar alternativas. No imponer cuotas ni límites por corredor.
- **RF-03** Solo considerar intercambiables tomas prácticamente idénticas de los mismos protagonistas, con la misma fase de zancada, gesto y composición. Admitir movimientos mínimos que no cambien la postura. La proximidad temporal por sí sola nunca basta. Si los ojos no se ven claramente en alguna de las tomas comparadas, omitir el criterio ocular para ese protagonista en ambas. Preferir ojos abiertos comprobados cuando sean evaluables, luego nitidez del protagonista y después menor obstrucción. En empate de calidad entre equivalentes confirmadas, conservar la primera por orden de captura y luego por nombre y ruta.
- **RF-04** Para apartar por parpadeo exigir cierre claro y otra toma utilizable y conservada del mismo momento con el mismo protagonista y ojos abiertos. Exigir la misma fase de zancada, postura, gesto, expresión salvo el parpadeo y composición equivalente. Compartir ráfaga no basta. En grupos exigir una sola toma equivalente con exactamente los mismos integrantes, todos con rostros visibles, reconocibles, enfocados y ojos abiertos. Otra pasada nunca sirve de alternativa. Si cambian los integrantes, conservar. Ante dudas de continuidad o identidad, conservar la foto completa sin pedir revisión. Los ojos ocultos o no evaluables no cuentan como abiertos ni cerrados. Su falta de visibilidad por sí sola no causa descarte ni revisión y no impide aplicar RF-03. Si los ojos son visibles pero el cierre es dudoso, conservar sin pedir revisión.
- **RF-05** Comprobar la selección final en conjunto. Cada descarte debe tener una alternativa directamente conservada que cubra a todos los protagonistas afectados. Prohibir referencias circulares o a descartes. Revalidar tras cambios y restaurar ante dudas.
- **RF-06** Mostrar por archivo una categoría exclusiva entre conservar, revisar, apartar y error. Incluir revisión por defecto. Mostrar miniaturas de los descartes con comparación y recuperación individual. Actualizar los totales al restaurar. Permitir aprobar el lote completo en un clic sin revisar cada foto. Un cambio posterior invalida la aprobación. Conciliar totales sin contar dos veces una foto. Un error no interrumpe el resto.
- **RF-07** Iniciar en simulación. Solo tras aprobar el lote y solicitar la exportación, copiar la selección sin cambios a un destino separado, sin sobrescrituras ni reingreso al lote. Informar fallos y permitir recuperar descartes desde originales.

- **RF-08** Exigir para ambos motivos continuidad de captura, correspondencia única de cada protagonista por trayectoria y aspecto compatibles y el mismo conjunto de integrantes. Si falta evidencia, hay cruces ambiguos, empate o ausencia de detecciones, conservar sin pedir revisión y registrar la causa. Si cambia el grupo, conservar.
- **RF-09** Mantener un registro local por entrada según el contrato de selección, incluso en cancelaciones y errores. Permitir reconstruir la propuesta, las correcciones y el resultado sin alterar los originales.

### Entidades principales

- **Lote**. Conjunto de fotos de una carrera elegido para una sesión.
- **Protagonista**. Corredor o integrante de un grupo fotografiado. Un transeúnte de fondo no define por sí solo el motivo de la toma.
- **Decisión**. Estado por foto, motivo, alternativa conservada cuando corresponda y corrección manual del fotógrafo.

## Criterios de éxito

### Resultados medibles

Validar primero con 30–50 fotos privadas etiquetadas manualmente antes de ver las propuestas. Incluir ejemplos positivos de ambos motivos, fotos únicas, grupos, gafas, camisetas similares, empates y cambios de zancada. Registrar por motivo aciertos, descartes incorrectos, omisiones y tiempo de revisión. Estas son metas de prueba, aún sin mediciones.

- **CE-01** Cero corredores de referencia sin cobertura y cero fotos únicas apartadas en la muestra.
- **CE-02** En el conjunto de casos inequívocos, elegir la toma esperada en cada ráfaga y apartar cada parpadeo con alternativa válida del mismo momento según RF-04. Cero descartes por parpadeo basados en otra pasada, cambios de integrantes o alternativas donde alguien aún parpadea. Cero descartes de momentos diferentes por similitud. Cero descartes o revisiones motivados únicamente por ojos ocultos. Verificar que la pareja de duplicados con lentes conserve solo la toma más nítida.
- **CE-03** El 100 % de los descartes permite comprobar su motivo, ver una alternativa final y restaurar la toma. Repetir tras retirar la alternativa. Verificar que el ejemplo de 2.900 fotos se aprueba con una sola acción y exporta exactamente las 2.501 incluidas al solicitarlo.
- **CE-04** En lotes completos las cuatro decisiones suman el inventario. Al cancelar se suman también las pendientes sin decisión. Cero originales alterados y copias idénticas al original. Probar también cancelación, nombres repetidos y un archivo dañado.
- **CE-05** Antes de ampliar funciones, registrar la evaluación del fotógrafo en una carrera real, incluyendo cuántas fotos vendidas identificables quedaron fuera y por qué. Un descarte incorrecto requiere corrección y repetición de la prueba.

- **CE-06** Antes de habilitar descartes oculares, evaluar una muestra privada independiente con al menos diez parpadeos sustituibles y diez casos protegidos, incluidos grupos, oclusiones, fotos únicas y gestos distintos. Exigir cero falsos descartes y detectar todos los parpadeos inequívocos sustituibles de esa muestra. Una muestra incompleta o sin positivos no permite activar la regla.
- **CE-07** El 100 % de las entradas tiene registro auditable. Verificar una restauración, un error, una cancelación y una exportación parcial sin perder la propuesta inicial.
- **CE-08** Medir en el M4 de 16 GB con 2.900 JPEG. Objetivos provisionales de ingeniería para el análisis automático local: mediana de tres ejecuciones de hasta 30 minutos y máximo de 8 GiB de memoria residente del proceso en cada ejecución. Informar desviaciones sin relajar las protecciones. No son mediciones ni condiciones de descarte.

## Supuestos y límites

La cobertura se evalúa dentro de un lote. Se prioriza conservar de más. La comparación humana sirve de referencia, sin presumir que cada foto previamente publicada era buena. La prueba con ventas depende de poder identificar los archivos vendidos. Los resultados y las fotos privadas quedan fuera del repositorio.

Quedan fuera el descarte independiente por desenfoque, la lectura de dorsales, la edición, los cambios al reencuadre, la integración con Lightroom y la publicación. Esta especificación no modifica los flujos existentes.

## Revisión individual · 18 de diciembre

RF-10. Desde Revisar, decidir Conservar (P), Apartar (X) o Pendiente (U) y avanzar. Las flechas navegan. Solo una acción manual explícita puede excluir sin alternativa, incluso una toma única. Permitir recuperarla, registrar el origen manual, invalidar la aprobación y reponer para revisión las propuestas automáticas que pierdan su alternativa. RF-02 y RF-05 rigen las propuestas automáticas. Las pendientes siguen incluidas.

## Inicio independiente · 19 de diciembre
RF-11. La aplicación de prueba abre exclusivamente la selección de JPEG. Permite elegir carpeta, analizar, revisar y exportar desde la misma ventana sin pasar por encuadre.

## Tiempo de análisis
RF-12. Mostrar etapa, avance, tiempo transcurrido, velocidad y estimación restante cuando exista una muestra. Conservar la duración final al revisar y exportar. Distinguir cancelación y error.

## Revisión ampliada
RF-13. Abrir maximizada, adaptar la imagen al espacio y densidad de la pantalla respetando formato y orientación. Mostrar la segunda columna solo para comparar. F o doble clic amplía la revisión, Esc vuelve sin perder la selección. Mantener P, X, U y flechas.

## Incertidumbre de detección
RF-14. Proteger las fotos inciertas de ambos lados de una comparación automática, incluso si el cruce se detecta después. Mantenerlas incluidas y accesibles en Conservadas. Conservar el aviso técnico sin exigir intervención. Reservar Revisar para propuestas concretas de parpadeo con alternativa, decisiones pendientes y fallos que requieren intervención.
