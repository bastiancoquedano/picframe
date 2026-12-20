# Selección de ráfagas · versión de prueba

## Carrera 006.4

Empieza por una carpeta de originales. No incluyas exportaciones ni mezcles carpetas de fotos editadas si buscas comparar ráfagas. Los archivos originales nunca se eliminan.

- **Más pares** amplía solo las sugerencias para fotos de un corredor tomadas con hasta 0,45 segundos de diferencia. Requiere tiempo fiable, dos comparaciones visuales y una alternativa directa. Puede sugerir posturas distintas. Deja la casilla desactivada para la selección más conservadora.
- **Vision** es opcional. Si no encuentra rostro en el 48 % superior de la persona, prueba 65 % y 80 %. Si hay varios rostros o no se determina el cierre, se conserva la foto. Las alertas por parpadeo necesitan una alternativa y siguen incluidas.
- **Revisar** muestra la candidata a la izquierda. Elige qué conservar con **1 Mantener izquierda**, **2 Mantener ambas** o **3 Mantener derecha**. U deja la decisión pendiente. P y X siguen funcionando como 2 y 3 al comparar. Las pendientes se incluyen. Usa **Deshacer** o **⌘Z** antes de exportar para revertir la última decisión. Revisa también **Apartadas**. Las copias exactas sin hora se pueden identificar por la huella del archivo completo.
- Comprueba el total de incluidas y los errores antes de aprobar. Las decisiones no se guardan entre sesiones. Conserva la tarjeta de memoria hasta comprobar las copias.

### Revisión de parpadeos

Activa **Vision · revisar parpadeos** antes del análisis. La búsqueda adicional funciona aunque «Más pares» esté desactivado. Comprueba hasta dos tomas consecutivas a la vez, separadas por un máximo de 0,22 s, con una figura principal clara, posición y aspecto compatibles. Permite personas muy pequeñas al fondo. Evita grupos de tamaño parecido. Si un ojo parece cerrado y la otra foto muestra ambos abiertos, ofrece una comparación en **Revisar**. Un gesto, la sombra o un guiño también pueden provocar esta sugerencia.

Ambas fotos se incluyen por defecto. Comprueba los nombres sobre las fotos. Si prefieres la de la izquierda pulsa **1**, si quieres ambas pulsa **2** y para quedarte con la derecha pulsa **3**. Las alertas no prueban que el corredor estuviera parpadeando. Para ver este cambio hay que analizar la carpeta de nuevo.

## Cuatro pestañas

**Todas** contiene el inventario. **Revisar** incluye las sugerencias y decisiones pendientes. **Apartadas** reúne las exclusiones manuales y automáticas, con la opción **Recuperar foto**. **Errores** reúne las entradas que no se pudieron leer. Cada pestaña muestra su cantidad. El motivo aparece al seleccionar una foto y los datos técnicos están en **Ver registro técnico**.

**Para exportar** cuenta todas las fotos conservadas y pendientes de revisión, independientemente de la pestaña visible. Las apartadas y las que tienen errores no se copian.

## Pasos

1. Abre **Picframe Seleccion.app**. La pantalla inicial dice «Picframe / Selección». Pulsa **Elegir carpeta…** y marca **Incluir subcarpetas** solo si corresponde.
2. Pulsa **Analizar fotos**. Para evaluar los ojos, activa antes **Vision · revisar parpadeos**. El análisis usa el modelo local incluido. El piloto ocular requiere macOS y el puente Vision instalado o incluido en la aplicación.
3. Revisa **Apartadas**. Compara la foto con su alternativa directa y pulsa **Recuperar foto** si quieres incluir las dos. El filtro solo cambia lo que ves. Las tomas de **Revisar** quedan incluidas. Los archivos con errores no se copian.
4. Verifica los totales y pulsa **Aprobar lote**. Recuperar una foto invalida la aprobación. Si vuelves a analizar o cierras la ventana se pierde la selección en memoria.
5. Pulsa **Exportar selección…** y elige una carpeta fuera del origen. Se crea una carpeta independiente con las copias JPEG verificadas y el informe local seleccion.json. Conserva ese informe en privado y no lo subas a la galería. Los originales permanecen en su lugar. Cancelar puede dejar copias completas en una carpeta parcial. Si falla una alternativa, revisa sus dependientes y vuelve a aprobar antes de repetir.

La detección de similitud compara regiones de personas en una ventana temporal corta. Las propuestas son experimentales. Cambios de encuadre, camisetas iguales y oclusiones pueden causar errores. Comprueba los descartes antes de aprobar. No hay reconocimiento de identidad entre pasadas. Los parpadeos propuestos solo se muestran para revisión y se incluyen en la copia hasta completar la validación independiente.

Para ejecutar desde el entorno local ya preparado, usa `uv run --no-sync picframe-gui`. Para compilar en otra carpeta sin reemplazar la app previa, usa `.venv/bin/python -m PyInstaller --distpath dist/seleccion-006-4 --workpath build/seleccion-006-4 packaging/raceframe.spec`. La compilación requiere las herramientas, pesos y recursos locales del proyecto.

## Revisión individual

Cuando hay fotos para revisar, se abre ese filtro. Usa **P** para conservar, **X** para apartar o **U** para dejar pendiente y avanzar. También puedes usar las flechas. Si todas las pendientes te parecen buenas, puedes aprobar el lote directamente. Las pendientes se exportan.

Apartar manualmente excluye incluso una toma única de la copia. El original permanece intacto. Para deshacerlo, elige Apartadas y Recuperar foto. Una decisión nueva invalida la aprobación. Si se aparta una alternativa, se recuperan para revisión las tomas que dependían de ella. El lote solo vive en memoria y una aplicación ya abierta no puede transferirlo a otra versión.

## Tiempo de análisis

El reloj comienza al pulsar Analizar fotos. El primer 10 % indica lectura de cabeceras. La comparación avanza hasta el 95 %. La barra se completa al terminar de confirmar las candidatas. El contador de fotos corresponde a la etapa actual. Al comparar al menos tres fotos durante un segundo o más, se muestra la velocidad de esa etapa y se estima lo que falta según su ritmo medio.

El tiempo total incluye preparación, lectura, comparación y comprobación de las candidatas. El promedio final divide el número de entradas del lote por esa duración. Permanece visible durante la revisión y la exportación hasta cambiar de carpeta o iniciar otro análisis. Un análisis cancelado o interrumpido muestra solo el tiempo transcurrido.

## Pantalla completa

La ventana se abre maximizada. Con una foto seleccionada, pulsa **F**, haz doble clic en la imagen o usa **Pantalla completa**. La lista y los ajustes se ocultan y las decisiones siguen disponibles. Usa las flechas para navegar, **P** para conservar, **X** para apartar y **U** para dejar pendiente. **Esc** o **F** vuelve a la vista anterior. Si el filtro queda vacío, la aplicación vuelve a mostrar la lista.

La foto se ajusta al área disponible sin recortar ni deformar. La segunda columna solo aparece si hay una toma alternativa.

## Qué requiere revisión

Las detecciones débiles, la ausencia de personas, la hora de captura incierta, los cruces ambiguos y los ojos de estado dudoso quedan en **Conservadas**. No se apartan automáticamente ni justifican excluir a otra foto. El registro técnico permite revisar el motivo. Con Vision apagado no se evalúan ojos.

En **Revisar** aparecen pares opcionales, posibles parpadeos con una alternativa, decisiones manuales pendientes y problemas como un análisis fallido o una alternativa perdida. Sin revisiones, comprueba las **Apartadas** antes de aprobar. El contador de revisión no mide la calidad fotográfica.

## Análisis rápido

La aplicación compara solo entradas de igual tamaño orientado y cercanas en el tiempo. Si falta la hora de captura o una foto no tiene vecinas compatibles, se comprueba el JPEG y se conserva sin buscar personas. Se usan dos lectores, hasta cuatro trabajos de preparación en cola y un único detector con aceleración automática y respaldo CPU.

El primer filtro usa una vista de hasta 1.280 píxeles de lado largo. La foto original no se modifica. Una candidata se comprueba a resolución original antes de proponer un descarte. Si las detecciones no concuerdan se conserva. El filtro reducido puede omitir similitudes. Conviene revisar las decisiones antes de aprobar.

Vision sigue siendo opcional. Solo examina las fotos con alternativas confirmadas. Si indica cero fotos evaluadas, no hubo parejas aptas. Eso no demuestra que todas las personas tuvieran los ojos abiertos. Vision no descarta por parpadeo automáticamente.

### Medición local frente a a5964cb

M4 con MPS, 180 JPEG, un proceso por combinación y detector ya cargado. Cronometraje del motor sin exportación. En la referencia se midieron 38,25 s sin Vision y 74,50 s con Vision. Con dos lectores se midieron 4,75 s y 5,72 s respectivamente. Con uno se midieron 9,07 s y 9,23 s. Coincidieron las huellas y las decisiones, todas de conservación. Las evaluaciones oculares bajaron de 608 a cero al no haber pares aptos. Es una muestra sin descartes, no una validación de precisión ni una proyección para otros lotes.

En Todas se siguen viendo los originales apartados, identificados como «Apartada · no se exporta». Al elegir un lado, la confirmación indica los nombres incluido y apartado. Verifica Para exportar y consulta Apartadas antes de copiar.
