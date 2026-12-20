# Tareas 004 · Selección conservadora de Picframe

Fuentes: [especificación](spec.md), [plan](plan.md), [modelo](data-model.md), [contrato](contracts/seleccion.md), [investigación](research.md) y [validación](quickstart.md).

Rutas relativas a la raíz del repositorio. [P] indica trabajo independiente dentro de cada bloque una vez cumplidas sus dependencias. Las tres historias tienen prioridad P1. Escribir las pruebas antes del comportamiento correspondiente y confirmar que detectan el fallo esperado. Mantener fuera de Git imágenes privadas, pesos e informes individuales.

## Fase 1 — Preparación

- [X] T001 [P] Crear el paquete src/raceframe/core/culling/__init__.py sin importar Qt, pesos ni adaptadores de visión.
- [X] T002 [P] Preparar en tests/fixtures/culling.py generadores deterministas de ráfagas, tríos, observaciones oculares y lotes de 2.900 entradas sin fotos privadas.
- [X] T003 Registrar en docs/seleccion-validacion.md la línea base de pruebas con el entorno existente, capacidades locales y versiones disponibles. Separar pruebas omitidas de aprobadas.

## Fase 2 — Base común obligatoria

- [X] T004 [P] Probar en tests/unit/test_culling_invariants.py categorías exclusivas, totales, referencias directas, ciclos, registro RF-09 completo en memoria, alternativas ausentes y restauración de dependientes.
- [X] T005 [P] Probar en tests/integration/test_culling_inventory.py lote vacío, JPEG ilegible, EXIF rotado, nombres repetidos, huellas distintas y cancelación sin escritura. Verificar que evaluadas más pendientes suman el inventario.
- [X] T006 Definir en src/raceframe/core/culling/models.py lote, foto, observación, comparación, decisión, motivos, auditoría RF-09 por entrada, cuatro estados oculares y revisión según data-model.md.
- [X] T007 [P] Implementar en src/raceframe/imaging/culling_inventory.py inventario sobre discovery.py y loader.py, ruta relativa única, SHA-256, orden de captura con subsegundos, orientación y errores aislados.
- [X] T008 [P] Implementar en src/raceframe/core/culling/invariants.py RF-05 y RF-06. Rechazar ciclos, alternativas apartadas y pérdida de cobertura. Reincorporar para revisión ante dudas y conciliar totales.
- [X] T009 Integrar en src/raceframe/core/culling/session.py simulación sin escritura, progreso, cancelación, registro inicial y cambios según RF-09 incluso en cancelación, control de revisión y proveedor intercambiable de evidencia. Ejecutar T004 y T005.

**Salida obligatoria:** análisis incompleto no aprobable, originales intactos y revisión incluida por defecto.

## Fase 3 — US1 · Elegir la mejor toma casi idéntica (P1, primer incremento)

**Prueba independiente:** con ojos abiertos deben quedar 001, 003 y 005. Conservar zancadas y expresiones distintas. Si A se parece a B y B a C, exigir comparación directa con la elegida.

### Pruebas

- [X] T010 [P] [US1] Cubrir en tests/unit/test_culling_similarity.py la ráfaga de cinco, empate por captura, nombre y ruta, lentes, cambio de gesto o integrante y similitud no transitiva.
- [X] T011 [P] [US1] Probar en tests/integration/test_culling_windows.py continuidad sin EXIF fiable, RF-08 con cruces, empates, cero detecciones, camisetas iguales, señal ausente y candidato único insuficiente, fondo idéntico, bordes entre bloques y estabilidad frente al tamaño de bloque.

### Implementación

- [X] T012 [P] [US1] Construir en src/raceframe/core/culling/windows.py ventanas solapadas configurables de 1 y 2 segundos con hasta 16 vecinas por lado para calibrar. Nunca inferir continuidad solo del nombre.
- [X] T013 [P] [US1] Reutilizar el detector local en src/raceframe/imaging/culling_people.py para asociar personas por posición, movimiento y ropa dentro de la secuencia. Aplicar RF-08 y los criterios de research.md con puntuación de protagonismo configurable, umbrales absolutos por señal, margen frente al segundo y correspondencia recíproca única. Registrar evidencia y revisar ante incertidumbre. Permitir CPU.
- [X] T014 [US1] Medir en src/raceframe/imaging/culling_features.py diferencias de cabeza, tronco y piernas alineados, nitidez del sujeto a escala comparable y obstrucción. No usar el fondo como prueba de identidad.
- [X] T015 [US1] Implementar RF-02 y RF-03 en src/raceframe/core/culling/similarity.py con comparación directa, desempate estable, exclusión de cambios de postura y omisión del criterio ocular cuando no sea evaluable.
- [X] T016 [US1] Conectar en src/raceframe/core/culling/analysis.py inventario, ventanas, evidencia y selección en memoria acotada. Emitir motivo y alternativa sin copiar archivos. Verificar T010 y T011.
- [ ] T017 [US1] Comparar ventanas y umbrales con una muestra privada de calibración distinta de la evaluación. Registrar solo parámetros y resultados agregados en docs/seleccion-validacion.md. Si hay falsos descartes, ajustar y repetir antes de activar esta regla.

## Fase 4 — US2 · Proteger fotos únicas y evaluar parpadeos (P1)

**Prueba independiente:** usar observaciones simuladas sin detector. Conservar una foto única y un saludo del km 3 aunque haya ojos abiertos en el km 7. Para el trío exigir una alternativa común válida.

### Pruebas

- [X] T018 [P] [US2] Cubrir en tests/unit/test_culling_blinks.py foto única, dos momentos con ojos cerrados, misma ráfaga con saludo único, zancada diferente, reemplazo del mismo gesto, otra pasada, rostro tapado, ojos entrecerrados y alternativa abierta utilizable frente a mayor nitidez.
- [X] T019 [P] [US2] Cubrir en tests/unit/test_culling_groups.py trío 001–003, sustitución de un integrante, retratos separados, lentes o jockey, cierre dudoso y alternativas grupales con alguien aún parpadeando.
- [X] T020 [P] [US2] Probar en tests/integration/test_culling_eyes.py bloqueo sin CE-06, cambio de versión o umbral, proveedor ausente, ausencia de puntos faciales, ejecución sin red, modo CPU y que una oclusión por sí sola no cause revisión ni descarte.

### Implementación

- [X] T021 [US2] Documentar en docs/seleccion-vision.md la prueba de viabilidad de Apple Vision, versión, licencia del puente, empaquetado, disponibilidad local y CPU. Evaluar antes de instalar o distribuir componentes. Registrar explícitamente si no es viable.
- [X] T022 [US2] Definir en src/raceframe/core/culling/eyes.py el contrato ocular por protagonista y un proveedor inactivo que declare la capacidad ausente sin inventar evidencia.
- [X] T023 [P] [US2] Implementar en src/raceframe/core/culling/blinks.py RF-04 con evidencia simulable, cierre inequívoco, mismo momento y gesto, postura, zancada y composición equivalentes salvo el parpadeo y alternativa directa con todos los rostros reconocibles, enfocados y abiertos. Proteger cambios de grupo.
- [ ] T024 [P] [US2] Tras viabilidad positiva, implementar en src/raceframe/imaging/vision_eyes.py evaluación local de ambos ojos, escala, inclinación y oclusión. Calibrar con muestras separadas. Si falla, bloquear la activación ocular y dejar esta tarea pendiente.
- [X] T025 [US2] Integrar en src/raceframe/core/culling/analysis.py ambos motivos sin doble conteo ni uso de similitud para eludir las protecciones de parpadeo. Separar las pruebas con proveedor simulado de la integración real, que requiere T024 y queda limitada a simulación hasta T026. Verificar T018–T019 y repetir US1. Ejecutar T020 antes de T026 para comprobar que detecta la ausencia del bloqueo.
- [ ] T026 [US2] Tras T024 y T025 real, ejecutar CE-06 y registrar en docs/seleccion-vision.md los conteos por estado y grupo. En src/raceframe/core/culling/analysis.py exigir validación satisfactoria para la versión y parámetros activos. Ante fallo o cambios, desactivar la regla y repetir con muestra independiente. Exigir T020 en verde antes de activar. No declarar RF-04 validado con simulaciones ni con el proveedor inactivo.

## Fase 5 — US3 · Comprobar, restaurar y aprobar el lote (P1)

**Prueba independiente:** inyectar 2.900 decisiones, 400 apartadas. Restaurar una y comprobar 2.501 incluidas y 399 apartadas. Un clic aprueba sin copiar. Solo la exportación explícita produce 2.501 copias idénticas.

### Pruebas

- [X] T027 [P] [US3] Probar en tests/unit/test_culling_approval.py restauración fija, pérdida de alternativa, revisión incluida, aprobación invalidada al editar, historial de auditoría tras restaurar, filtros sin efecto y rechazo de análisis parciales.
- [X] T028 [P] [US3] Probar en tests/integration/test_culling_ui.py con Qt sin pantalla el caso de 2.900 fotos, comparación, aprobación sin abrir las miniaturas, doble clic, cancelación y resultados tardíos.
- [X] T029 [P] [US3] Probar en tests/integration/test_culling_export.py 2.501 copias con huellas iguales, destino inválido, colisiones, archivo cambiado, fallo de alternativa o de informe, auditoría CE-07, cancelación y conservación de originales.

### Implementación

- [X] T030 [P] [US3] Implementar en src/raceframe/core/culling/approval.py recuperación individual, recálculo, instantánea de revisión, identificadores y huellas, invalidación tras ediciones y revalidación antes de copiar.
- [X] T031 [P] [US3] Extraer de src/raceframe/export/jpeg.py la copia binaria exclusiva a src/raceframe/export/binary.py sin dependencia de Composition. Verificar el temporal contra la huella analizada antes de publicarlo y preservar el flujo anterior.
- [X] T032 [US3] Implementar en src/raceframe/export/culling.py RF-07 sobre directory.py. Copiar solo conservar y revisar aprobadas, impedir destinos inseguros, limpiar temporales propios y guardar informe local RF-09 según contracts/seleccion.md con resultado por entrada. Un informe fallido implica trabajo incompleto. Si falla una alternativa, marcar incompleto y reincorporar dependientes sin copiar de oficio.
- [X] T033 [US3] Implementar en src/raceframe/ui/culling_worker.py análisis y exportación con TaskWorker, progreso, cancelación, rechazo de revisiones obsoletas y bloqueo de trabajos simultáneos.
- [X] T034 [US3] Crear en src/raceframe/ui/culling_view.py filtros por motivo, miniaturas bajo demanda con caché limitada, consulta del registro RF-09, comparación de solo lectura, recuperación, totales y avisos de capacidades ausentes.
- [X] T035 [US3] Integrar en src/raceframe/ui/window.py la vista independiente con aprobación en un clic y exportación separada. Impedir cambios durante la copia y evitar process_folder. Ejecutar T027–T029 y comprobar que el reencuadre sigue operativo.

## Fase 6 — Validación transversal y cierre

- [X] T036 [P] Documentar en docs/seleccion.md simulación, motivos, diferencias entre revisar y apartar, restauración, aprobación, exportación y recuperación ante errores.
- [X] T037 [P] Ejecutar Ruff, pytest y pruebas Qt según specs/004-seleccion-conservadora/quickstart.md. Registrar resultados, regresiones y omisiones en docs/seleccion-pruebas.md.
- [ ] T038 Validar CE-07 y CE-01 a CE-04 con 30–50 JPEG privados etiquetados a ciegas y separados de la calibración. Documentar cobertura, errores por motivo, huellas y correcciones en docs/seleccion-validacion.md sin nombres ni imágenes. Repetir tras cualquier descarte incorrecto.
- [ ] T039 Medir CE-08 según el protocolo de tres ejecuciones y CE-05 con el fotógrafo en una carrera real según specs/004-seleccion-conservadora/quickstart.md. Registrar en docs/seleccion-validacion.md equipo, volumen, memoria máxima, tiempos separados y ventas identificables excluidas. Revisar errores y repetir antes de ampliar funciones.

## Dependencias y ejecución

- T001–T003 → T004–T009 → US1 → US2 → US3 → T036–T039 para la entrega integrada.
- Tras T006, T007 y T008 son independientes. T009 requiere ambas. Antes de activar una regla se exige su calibración.
- US2 puede probar su política con observaciones simuladas desde T009. T025 con dobles requiere T016 y T023. T025 real exige además T024. T026 requiere T024 y T025 real. La activación requiere T026 aprobado según CE-06. Si T024 queda bloqueada, mantener solo simulación de similitud, sin dar por terminada US2.
- US3 puede probarse con decisiones inyectadas desde T009. T032 requiere T030 y T031. La prueba integrada completa exige los dos motivos activos. T038 requiere T017, T026 aprobado, T035 y T037. T039 requiere T038 y material real disponible.

## Ejemplos de trabajo paralelo

| Historia | Trabajo independiente |
|---|---|
| US1 | T010 y T011. Después, T012 y T013 |
| US2 | T018, T019 y T020. Tras T021 y T022, T023 y T024 |
| US3 | T027, T028 y T029. Después, T030 y T031 |

## Estrategia de entrega

El primer incremento comprende T001–T017 y permite evaluar la similitud en simulación sin modificar imágenes. Incorporar después los parpadeos y finalmente la aprobación y copia. No fijar una cuota de descartes. Los 400 apartados son un caso de prueba. Si faltan las fotos privadas o la evaluación del propietario, dejar las validaciones correspondientes abiertas.

## Revisión individual

- [X] T040 [US3] Probar RF-10 en tests/integration/test_culling_ui.py y tests/integration/test_culling_export.py.
- [X] T041 [US3] Aplicar decisiones reversibles en src/raceframe/core/culling/approval.py y src/raceframe/core/culling/invariants.py.
- [X] T042 [US3] Agregar controles, avance y navegación en src/raceframe/ui/culling_view.py.

- [X] T043 [US3] Probar inicio independiente y análisis en tests/integration/test_culling_ui.py.
- [X] T044 [US3] Arrancar en selección y elegir origen desde src/raceframe/ui/culling_view.py.
- [X] T045 [US3] Verificar el paquete de selección independiente en packaging/raceframe.spec.

- [X] T046 [US3] Verificar duración y conteos en tests/integration/test_culling_timing.py.
- [X] T047 [US3] Integrar el cronómetro en src/raceframe/ui/culling_view.py y comprobar el paquete.

- [X] T048 [US3] Probar escalado, orientación y pantalla completa en tests/integration/test_culling_display.py.
- [X] T049 [US3] Adaptar src/raceframe/ui/culling_view.py y comprobar el paquete en macOS.

- [X] T050 [US3] Probar incertidumbre de personas y ojos en tests/unit/test_culling_similarity.py.
- [X] T051 [US3] Proteger sin marcar revisión en src/raceframe/core/culling/analysis.py y validar la aplicación.
