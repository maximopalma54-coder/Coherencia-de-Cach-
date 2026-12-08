import argparse
from pathlib import Path
from config import Config
from protocols import PROTOCOLS
from simulator import Simulator
from trace_reader import read_trace
from trace_generator import generate

def main():
    p = argparse.ArgumentParser(description='Simulador funcional MSI, MESI y MOESI')
    p.add_argument('--procs',type=int,default=3)
    p.add_argument('--cache',type=int,default=1024)
    p.add_argument('--bloque',type=int,default=32)
    p.add_argument('--protocolo',choices=list(PROTOCOLS),default='MSI')
    p.add_argument('--modo',choices=['paso','resumen'],default='resumen')
    p.add_argument('--traza',required=True)
    p.add_argument('--csv',default='results/summary.csv')
    p.add_argument('--generar',action='store_true')
    p.add_argument('--accesos',type=int,default=100000)
    p.add_argument('--escrituras',type=float,default=.30)
    p.add_argument('--compartidos',type=float,default=.20)
    p.add_argument('--semilla',type=int,default=42)
    args=p.parse_args()
    try:
        config=Config(args.procs,args.cache,args.bloque)
        if args.generar:
            Path(args.traza).parent.mkdir(parents=True,exist_ok=True)
            generate(args.traza,args.procs,args.accesos,args.escrituras,args.compartidos,args.semilla,args.bloque)
        sim=Simulator(config, PROTOCOLS[args.protocolo]())
        result=sim.run(read_trace(args.traza,args.procs),args.modo=='paso')
        print(f'\nRESUMEN {args.protocolo}')
        for k,v in result.items(): print(f'{k:22s} {v}')
        for i,c in enumerate(sim.metrics.per_proc): print(f'P{i}: {c}')
        print(f'Autoverificación correcta en {result["accesos"]} accesos.')
        if args.modo=='resumen': sim.metrics.export(args.csv,args.protocolo,args.traza,args.semilla if args.generar else '-',config)
    except (ValueError,RuntimeError,OSError) as e: p.exit(1,f'ERROR: {e}\n')

if __name__=='__main__': main()
