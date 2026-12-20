# Contrato de escritorio y exportación

| Acción | Comportamiento observable |
|---|---|
| Analizar | Sin escribir fotos. Mostrar progreso y cancelación. Indicar capacidades inactivas y errores por archivo |
| Revisar | Filtrar miniaturas por motivo. Comparar con la alternativa conservada, mostrar explicación y permitir restaurar |
| Recuperar | Incluir de inmediato, mantener la alternativa y recalcular totales. Invalidar cualquier aprobación previa |
| Aprobar lote | Un clic, sin abrir cada foto. Congelar versión y totales. No copiar archivos |
| Exportar selección | Solo con aprobación vigente. Validar destino y huellas. Crear trabajo exclusivo y copiar únicamente conservar y revisar |
| Cancelar | Detener trabajo pendiente, limpiar temporales propios e informar resultados parciales. Nunca mostrar éxito total |

La interfaz debe responder durante el análisis. Los filtros visuales no alteran el alcance de la aprobación. Un doble clic no duplica trabajos. Deshabilitar cambios durante la copia. Rechazar origen como destino y destinos dentro de entradas recursivas. Evitar colisiones incluso con nombres repetidos. No sobrescribir.

Informar para cada entrada estado, motivo, alternativa si corresponde y resultado de copia. Si cambió el original, detener su copia y exigir nueva revisión. Si falla una alternativa conservada, identificar y reincorporar sus dependientes para revisión, sin exportarlos automáticamente. El informe local distingue apartados, errores y copias verificadas.

## Registro local por entrada (RF-09)

Durante la simulación mantenerlo en memoria, consultable por el fotógrafo. Al exportar guardar el informe en el destino independiente, incluso si la copia queda parcial. Si falla el informe, indicar resultado incompleto. No enviar datos ni guardar perfiles biométricos.

Registrar identificador de lote, revisión, ruta relativa, huella, detecciones y regiones, protagonistas elegidos y evidencia de asociación, puntuaciones y umbrales aplicados, estado ocular, propuesta inicial, motivo, alternativa directa, correcciones, decisión vigente, recorte «no aplicado», advertencias, errores y resultado de copia con huella. Usar listas vacías o valores no disponibles con causa cuando proceda. En cancelación distinguir entradas inventariadas pendientes de las evaluadas, sin inventar decisiones. Las pendientes no son una quinta categoría de decisión ni permiten aprobar el lote.
