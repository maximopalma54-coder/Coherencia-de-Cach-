"""Ejecuta los experimentos y genera CSV y gráficas reproducibles."""
import argparse
import csv
import statistics
from pathlib import Path
from config import Config
from protocols import PROTOCOLS
from simulator import Simulator
from trace_reader import read_trace
from trace_generator import generate

SEEDS = [42, 43, 44, 45, 46]
ROOT = Path(__file__).resolve().parents[1]

def write_csv(path, rows):
    with path.open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

def run_experiment(number, accesses=100000, repetitions=5, output=None):
    folder = Path(output or ROOT / 'results' / f'experiment_{number}')
    folder.mkdir(parents=True, exist_ok=True)
    traces = folder / 'traces'
    traces.mkdir(exist_ok=True)
    levels = {1: [5,20,50,80], 2: [4,16,32,64], 3: [2,4,8,16]}[number]
    variable = {1:'compartidos_pct', 2:'separacion_bytes', 3:'procesadores'}[number]
    rows, aggregates = [], []
    total = len(levels)*len(PROTOCOLS)*(1 if number==2 else repetitions)
    for level in levels:
        procs = level if number==3 else 4
        shared = level/100 if number==1 else .20
        config = Config(procs,8192,32)
        for seed in ([None] if number==2 else SEEDS[:repetitions]):
            trace = traces / f'E{number}_{level}_{seed}.txt'
            if number==2:
                with trace.open('w',encoding='utf-8') as f:
                    f.write(f'# procs=4 separacion={level} escrituras_por_procesador=1000\n')
                    for i in range(1000):
                        for p in range(4): f.write(f'P{p} W 0x{0x100+p*level:04X} {i+1}\n')
            else:
                generate(trace,procs,accesses,.30,shared,seed,32)
            for name, cls in PROTOCOLS.items():
                sim = Simulator(config,cls())
                m = sim.run(read_trace(trace,procs))
                m['mensajes_bus'] = m['busrd']+m['busrdx']+m['busupgr']
                m['mensajes_por_1000'] = 1000*m['mensajes_bus']/m['accesos']
                m['invalidaciones_por_1000'] = 1000*m['invalidaciones']/m['accesos']
                m['tasa_aciertos_pct'] = 100*m['aciertos']/m['accesos']
                row = dict(nivel=level, variable=variable, protocolo=name, semilla=seed if seed is not None else '-', traza=trace.name, procesadores=procs, cache_bytes=8192, bloque_bytes=32, escrituras_pct=100 if number==2 else 30, compartidos_pct='-' if number==2 else shared*100, separacion_bytes=level if number==2 else '-', **m, verificacion='OK')
                for p in range(16):
                    for k in ('accesos','aciertos','fallos'): row[f'P{p}_{k}'] = sim.metrics.per_proc[p][k] if p<procs else ''
                rows.append(row)
                write_csv(folder/'individuales.csv', rows)
                print(f'E{number} [{len(rows)}/{total}] {name} {variable}={level}, semilla={seed}: OK',flush=True)
    for level in levels:
        for name in PROTOCOLS:
            group = [r for r in rows if r['nivel']==level and r['protocolo']==name]
            agg = dict(nivel=level, variable=variable, protocolo=name, repeticiones=len(group))
            for key in m:
                vals = [r[key] for r in group]
                agg[key+'_media'] = statistics.mean(vals)
                agg[key+'_std'] = statistics.stdev(vals) if len(vals)>1 else 0
            aggregates.append(agg)
    write_csv(folder/'resumen.csv',aggregates)
    from .generate_plots import plot
    plot(number,folder,aggregates,levels,accesses,repetitions)

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--experimento',type=int,choices=[1,2,3])
    p.add_argument('--accesos',type=int,default=100000)
    p.add_argument('--repeticiones',type=int,choices=range(1,6),default=5)
    p.add_argument('--salida',type=Path)
    a=p.parse_args()
    if a.accesos<1: p.error('accesos debe ser positivo')
    import matplotlib
    for n in ([a.experimento] if a.experimento else [1,2,3]):
        run_experiment(n,a.accesos,a.repeticiones,a.salida/f'experiment_{n}' if a.salida else None)

if __name__=='__main__': main()
