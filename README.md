
Simulador académico desarrollado en **Python** para comparar los protocolos de coherencia **MSI, MESI y MOESI** en un sistema multiprocesador con memoria compartida.

Permite analizar accesos a caché, cambios de estado y tráfico de coherencia a partir de trazas de lectura y escritura.

## Características

- **2 a 16 procesadores**, cada uno con caché privada de correspondencia directa.
- Tamaño de caché y de bloque configurables.
- Políticas **write-back** y **write-allocate**; bus compartido atómico.
- Protocolos **MSI**, **MESI** y **MOESI**.
- Ejecución en modo resumen y seguimiento paso a paso.
- Contadores de aciertos, fallos, mensajes de bus, invalidaciones, intervenciones y tráfico; resultados en CSV según la configuración del proyecto.

## Requisitos e instalación
Se necesita **Python 3**. Descarga el archivo .zip, extrae en una carpeta y abre una terminal en la carpeta donde esté `main.py`.

```bash
python --version
python main.py --help
```

Con el archivo `requirements.txt`, instala las dependencias con:

```bash
python -m pip install -r requirements.txt
```

## Cómo ejecutar el simulador

El siguiente es el comando de ejecución documentado para el proyecto:

```bash
python main.py --procs 3 --cache 1024 --bloque 32 --protocolo MESI --modo resumen --traza traces/T2.txt
```

| Parámetro | Descripción |
|---|---|
| `--procs` | Número de procesadores (2–16). |
| `--cache` | Tamaño de cada caché en bytes. |
| `--bloque` | Tamaño de bloque en bytes. |
| `--protocolo` | `MSI`, `MESI` o `MOESI`. |
| `--modo` | Forma de visualizar la ejecución (por ejemplo, `resumen`). |
| `--traza` | Ruta al archivo de operaciones. |

Para comparar los protocolos, ejecuta **la misma traza y configuración** cambiando solo `--protocolo`.

## Formato de las trazas

Cada línea indica el **procesador**, la **operación** (`R` lectura, `W` escritura), la **dirección** y, si es escritura, el **valor**. Los procesadores se numeran desde `P0`.

Crea `traces/T2.txt` con este contenido:

```text
# Accesos privados a un bloque
P0 R 0x0080
P0 W 0x0080 5
P0 R 0x0080
P0 W 0x0080 6
```

Las instrucciones se procesan en el orden del archivo. Se ignoran comentarios y líneas vacías según el lector de trazas descrito en el proyecto.

## Protocolos implementados

| Protocolo | Estados | Diferencia principal |
|---|---|---|
| **MSI** | M, S, I | Requiere exclusividad antes de escribir. |
| **MESI** | M, E, S, I | `E` permite escribir un bloque privado sin mensaje adicional. |
| **MOESI** | M, O, E, S, I | `O` permite compartir un dato modificado sin actualizar de inmediato la memoria. |

## Resultados e interpretación

El simulador registra **hits/misses**, solicitudes `BusRd`, `BusRdX`, `BusUpgr`, invalidaciones, intervenciones, actualizaciones de memoria, *writebacks* y **tráfico en bytes**.
