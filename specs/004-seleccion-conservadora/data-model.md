# Modelo de datos local

| Entidad | Campos y relaciones |
|---|---|
| Lote | Identificador, raíz, revisión, estado, parámetros, versión de detectores y totales |
| Foto | Identificador por lote y ruta relativa, SHA-256, hora y precisión, orientación, error opcional. Archivos de contenido idéntico conservan identidades separadas |
| Observación | Foto, región, protagonista dentro de la secuencia, visibilidad, nitidez, obstrucción y estado ocular abierto, cerrado, oculto o dudoso |
| Comparación | Par directo, continuidad, correspondencia por protagonista, postura, gesto, composición y evidencia de calidad |
| Decisión | Una por foto evaluada, estado, motivo, alternativa, evidencia y restauración manual |
| Auditoría | Por lote, revisión y foto. Historial de propuesta, cambios y resultado con todos los campos de RF-09 definidos en contracts/seleccion.md. Las entradas pendientes de análisis solo tienen estado de procesamiento |
| Aprobación | Revisión congelada, identificadores incluidos, huellas y alternativas finales |
| Resultado | Foto, destino exclusivo, huella verificada o fallo, sin modificar la decisión original |

## Invariantes y transiciones

Lote nuevo → analizando → simulación completa → aprobado → exportando → exportado. Cancelación o fallo parcial se informa como incompleto. Impedir aprobar análisis interrumpidos. Una edición incrementa la revisión e invalida la aprobación. Ignorar resultados tardíos de otra revisión.

Conservar y revisar se incluyen. Apartar exige motivo único y referencia a una foto conservada de la misma secuencia. Error se informa y no sustituye otra foto. Las cuatro categorías suman las entradas evaluadas. Al cancelar, evaluadas más pendientes suman el inventario. Si coinciden motivos, registrar parpadeo solo si cumple RF-04. No encubrir un parpadeo sin alternativa mediante similitud cuando cambia la expresión.

Restaurar fija la inclusión manual durante la sesión. Revalidar todas las referencias antes de aprobar y exportar. Si falta evidencia, reincorporar para revisión y actualizar totales. Nunca encadenar alternativas. Mantener en memoria solo la ventana activa de imágenes y una caché limitada de miniaturas.
