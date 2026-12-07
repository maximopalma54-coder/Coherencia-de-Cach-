import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def plot(number,folder,rows,levels,accesses,repetitions):
    metrics={1:['mensajes_bus','trafico_bytes','intervenciones','invalidaciones','act_memoria','writebacks'],2:['fallos_escritura','invalidaciones','intervenciones','trafico_bytes'],3:['mensajes_por_1000','invalidaciones_por_1000','trafico_bytes']}[number]
    xlabel={1:'Accesos compartidos (%)',2:'Separación (bytes)',3:'Procesadores'}[number]
    for metric in metrics:
        fig,ax=plt.subplots(figsize=(8,5))
        for i,name in enumerate(('MSI','MESI','MOESI')):
            group=[r for r in rows if r['protocolo']==name]
            y=[r[metric+'_media'] for r in group]; e=[r[metric+'_std'] for r in group]
            x=list(range(len(levels)))
            if number==3: ax.errorbar(x,y,yerr=e,marker='o',capsize=4,label=name)
            else: ax.bar([v+(i-1)*.25 for v in x],y,width=.25,yerr=e if number==1 else None,capsize=3,label=name)
        ax.set_xticks(range(len(levels)),levels); ax.set_xlabel(xlabel); ax.set_ylabel(metric.replace('_',' ')); ax.set_title(f'Experimento {number}: {metric.replace("_"," ")}'); ax.legend(); ax.grid(axis='y',alpha=.2)
        note='4 procesadores; 4000 escrituras; sin semillas' if number==2 else f'{accesses} accesos; 30% escrituras; semillas {list(range(42,42+repetitions))}; '+('4 procesadores' if number==1 else '20% compartidos')
        fig.text(.5,.02,'Caché 8 KB; bloque 32 B. '+note,ha='center',fontsize=8,wrap=True); fig.tight_layout(rect=(0,.08,1,1)); fig.savefig(folder/f'{metric}.png',dpi=160); plt.close(fig)
