# 005 · Optimizar la selección de fotos de carrera

## Historias y aceptación

1. US1. Como fotógrafo quiero conservar una toma aislada sin gastar tiempo buscando personas o parpadeos. Sin hora fiable o sin vecinas dentro de la ventana, conservar y verificar el JPEG.
2. US2. Quiero evaluar los ojos solo cuando hay otra foto visualmente equivalente. En una ráfaga de tres duplicados y dos fotos distintas, examinar una sola vez cada persona de los duplicados. Una coincidencia reducida que no se confirma en el original no autoriza descartar.
3. US3. Quiero mantener progreso, cancelación, informe y copias intactas en mi Mac. Una cancelación nunca habilita la aprobación parcial.

## Requisitos y límites

- RF-01. Evitar dos decodificaciones a resolución completa por foto. Leer fechas antes de inferir y trabajar con vistas reducidas solo en memoria.
- RF-02. Mantener umbrales, orientación y exclusiones conservadoras de 004. Confirmar candidatos con detalle original antes de decidir. Vision apagado no evalúa ojos y encendido sigue en revisión.
- RF-03. Acotar el trabajo paralelo, preservar orden y verificar huellas antes de copiar. No guardar fotos privadas en Git.

## Éxito

Comparar con a5964cb sobre los mismos JPEG, con y sin Vision. Medir duración, memoria, llamadas y decisiones. Exigir mejora de tiempo y cero nuevas exclusiones en el control, más pruebas positivas de duplicados. Las metas de 12/18 minutos para 3.000 son experimentales. La prueba de rendimiento no reemplaza CE-06 ni la validación real de 004.
