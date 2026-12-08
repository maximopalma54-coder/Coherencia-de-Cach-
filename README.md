# Simulador de coherencia MSI, MESI y MOESI
Python 3.10 o posterior. No requiere paquetes externos. Ejecutar desde esta carpeta.

```bash
python main.py --protocolo MSI --traza traces/T1.txt --modo paso
python main.py --protocolo MESI --traza traces/T1.txt --modo paso
python main.py --protocolo MOESI --traza traces/T1.txt --modo paso
python main.py --protocolo MOESI --traza traces/T1.txt --modo resumen
python -m unittest discover -s tests -v
python main.py --procs 4 --cache 8192 --bloque 32 --protocolo MOESI --traza traces/synthetic42.txt --generar --semilla 42 --csv results/summary.csv
```
Los CSV agregan una fila por ejecución. Las trazas de referencia usan 3 procesadores, caché de 1024 B y bloque de 32 B. La generación usa probabilidades entre 0 y 1. El modo paso muestra estados del bloque solicitado y eventos; el resumen exporta CSV. El verificador comprueba el bloque solicitado y el desalojado. El bus usa memoria si no existe una copia en M u O. La opción interna skip_invalidation solo se activa en una prueba negativa. No se fuerza un vaciado de cachés al terminar, siguiendo los contadores de referencia.

Módulos: main/config (entrada), trace_reader/trace_generator (trazas), cache/memory (almacenamiento), protocols (reglas), bus (snooping), simulator (motor), verifier (invariantes), metrics (estadísticas). MESI extiende las reglas de MSI; MOESI extiende MESI. resolve_fill resuelve E o S según la presencia de otras copias. Los tres protocolos comparten el mismo motor. results/validation.csv contiene 15 ejecuciones, results/*_steps.txt contiene sus trazas detalladas y results/tests.txt contiene el resultado de las pruebas automatizadas. results/synthetic.csv contiene una ejecución por protocolo con la misma traza de 100000 accesos y semilla 42, como comprobación preliminar. Los tres experimentos completos quedan pendientes.

Uso de IA: código desarrollado con asistencia de ChatGPT y verificado con pruebas automatizadas de referencia, negativas y de reproducibilidad. El equipo deberá revisar, comprender y declarar el uso en su reporte, y registrar sus contribuciones reales en Git.

## Experimentos completos
Desde la carpeta que contiene main.py:

    python -m pip install -r requirements.txt
    python -m experiments.run_all

Para ejecutar solo un experimento: `python -m experiments.run_all --experimento 1` (o 2 o 3).
Los CSV, trazas y gráficas quedan en results/experiment_1, experiment_2 y experiment_3.
La ejecución por defecto usa 100000 accesos y cinco semillas en E1 y E3; E2 usa 1000 escrituras por procesador. Los CSV de cada experimento se reemplazan al repetirlo; guarde una copia si necesita conservarlos. La opción --salida permite usar otra carpeta.
Para una prueba rápida (no válida como experimento final): `python -m experiments.run_all --accesos 100 --repeticiones 2 --salida results/prueba_rapida`.
