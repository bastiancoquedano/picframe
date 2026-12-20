# Validación una vez implementada la función

Usar el entorno del proyecto ya preparado con detector e interfaz. Ejecutar desde la raíz. Estos pasos describen pruebas futuras.

```sh
uv run --no-sync ruff check .
uv run --no-sync ruff format --check .
QT_QPA_PLATFORM=offscreen uv run --no-sync pytest -q
uv run --no-sync picframe-gui
```

1. Antes de activar el descarte ocular, ejecutar CE-06 en simulación con el proveedor real y parámetros congelados sobre ráfagas distintas de calibración y evaluación final. Incluir normal–saludo–normal, reemplazo válido del mismo saludo, camisetas iguales y cruces. Verificar que proveedor ausente, fallo, cambio de versión o muestra insuficiente mantienen desactivada la regla.
2. Preparar fuera del repositorio 30–50 JPEG privados distintos de los de calibración. Etiquetar protagonistas, decisiones y alternativas antes de mirar el resultado. Registrar huellas de entrada. Verificar capacidades activas. Las pruebas omitidas no cuentan como aprobadas.
3. En Selección, analizar sin conexión. En la ráfaga de la historia 1 esperar 001, 003 y 005. Conservar el saludo del km 3 si la única alternativa es del km 7. Comprobar una foto única y ojos ocultos con y sin duplicados.
4. Repetir con el trío de la historia 3. Cambiar un integrante, ocultar un rostro y retirar la alternativa en pruebas separadas. Verificar que no quede ninguna referencia inválida ni ningún corredor sin cobertura.
5. Simular 2.900 entradas legibles y 400 apartadas mediante datos de prueba controlados. Restaurar una desde la vista de descartes. Esperar 2.501 incluidas y 399 apartadas. Aprobar una vez sin abrir todas las fotos y comprobar que aún no hay copias. Exportar y comparar las 2.501 huellas. Repetir con cambio tras aprobación y verificar que exige nueva aprobación.
6. Probar lote vacío, archivo dañado, nombres iguales, cambio del original, fallo de copia y cancelación. Confirmar ausencia de sobrescrituras y de éxito falso. Comparar las huellas de todos los originales antes y después.
7. Para CE-07 cotejar inventario e informe por identificador, incluidos cambios, errores, pendientes de cancelación y fallos de copia. Comprobar cada campo del contrato y confirmar que simular no escribe archivos.
8. Medir por separado en una carrera real tiempo manual de selección, tiempo asistido, memoria máxima, falsos descartes y omisiones por motivo. Contrastar ventas identificables y revisar cada exclusión con el fotógrafo. Los 400 descartes del ensayo no son una meta comercial. Corregir y repetir ante cualquier descarte incorrecto.
9. Para CE-08 usar el mismo lote local de 2.900 JPEG, tres inicios nuevos de la aplicación y las mismas versiones, parámetros y capacidades. Medir desde iniciar análisis hasta mostrar resultados, sin revisión ni copia. Registrar tiempo y pico de memoria residente del proceso en cada corrida, mediana temporal y peor pico. Si falta el volumen o una capacidad, informar medición parcial. Comparar con los objetivos provisionales de spec.md sin extrapolar.
