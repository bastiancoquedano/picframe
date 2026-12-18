# Pruebas de selección · 17 de diciembre de 2026

En macOS Apple Silicon, Python 3.11, con el modelo local y el entorno de escritorio preparado, se ejecutaron las siguientes comprobaciones.

- Ruff check y formato conformes.
- QT_QPA_PLATFORM=offscreen RACEFRAME_TEST_MODEL="$PWD/models/yolo11n.pt" .venv/bin/python -m pytest -q -rs. Resultado de 226 pruebas aprobadas, incluidas las 18 nuevas.
- La prueba de copia generó 2.900 entradas sintéticas e inyectó la selección. Tras recuperar una de las 400 apartadas, comprobó 2.501 copias idénticas. No es una medición del detector ni una tasa esperada de descartes.
- El diagnóstico del paquete con --bundle-smoke comprobó la ventana, aprobación, inferencia CPU con pesos locales, solicitud Vision sobre imagen sin rostro y regresiones de reencuadre. Firma local verificada mediante codesign. Sin notarización.
- Pendientes T017, T024, T026, T038 y T039. Faltan calibración de similitud y ojos, evaluación independiente del parpadeo, muestra etiquetada y mediciones sobre una carrera real. No se hicieron estimaciones de ventas ni de tiempo ahorrado.
