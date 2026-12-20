Ejecutar la suite en Qt offscreen. Ensayar con carpetas temporales, JPEG inválidos, dos tandas, colisiones, cancelación, reanudación, enlaces, medios no permitidos y nuevo proceso. Verificar la app de prueba con --bundle-smoke.

## Resultados locales

En macOS Apple Silicon, 276 pruebas aprobadas con el detector local, Ruff y formato conformes. Firma ad hoc verificada y diagnóstico del paquete con dos originales, un movimiento y una restauración. Una prueba interrumpió un proceso tras el primer movimiento y otro proceso restauró la tanda.

Prueba adicional con tres tandas de mil entradas sintéticas pequeñas. Se movieron 195 apartadas y tres archivos dañados. Se conservaron 2.802 en origen y las 3.000 huellas e identidades coincidieron al restaurar. No extrapolar tiempos a JPEG de cámara. Volumen externo y detección desconocida simulados, sin prueba de tarjeta física.
