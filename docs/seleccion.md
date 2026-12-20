# Picframe 007 · Organizar fotografías

**Trabaja sobre la copia del Mac y conserva la tarjeta como respaldo.** Esta versión cambia la ubicación de los JPEG que apartes y de los archivos con error. No crea una segunda colección de las fotos elegidas.

## Preparar y revisar

1. Abre **Picframe 007.app**, pulsa **Elegir carpeta** y elige una tanda. Si seleccionas la carpeta de la carrera, activa **Incluir subcarpetas** antes de analizar. No mezcles carpetas de entregas anteriores con las de cámara.
2. Pulsa **Analizar fotos**. Vision y Más pares son opcionales. La vista inicial muestra las decisiones pendientes o las apartadas. **Todas** conserva el inventario completo y **Errores** muestra los JPEG que no se pudieron leer.
3. Para una foto, usa P para conservar, X para apartar y U para dejar pendiente. En una comparación, 1 mantiene la izquierda, 2 mantiene ambas y 3 mantiene la derecha. F o doble clic abre la pantalla completa. Esc vuelve a la vista anterior.
4. Revisa **Apartadas** y **Errores**. Recuperar foto y ⌘Z corrigen decisiones en memoria. **Se quedan** incluye las pendientes de revisión. El cierre de la app pierde la selección que aún no organizaste.
5. Pulsa **Aprobar lote**. Comprueba los totales y confirma **Organizar fotografías**. Aprobar por sí solo no escribe en tus carpetas.

## Resultado

Cada tanda mantiene sus fotos elegidas y pendientes en el mismo sitio. Las apartadas se mueven a **No exportadas** y los errores de lectura a **Errores**. Se crea cada subcarpeta solo cuando se necesita. Si existe otro archivo con el mismo nombre, Picframe reserva un nombre con sufijo. No se modifica ni recomprime el JPEG. Los archivos que no se pueden abrir o verificar se quedan donde estaban y se informan como incidencias.

El resumen indica duración, cantidad elegida y movimientos reales. Si hay una interrupción o conflictos, revisa el detalle antes de importar. Al terminar se descarta la lista anterior porque sus rutas pueden haber cambiado. Para Lightroom, importa cada tanda sin incluir las subcarpetas de descartes y errores.

Picframe excluye las carpetas reservadas de análisis posteriores, incluso si existían antes. No sigue enlaces simbólicos en la selección. La organización de JPEG no arrastra archivos RAW, XMP ni otros archivos auxiliares. Organiza antes de importar a un catálogo que dependa de las rutas.

## Deshacer después de cerrar

Abre la misma carpeta y marca **Incluir subcarpetas** si corresponde. Pulsa **Deshacer organización** sin necesidad de analizar. Confirma el retorno de los archivos de la última operación que se encuentre en ese ámbito. Si hay varias, se deshace una por vez empezando por la más reciente. También puedes elegir solo una tanda.

Cada tanda tiene un registro oculto de recuperación que empieza por `.picframe-`. Consérvalo junto con la tanda, incluso si la renombras. No lo compartas con clientes. Contiene nombres relativos y huellas de archivos, sin fotos. Tras restaurar queda marcado como recuperado y las subcarpetas pueden quedar vacías. Si el nombre original está ocupado o el contenido cambió, Picframe conserva los archivos y permite reintentar. No manipules la carpeta mientras el programa trabaja.

## Límites

En la tarjeta SD, unidades externas y volúmenes que no puedan identificarse como el volumen de datos interno de macOS, solo se permite analizar. El bloqueo se comprueba también antes de mover o restaurar. Las decisiones no se transfieren desde la tarjeta. La recuperación no sustituye un respaldo.

El análisis rápido busca parejas próximas en el tiempo y comprueba las candidatas a resolución original. Las mediciones de tiempo son del lote concreto. Vision solo sugiere revisar un posible parpadeo con alternativa. Más pares amplía las sugerencias sin autorizar exclusiones adicionales. El criterio automático sigue siendo experimental y puede omitir similitudes o proponer una foto vendible.

El comando histórico de reencuadre queda separado de esta interfaz. Para ejecutar en el entorno preparado usa `uv run --no-sync picframe-gui`. Para compilar en paralelo a la versión anterior usa `.venv/bin/python -m PyInstaller --distpath dist/organizacion-007 --workpath build/organizacion-007 packaging/raceframe.spec`.
