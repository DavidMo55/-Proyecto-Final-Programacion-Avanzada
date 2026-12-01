"""Figuras científicas y transcripción visual de fragmentos reales del código."""
from pathlib import Path
import sys,csv,json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
import modelo as m
import modelo_senales as s
OUT=ROOT/'capturas';OUT.mkdir(exist_ok=True)
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':160,'savefig.dpi':260,'axes.titleweight':'bold','axes.grid':True,'grid.alpha':.18,'font.family':'DejaVu Sans'})
C=['#087e8b','#b04a37','#475db0']
rows=list(csv.DictReader((ROOT/'resultados/benchmark_python.csv').open()));cpp=list(csv.DictReader((ROOT/'resultados/benchmark_cpp.csv').open()))
def save(fig,name):fig.savefig(OUT/name,bbox_inches='tight',facecolor='white');plt.close(fig)
fig,axs=plt.subplots(1,2,figsize=(9,3.5),layout='constrained')
for ax,d in zip(axs,(2,3)):
 for method,color,label in [('python_bucle',C[1],'Python · bucle'),('python_vector',C[0],'Python · vector'),('cpp_bucle',C[2],'C++ · bucle -O2')]:
  rr=[r for r in rows+cpp if r['actividad']=='distancias' and int(r['dimension'])==d and r['metodo']==method];ax.loglog([int(r['n'])for r in rr],[1000*float(r['segundos'])for r in rr],'-o',color=color,label=label,markersize=4)
 ax.set(title=f'Distancias en {d}D',xlabel='Número de puntos N',ylabel='Mediana de tiempo (ms)');ax.legend(fontsize=7)
save(fig,'01_tiempos_distancias.png')
p=m.puntos(1009,3);r=m.distancias_vectoriales(p);fig,axs=plt.subplots(1,2,figsize=(8,3.5),layout='constrained');im=axs[0].scatter(p[:,0],p[:,1],c=r,s=6,cmap='viridis');axs[0].set(xlabel='x',ylabel='y',title='Proyección de puntos 3D');fig.colorbar(im,ax=axs[0],label='Distancia 3D');axs[1].hist(r,bins=24,color=C[0]);axs[1].set(xlabel='Distancia',ylabel='Frecuencia',title='Distribución procesada');save(fig,'02_datos_distancias.png')
fig,axs=plt.subplots(1,2,figsize=(9,3.5),layout='constrained')
for method,color,label in [('python_iterativa',C[0],'Python iterativa'),('python_recursiva',C[1],'Python recursiva'),('cpp_iterativa',C[2],'C++ iterativa'),('cpp_recursiva','#9b7413','C++ recursiva')]:
 rr=[r for r in rows+cpp if r['actividad']=='busqueda' and r['metodo']==method];axs[0].loglog([int(r['n'])for r in rr],[1e6*float(r['segundos'])for r in rr],'-o',label=label,color=color,markersize=3)
rr=[r for r in rows if r['metodo']=='python_recursiva'];axs[1].semilogx([int(r['n'])for r in rr],[int(r['profundidad'])for r in rr],'-o',color=C[1]);axs[0].set(title='Búsqueda binaria',xlabel='Elementos N',ylabel='Mediana por búsqueda (µs)');axs[0].legend(fontsize=7);axs[1].set(title='Profundidad recursiva observada',xlabel='Elementos N',ylabel='Comparaciones / niveles');save(fig,'03_busqueda.png')
fig,axs=plt.subplots(1,2,figsize=(9,3.5),layout='constrained')
for method,color,label in [('python_iterativa',C[0],'Iterativa'),('python_recursiva',C[1],'Recursiva')]:
 rr=[r for r in rows if r['metodo']==method];axs[0].semilogx([int(r['n'])for r in rr],[int(r['pico_asignaciones_bytes'])for r in rr],'-o',label=label,color=color)
axs[0].set(title='Asignaciones durante la búsqueda',xlabel='Elementos N',ylabel='Pico trazado (bytes)');axs[0].legend(fontsize=8)
e=json.loads((ROOT/'resultados/estructuras.json').read_text());axs[1].bar(['ndarray int64','Lista de enteros'],[e['ndarray_bytes']/1024,e['lista_bytes_estimados']/1024],color=[C[0],C[1]]);axs[1].set(title='Almacenamiento de 10000 enteros',ylabel='KiB (estimación para la lista)');save(fig,'04_memoria_estructuras.png')
t,y=s.sintetizar_senal();f,a=s.calcular_espectro_fft(y,10000);fig,axs=plt.subplots(1,2,figsize=(9,3.5),layout='constrained');axs[0].plot(t[:201],y[:201],color=C[0]);axs[0].set(title='Seno de 440 Hz',xlabel='Tiempo (s)',ylabel='Amplitud');axs[1].plot(f,a,color=C[0]);axs[1].annotate('440 Hz; amplitud ≈ 1',xy=(440,a[440]),xytext=(1350,.82),arrowprops={'arrowstyle':'->'});axs[1].set(title='FFT unilateral',xlabel='Frecuencia (Hz)',ylabel='Amplitud');save(fig,'05_fft.png')
t,x,v=s.evaluar_amortiguamiento(2.5,.15,3);fig,axs=plt.subplots(1,2,figsize=(9,3.5),layout='constrained');axs[0].plot(t,x,color=C[0]);axs[0].set(title='Desplazamiento amortiguado',xlabel='Tiempo (s)',ylabel='x(t)');axs[1].plot(x,v,color=C[1]);axs[1].plot(x[0],v[0],'ko',markersize=4,label='Inicio: x=1, v=3');axs[1].legend(fontsize=8);axs[1].set(title='Plano de fase',xlabel='Desplazamiento',ylabel='Velocidad');save(fig,'06_oscilador.png')
f=s.calcular_svd_matriz(100);ak,err,red,ram=s.reconstruir_svd(f,7);fig,axs=plt.subplots(1,2,figsize=(9,3.5),layout='constrained');axs[0].semilogy(np.arange(1,101),f.sigma,color=C[0]);axs[0].axvline(7,color=C[1],ls='--',label='k = 7');axs[0].legend(fontsize=8);axs[0].set(title='Valores singulares',xlabel='Componente',ylabel='Valor singular (log)');im=axs[1].imshow(ak,cmap='coolwarm');axs[1].set(title='Reconstrucción de rango 7',xlabel='Columna',ylabel='Fila');fig.colorbar(im,ax=axs[1],shrink=.8);save(fig,'07_svd.png')
mem=list(csv.DictReader((ROOT/'resultados/memoria_controlador.csv').open()));fig,axs=plt.subplots(1,2,figsize=(9,3.5),layout='constrained');xx=[int(r['ciclo']) for r in mem];axs[0].plot(xx,[int(r['rss_bytes'])/2**20 for r in mem],'-o',color=C[0]);axs[0].set(title='Memoria residente del proceso',xlabel='Ciclos tras calentamiento',ylabel='RSS (MiB)');axs[1].plot(xx,[int(r['trazado_actual_bytes'])for r in mem],'-o',color=C[1]);axs[1].set(title='Memoria trazada retenida',xlabel='Ciclos',ylabel='Bytes (incluye registro de medición)');save(fig,'08_estres_memoria.png')
fig,ax=plt.subplots(figsize=(7,3),layout='constrained');ax.plot(range(1,6),[1,1,2,2,3],'-o',color=C[0]);ax.set(xticks=range(1,6),xticklabels=['100 / 1','100 / 7','250 / 1','250 / 25','100 / 1'],yticks=[1,2,3],xlabel='Configuración n / k',ylabel='Ejecuciones de SVD',title='Caché de una sola dimensión activa');save(fig,'09_cache.png')
# Figuras de código: extracción de texto real, numeración y rótulo explícito; no pantalla simulada.
fontpath=Path('/System/Library/Fonts/Supplemental');font=ImageFont.truetype(str(fontpath/'Courier New.ttf'),22);bold=ImageFont.truetype(str(fontpath/'Arial Bold.ttf'),26)
def code(name,source,start,end):
 lines=(ROOT/source).read_text().splitlines();part=list(enumerate(lines[start-1:end],start));width=max(1350,int(max(font.getlength(line) for _,line in part)+130));height=110+len(part)*31
 im=Image.new('RGB',(width,height),'#f7f9fb');d=ImageDraw.Draw(im);d.rectangle((0,0,width,65),fill='#102c3d');d.text((28,18),f'Código fuente · {source} · líneas {start}–{end}',font=bold,fill='white')
 for row,(n,line)in enumerate(part):
  y=85+row*31;d.text((18,y),str(n),font=font,fill='#738391');d.text((100,y),line,font=font,fill='#087e8b' if '[U' in line or '[IA' in line else '#193041')
 im.save(OUT/name)
code('10_codigo_vectorizacion.png','src/modelo.py',41,49)
code('11_codigo_recursion.png','src/modelo.py',73,85)
code('12_codigo_cache.png','src/controlador.py',19,34)
code('13_codigo_despliegue.png','src/app.py',10,20)
code('14_codigo_cpp.png','cpp/laboratorio.cpp',14,22)
summary={'svd_n100_k7':{'error':err,'reduccion':red,'arreglos_bytes':ram},'fft':{'pico_hz':440,'amplitud':float(a[440])},'memoria':{'rss_inicio_mib':int(mem[0]['rss_bytes'])/2**20,'rss_final_mib':int(mem[-1]['rss_bytes'])/2**20,'trazado_inicio':int(mem[0]['trazado_actual_bytes']),'trazado_final':int(mem[-1]['trazado_actual_bytes'])}}
(ROOT/'resultados/resumen.json').write_text(json.dumps(summary,indent=2))
print('14 figuras generadas a partir de resultados y código fuente.')
