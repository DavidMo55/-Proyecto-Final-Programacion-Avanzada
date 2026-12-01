"""[U3] Eventos -> validación -> modelo -> datos de vista; caché acotada."""
import threading
from time import perf_counter
import numpy as np
import modelo as m
import modelo_senales as s


def serie(x,y,maximo=1800):
    # [U3] Adaptador de presentación: limita transporte, sin alterar datos del modelo.
    if len(x)>maximo:
        edges=np.linspace(0,len(x),maximo//2+1,dtype=int);ids=[]
        for a,b in zip(edges[:-1],edges[1:]):
            if b>a:ids.extend(sorted({a+int(np.argmin(y[a:b])),a+int(np.argmax(y[a:b]))}))
        idx=np.asarray(ids);x=x[idx];y=y[idx]
    return {'x':np.asarray(x).tolist(),'y':np.asarray(y).tolist()}


class Controlador:
    __slots__=('cache','conteos','lock')
    def __init__(self):
        # [U2/U3] Diccionario de 4 claves fijas; no crece con cada configuración.
        self.cache={};self.conteos={'distancias':0,'busqueda':0,'fft':0,'svd':0}
        self.lock=threading.Lock()
    def conservar(self,clave,parametros,calcular):
        previo=self.cache.get(clave)
        if previo is None or previo[0]!=parametros:
            nuevo=calcular()  # [U3] Confirmación solo tras éxito; error conserva lo anterior.
            self.cache[clave]=(parametros,nuevo);self.conteos[clave]+=1
        return self.cache[clave][1]
    def ejecutar(self,accion,p):
        if not self.lock.acquire(blocking=False):raise RuntimeError('Hay un cálculo en curso. Espera a que termine.')
        try:return self._ejecutar(accion,p)
        finally:self.lock.release()
    def _ejecutar(self,accion,p):
        if accion=='distancias':
            n=m.entero(p.get('n',10000),'N',1,1_000_000);d=m.entero(p.get('d',3),'Dimensión',2,3)
            radio=s.finito(p.get('radio',50),'Radio')
            if radio<0:raise ValueError('El radio no puede ser negativo.')
            def calcular():
                puntos=m.validar_puntos(m.puntos(n,d));t=perf_counter();a=m.distancias_iterativas(puntos);ti=perf_counter()-t
                t=perf_counter();b=m.distancias_vectoriales(puntos);tv=perf_counter()-t
                if not np.allclose(a,b,rtol=1e-12,atol=1e-12):raise ArithmeticError('Las implementaciones no coinciden.')
                return puntos,b,ti,tv,float(np.max(np.abs(a-b)))
            puntos,r,ti,tv,error=self.conservar('distancias',(n,d),calcular)
            mascara=m.filtro_radio(r,radio)
            return {'titulo':'Distancias al origen','metricas':{'Escalar (ms)':ti*1000,'Vectorial (ms)':tv*1000,'Aceleración (×)':ti/tv,'Error máximo':error,'Dentro del radio':int(mascara.sum()),'Datos + resultado (MiB)':(puntos.nbytes+r.nbytes)/2**20},'graficas':[dict(serie(np.arange(n),r),titulo='Distancia por índice (muestra visual)',xlabel='Índice',ylabel='Distancia',color='#087e8b')],'conteo':self.conteos['distancias'],'nota':'Cronometría de una ejecución en la interfaz. El reporte usa medianas de repeticiones; la generación y la validación quedan fuera del tiempo.'}
        if accion=='busqueda':
            n=m.entero(p.get('n',1000000),'N',1,10_000_000);objetivo=m.entero(p.get('objetivo',2*n-2),'Objetivo',-1,20_000_000)
            a=self.conservar('busqueda',(n,),lambda:m.arreglo_ordenado(n))
            t=perf_counter();i,pi=m.buscar_iterativo(a,objetivo);ti=perf_counter()-t
            t=perf_counter();j,pr=m.buscar_recursivo(a,objetivo);tr=perf_counter()-t
            if i!=j:raise ArithmeticError('Las búsquedas no coinciden.')
            return {'titulo':'Búsqueda binaria','metricas':{'Índice encontrado':i,'Iterativa (µs)':ti*1e6,'Recursiva (µs)':tr*1e6,'Comparaciones':pi,'Profundidad activa':pr,'Arreglo (MiB)':a.nbytes/2**20},'graficas':[dict(serie(np.arange(pi+1),np.maximum(1,n/2.0**np.arange(pi+1))),titulo='Reducción teórica del intervalo',xlabel='Paso',ylabel='Elementos',logy=True)],'conteo':self.conteos['busqueda'],'nota':'Arreglo ordenado de enteros pares. -1 indica ausente. Ambas búsquedas son O(log N); solo la recursiva usa una pila O(log N).'}
        if accion=='fft':
            f=s.finito(p.get('f',440),'Frecuencia');fs=s.finito(p.get('fs',10000),'Muestreo');dur=s.finito(p.get('duracion',1),'Duración')
            if p.get('escala','lineal') not in ('lineal','log'):raise ValueError('Escala no válida.')
            def calcular():
                t,y=s.sintetizar_senal(f,fs,dur);v,a=s.calcular_espectro_fft(y,fs);return t,y,v,a
            t,y,v,a=self.conservar('fft',(f,fs,dur),calcular);idx=int(np.argmax(a));lim=min(len(t),int(.02*fs)+1);start=1 if p.get('escala')=='log' else 0
            return {'titulo':'Señal y espectro','metricas':{'Pico (Hz)':float(v[idx]),'Amplitud':float(a[idx]),'Muestras':len(t),'FFT ejecutadas':self.conteos['fft']},'graficas':[dict(serie(t[:lim],y[:lim]),titulo='Ventana temporal de hasta 20 ms',xlabel='Tiempo (s)',ylabel='Amplitud'),dict(serie(v[start:],a[start:]),titulo='Espectro unilateral normalizado',xlabel='Frecuencia (Hz)',ylabel='Amplitud',logx=start==1)],'conteo':self.conteos['fft'],'nota':'Se exige fs > 2f. Cambiar la escala reutiliza la FFT almacenada; en log se omite DC.'}
        if accion=='oscilador':
            t,x,v=s.evaluar_amortiguamiento(p.get('f',2.5),p.get('zeta',.15),p.get('v0',0))
            return {'titulo':'Oscilador amortiguado','metricas':{'x(0)':float(x[0]),'v(0)':float(v[0]),'Muestras':len(t)},'graficas':[dict(serie(t,x),titulo='Evolución temporal',xlabel='Tiempo (s)',ylabel='Desplazamiento'),dict(serie(x,v,maximo=3000),titulo='Plano de fase',xlabel='Desplazamiento',ylabel='Velocidad')],'conteo':0,'nota':'Modelo lineal libre. Dominio: 0 < f ≤ 50 Hz y 0 ≤ zeta < 1. Reiniciar restaura los valores nominales.'}
        if accion=='svd':
            n=m.entero(p.get('n',100),'n',10,500);k=m.entero(p.get('k',7),'k',1,n//10)
            factores=self.conservar('svd',(n,),lambda:s.calcular_svd_matriz(n))
            Ak,e,r,mem=s.reconstruir_svd(factores,k)
            return {'titulo':'Compresión mediante SVD','metricas':{'Error Frobenius relativo':e,'Reducción teórica (%)':r,'Ejecuciones SVD':self.conteos['svd'],'Arreglos con Aₖ (MiB)':mem/2**20},'graficas':[dict(serie(np.arange(1,n+1),factores.sigma),titulo='Valores singulares y corte seleccionado',xlabel='Componente',ylabel='Valor singular',logy=True,corte=k)],'conteo':self.conteos['svd'],'nota':'El ahorro corresponde a factores truncados, no a RAM liberada. Cambiar k reconstruye Aₖ sin repetir la factorización.'}
        if accion=='liberar':
            self.cache.clear();return {'titulo':'Memoria de trabajo liberada','metricas':{'Entradas de caché':0},'graficas':[],'conteo':0,'nota':'Se liberaron las referencias a los datos; el asignador del sistema puede conservar memoria reservada.'}
        raise ValueError('Actividad no reconocida.')
