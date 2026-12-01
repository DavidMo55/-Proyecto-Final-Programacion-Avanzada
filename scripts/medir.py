"""[U1/U2/U4] Benchmark reproducible: calentamiento, mediana y memoria separada."""
from pathlib import Path
import sys,csv,time,statistics,json,platform,tracemalloc,gc
import numpy as np
import psutil
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
import modelo as m
from controlador import Controlador
OUT=ROOT/'resultados';OUT.mkdir(exist_ok=True)

def medir(fn,batch=1):
 fn();valores=[]
 for _ in range(5):
  t=time.perf_counter()
  for j in range(batch):resultado=fn()
  valores.append((time.perf_counter()-t)/batch)
 return statistics.median(valores),valores

def pico(fn):
 gc.collect();tracemalloc.start();a=fn();_,maximo=tracemalloc.get_traced_memory();tracemalloc.stop();return maximo

def main():
 rows=[]
 for d in (2,3):
  for n in (10,100,1000,10000,100000,1000000):
   p=m.validar_puntos(m.puntos(n,d));a=m.distancias_iterativas(p);b=m.distancias_vectoriales(p);err=float(np.max(np.abs(a-b)));assert np.allclose(a,b,rtol=1e-12,atol=1e-12)
   for nombre,fn in [('python_bucle',m.distancias_iterativas),('python_vector',m.distancias_vectoriales)]:
    t,series=medir(lambda:fn(p));peak=pico(lambda:fn(p))
    rows.append(dict(actividad='distancias',n=n,dimension=d,metodo=nombre,segundos=t,bytes_datos=p.nbytes+b.nbytes,pico_asignaciones_bytes=peak,error_maximo=err,profundidad=0,repeticiones=5,batch=1))
 for n in (10,100,1000,10000,100000,1000000,10000000):
  a=m.arreglo_ordenado(n);target=2*n-2
  for nombre,fn in [('python_iterativa',m.buscar_iterativo),('python_recursiva',m.buscar_recursivo)]:
   i,depth=fn(a,target);assert i==n-1
   t,_=medir(lambda:fn(a,target),batch=1000);peak=pico(lambda:fn(a,target))
   rows.append(dict(actividad='busqueda',n=n,dimension=1,metodo=nombre,segundos=t,bytes_datos=a.nbytes,pico_asignaciones_bytes=peak,error_maximo=0,profundidad=depth,repeticiones=5,batch=1000))
 with (OUT/'benchmark_python.csv').open('w') as f:
  w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
 # [U4] Estrés reproducible del controlador: RSS actual y memoria trazada, no solo nbytes.
 c=Controlador();proc=psutil.Process()
 def ciclo(i):
  c.ejecutar('fft',{'escala':'log' if i%2 else 'lineal'})
  c.ejecutar('svd',{'n':100,'k':i%10+1})
  c.ejecutar('oscilador',{'v0':i%4})
  try:c.ejecutar('fft',{'fs':880})
  except ValueError:pass
 for i in range(20):ciclo(i)
 gc.collect();tracemalloc.start();mem=[]
 for i in range(201):
  if i:ciclo(i)
  if i%20==0:
   gc.collect();current,peak=tracemalloc.get_traced_memory();mem.append({'ciclo':i,'rss_bytes':proc.memory_info().rss,'trazado_actual_bytes':current,'trazado_pico_bytes':peak,'entradas_cache':len(c.cache),'fft':c.conteos['fft'],'svd':c.conteos['svd']})
 tracemalloc.stop()
 assert c.conteos['fft']==1 and c.conteos['svd']==1
 with (OUT/'memoria_controlador.csv').open('w') as f:w=csv.DictWriter(f,fieldnames=mem[0]);w.writeheader();w.writerows(mem)
 c.ejecutar('liberar',{});assert len(c.cache)==0
 # [U2] Comparación de estructuras: vista vs copia y lista vs ndarray.
 array=np.arange(10000,dtype=np.int64);lista=list(range(10000))
 estructura={'ndarray_bytes':array.nbytes,'lista_bytes_estimados':sys.getsizeof(lista)+sum(sys.getsizeof(x) for x in lista),'slice_comparte':bool(np.shares_memory(array,array[100:200])),'copia_comparte':bool(np.shares_memory(array,array[100:200].copy()))}
 (OUT/'estructuras.json').write_text(json.dumps(estructura,indent=2))
 (OUT/'entorno.json').write_text(json.dumps({'fecha':'2026-11-28','sistema':platform.platform(),'python':sys.version,'numpy':np.__version__,'cpu':platform.machine(),'cpu_logicos':psutil.cpu_count(),'ram_total_bytes':psutil.virtual_memory().total,'metodo':'Mediana de 5 bloques; 1 calentamiento. Búsquedas: 1000 llamadas por bloque. Entrada, validación y gráficos excluidos. Memoria medida aparte con tracemalloc; RSS en estrés.'},indent=2))
 print('38 filas Python y 200 ciclos de estrés guardados. Cachés y resultados verificados.')
if __name__=='__main__':main()
