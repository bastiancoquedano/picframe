# Selección de ráfagas · versión de prueba

1. Abre **Picframe Rafagas.app** y verifica que el título incluya «Prueba 004». Elige una carpeta de JPEG y marca «Incluir subcarpetas» solo si corresponde. Pulsa **Selección de ráfagas…** en la cabecera. Es independiente del reencuadre.
2. Pulsa **Analizar en simulación**. Para evaluar los ojos, activa antes **Probar Vision · solo revisión**. El análisis usa el modelo local seleccionado. El piloto ocular requiere macOS y el puente Vision instalado o incluido en la aplicación.
3. Revisa **Apartadas**. Compara la foto con su alternativa directa y pulsa **Recuperar foto** si quieres incluir las dos. El filtro solo cambia lo que ves. Las tomas de **Revisar** quedan incluidas. Los archivos con errores no se copian.
4. Verifica los totales y pulsa **Aprobar lote**. Recuperar una foto invalida la aprobación. Si vuelves a analizar o cierras la ventana se pierde la selección en memoria.
5. Pulsa **Exportar selección…** y elige una carpeta fuera del origen. Se crea una carpeta independiente con las copias JPEG verificadas y el informe local seleccion.json. Conserva ese informe en privado y no lo subas a la galería. Los originales permanecen en su lugar. Cancelar puede dejar copias completas en una carpeta parcial. Si falla una alternativa, revisa sus dependientes y vuelve a aprobar antes de repetir.

La detección de similitud compara regiones de personas en una ventana temporal corta. Las propuestas son experimentales. Cambios de encuadre, camisetas iguales y oclusiones pueden causar errores. Comprueba los descartes antes de aprobar. No hay reconocimiento de identidad entre pasadas. Los parpadeos propuestos solo se muestran para revisión y se incluyen en la copia hasta completar la validación independiente.

Para ejecutar desde el entorno local ya preparado, usa `uv run --no-sync picframe-gui`. Para compilar en otra carpeta sin reemplazar la app previa, usa `.venv/bin/python -m PyInstaller --distpath dist/rafagas-004 --workpath build/rafagas-004 packaging/raceframe.spec`. La compilación requiere las herramientas, pesos y recursos locales del proyecto.

## Revisión individual

Cuando hay fotos para revisar, se abre ese filtro. Usa **P** para conservar, **X** para apartar o **U** para dejar pendiente y avanzar. También puedes usar las flechas. Si todas las pendientes te parecen buenas, puedes aprobar el lote directamente. Las pendientes se exportan.

Apartar manualmente excluye incluso una toma única de la copia. El original permanece intacto. Para deshacerlo, elige Apartadas y Recuperar foto. Una decisión nueva invalida la aprobación. Si se aparta una alternativa, se recuperan para revisión las tomas que dependían de ella. El lote solo vive en memoria y una aplicación ya abierta no puede transferirlo a otra versión.
