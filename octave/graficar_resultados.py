"""Graficas de datos medidos por Octave; requiere matplotlib, no ejecuta los modelos."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
root=Path(__file__).resolve().parents[1]
rows=list(csv.DictReader((root/'resultados/benchmark_octave.csv').open()))
fig,ax=plt.subplots(1,3,figsize=(15,4.2))
for d in [2,3]:
 for method,label in [('octave_bucle','Octave · bucle'),('octave_vector','Octave · vector')]:
  rr=[r for r in rows if int(r['dimension'])==d and r['metodo']==method]
  ax[d-2].loglog([int(r['n']) for r in rr],[float(r['segundos'])*1000 for r in rr],'-o',label=label)
 ax[d-2].set(title=f'Distancias {d}D',xlabel='Número de puntos N',ylabel='Mediana (ms)')
for method,label in [('octave_iterativa','Octave · iterativa'),('octave_recursiva','Octave · recursiva')]:
 rr=[r for r in rows if r['metodo']==method];ax[2].semilogx([int(r['n']) for r in rr],[float(r['segundos'])*1e6 for r in rr],'-o',label=label)
ax[2].set(title='Búsqueda binaria',xlabel='Elementos N',ylabel='Mediana por búsqueda (µs)')
for a in ax:a.grid(alpha=.2);a.legend(fontsize=8)
fig.tight_layout();fig.savefig(root/'capturas/15_resultados_octave.png',dpi=240);plt.close(fig)
