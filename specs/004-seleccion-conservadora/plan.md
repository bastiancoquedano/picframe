# Plan 004 · Selección conservadora de Picframe

17 de diciembre de 2026 · [Especificación](spec.md) · Rama Git main · Función 004-seleccion-conservadora

## Resumen

Primero validar la selección en simulación, sin exportación automática. El fotógrafo puede revisar solo los descartes, recuperar cualquiera y aprobar el lote en un clic. Exportar es una segunda acción explícita. El reencuadre actual permanece independiente.

## Contexto técnico

Aplicación local de escritorio para macOS Apple Silicon. Python 3.11, Pillow, OpenCV, detector local de personas y PySide6 del proyecto. Probar en MacBook Air M4 de 16 GB con 2.900 JPEG. Medir tiempo de análisis, intervención humana, copia y memoria máxima por separado. Las cuatro horas actuales incluyen edición y recorte, por lo que no son una línea base de selección aislada.

## Control constitucional antes y después del diseño

| Principio | Condición inicial | Comprobación de diseño |
|---|---|---|
| I | Privacidad local | Sin red, telemetría, perfiles persistentes ni fotos en Git |
| II | Originales intactos | Copia exclusiva por bytes, huella y destino independiente |
| III | Integridad | Sin recorte, escritura EXIF ni recompresión |
| IV | Incertidumbre | RF-08 y RF-09, asociación conservadora y auditoría por entrada |
| V | Modularidad | Reglas puras, adaptadores separados de Qt y detector |
| VI | Calidad | Casos sintéticos, integración y muestra privada antes de aceptar |
| VII | Recursos | Ventana acotada, miniaturas bajo demanda, CPU disponible y cancelación |
| VIII | Secuencia | Cinco aclaraciones cerradas. Tareas e implementación posteriores |

Diseño compatible sin excepciones. La validación real, el rendimiento y la viabilidad del análisis ocular siguen sin demostrarse.

## Estructura y orden de entrega

1. En src/raceframe/core/culling separar evidencia, reglas y validación final. Probar primero con evidencias simuladas. Nunca agrupar por transitividad.
2. En src/raceframe/imaging reutilizar discovery y orientación. Procesar ventanas temporales acotadas con solapamiento. Solo conservar descriptores activos, decisiones y referencias ligeras. Probar similitud antes de activar parpadeos.
3. Evaluar el adaptador ocular local descrito en [investigación](research.md). T025 integra el proveedor real en simulación solo tras T024. T026 habilita el descarte únicamente si se cumple CE-06. Sin validación, usar solo similitud y anunciar la limitación.
4. En src/raceframe/ui crear una vista de selección independiente con TaskWorker y comparación sin edición. En src/raceframe/export extraer la copia segura independiente de Composition. Evitar process_folder para exportar la selección.
5. En tests cubrir reglas, contratos, integración de archivos y Qt sin pantalla. Mantener intactos los comandos existentes. Ejecutar la [validación](quickstart.md) antes de ampliar funciones.

## Documentos

[Modelo de datos](data-model.md) · [Contrato de interacción y exportación](contracts/seleccion.md) · [Decisiones técnicas](research.md) · [Guía de validación](quickstart.md). [Tareas y dependencias](tasks.md). Aplicar CE-07 al informe y CE-08 a la medición de rendimiento.

## Revisión individual

Aplicar RF-10 desde la vista de selección a través de approval.py. Validar el flujo con 493 entradas, 81 en revisión y una exportación de control.

## Inicio independiente
Iniciar CullingDialog sin ventana padre, con selector local de carpeta y detector incluido. Conservar la interfaz histórica fuera del paquete de selección.

## Cronómetro
Medir con reloj monotónico desde el inicio hasta recibir el resultado. Interpretar las dos pasadas sin duplicar fotos. Usar el ritmo de la segunda para estimar lo restante.

## Revisión ampliada
Usar vista redimensionable con lectura JPEG a demanda y pantalla completa con controles de decisión.

Separar la protección de una foto del estado visible y comprobarla en asociación y selección final.
