# Decisiones y alternativas técnicas

## Comparación conservadora

Ordenar por fecha EXIF con subsegundos cuando existan, secuencia de captura y ruta. Probar ventanas de 1 y 2 segundos con hasta 16 vecinas por lado como hipótesis de calibración. No deducir continuidad solo del nombre. Si faltan tiempos fiables y no hay evidencia de continuidad, abstenerse. Mantener el solapamiento entre bloques y comprobar que sus límites no cambian resultados.

Usar las detecciones locales de personas, asociando individualmente posición, desplazamiento y aspecto de la ropa dentro de la secuencia. Una asignación ambigua, cruces o sujetos que aparecen impiden sustituir el grupo. Evitar identificar personas entre pasadas. Comparar regiones alineadas de cabeza, tronco y piernas, preservando diferencias de gesto o zancada. El parecido del fondo y la similitud global no acreditan equivalencia. Medir nitidez en zonas comparables del sujeto a igual escala, descartando el fondo. Calibrar umbrales en ejemplos separados de los de evaluación y registrar los valores ensayados.

## Parpadeo

Evaluar primero [Vision de Apple](https://developer.apple.com/documentation/vision/vnfacelandmarks2d) mediante una prueba local aislada. Sus puntos faciales son una entrada para estimar apertura, no una certificación de ojos cerrados. Comprobar ambas regiones oculares, visibilidad, escala, inclinación y consistencia entre tomas. Si no se distingue una oclusión de un cierre, abstenerse. No asumir que la ausencia de puntos significa parpadeo. Evitar una regla universal basada solo en distancia entre párpados.

Antes de integrar, comprobar versión, licencia, empaquetado, funcionamiento sin red y alternativa CPU del puente elegido. No añadir pesos ni paquetes en planificación. Si la prueba falla, conservar la simulación de similitud y declarar el análisis ocular no disponible. No dar por validado RF-04. Se descartan servicios remotos por privacidad.

## Exportación

El flujo de reencuadre procesa el inventario completo. Separar la copia binaria de export/jpeg.py, reutilizar export/directory.py y comparar la huella del temporal con la del original analizado antes de publicar. Evitar recodificar o mover los originales. Una copia fallida de la alternativa deja el lote incompleto y obliga a revisar sus dependientes.

## Criterios de asociación y activación

Para RF-08 documentar y configurar la puntuación de protagonismo, sin elegir por tamaño solamente. Comprobar continuidad temporal y trayectoria compatible con posición y movimiento. Exigir además coincidencia visual de ropa y regiones visibles. Asociar uno a uno en ambas direcciones. Cada señal debe superar su umbral y el mejor candidato debe superar al segundo por un margen positivo calibrado. Sin segundo candidato siguen siendo obligatorios los umbrales absolutos. Un empate, señal ausente o cruce ambiguo implica conservar sin comparación automática. Registrar los parámetros y congelarlos antes de evaluar. Ninguna ventana temporal demuestra equivalencia de gesto.

Para CE-06 separar calibración, validación ocular y evaluación final por ráfaga. Etiquetar antes del análisis, contar aciertos, falsos descartes, omisiones y abstenciones. Una abstención en un positivo inequívoco cuenta como omisión. Si cambia el proveedor, su versión o los umbrales, desactivar y repetir con una muestra independiente. Los resultados solo describen la muestra evaluada.
