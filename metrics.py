import csv
from pathlib import Path

class Metrics:
    def __init__(self, procs, block):
        self.block = block
        self.count = dict.fromkeys(('accesos','aciertos','fallos','busrd','busrdx','busupgr','intervenciones','invalidaciones','act_memoria','writebacks','fallos_escritura'), 0)
        self.per_proc = [dict(accesos=0, aciertos=0, fallos=0) for _ in range(procs)]

    def access(self, p, hit, operation):
        key = 'aciertos' if hit else 'fallos'
        self.count['accesos'] += 1
        self.count[key] += 1
        self.per_proc[p]['accesos'] += 1
        self.per_proc[p][key] += 1
        if not hit and operation == 'W': self.count['fallos_escritura'] += 1

    def summary(self):
        c = self.count.copy()
        c['trafico_bytes'] = (4+self.block)*(c['busrd']+c['busrdx']+c['writebacks'])+4*c['busupgr']
        return c

    def export(self, path, protocol, trace, seed, config):
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        row = dict(protocolo=protocol, traza=trace, semilla=seed, procesadores=config.procs, cache_bytes=config.cache, bloque_bytes=config.block, **self.summary())
        for p, counts in enumerate(self.per_proc):
            for k,v in counts.items(): row[f'P{p}_{k}'] = v
        # Cabecera fija para configuraciones de 2 a 16 procesadores.
        for p in range(config.procs,16):
            for k in ('accesos','aciertos','fallos'): row[f'P{p}_{k}'] = ''
        with path.open('a', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=list(row))
            if f.tell() == 0: writer.writeheader()
            writer.writerow(row)
