"""[U4] Caja negra del binario copiado: cwd ajeno, entorno mínimo y recursos incluidos."""
import csv,json,os,subprocess,sys,tempfile,shutil,time,urllib.request,urllib.error
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def main():
 resultados=[]
 with tempfile.TemporaryDirectory(prefix='laboratorio_portable_') as tmp:
  tmp=Path(tmp);dest=tmp/'Aplicacion con espacios'
  shutil.copytree(ROOT/'distribucion/LaboratorioCientifico',dest,symlinks=True)
  exe=dest/'LaboratorioCientifico';env={'PATH':'/usr/bin:/bin','HOME':str(tmp),'TMPDIR':str(tmp)}
  r=subprocess.run([str(exe),'--self-test'],cwd=tmp,env=env,capture_output=True,text=True,check=True);resultados.append({'prueba':'binario_reubicado_autoprueba','resultado':r.stdout.strip()})
  p=subprocess.Popen([str(exe),'--no-browser'],cwd=tmp,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
  try:
   line=p.stdout.readline().strip();assert line.startswith('LAB_URL=');url=line.split('=',1)[1]
   info=json.load(urllib.request.urlopen(url+'/api/info'));assert info['empaquetado']
   def post(action,data,valid=True):
    request=urllib.request.Request(url+'/api/'+action,data=json.dumps(data).encode(),headers={'Content-Type':'application/json','X-Lab-Token':info['token']},method='POST')
    try:
     result=json.load(urllib.request.urlopen(request,timeout=60));assert valid;return result
    except urllib.error.HTTPError as e:
     assert not valid and e.code==400;return json.load(e)
   for resource in ('/','/vista.js','/estilos.css'):assert urllib.request.urlopen(url+resource).status==200
   r=post('distancias',{'n':1000,'d':3});assert r['metricas']['Error máximo']<1e-10
   r=post('busqueda',{'n':10000000,'objetivo':19999998});assert r['metricas']['Índice encontrado']==9999999 and r['metricas']['Profundidad activa']==24
   r=post('fft',{});assert r['metricas']['Pico (Hz)']==440 and r['conteo']==1
   for i in range(100):assert post('fft',{'escala':'log' if i%2 else 'lineal'})['conteo']==1
   post('fft',{'fs':880},False);assert post('fft',{})['conteo']==1
   post('oscilador',{'zeta':1},False);r=post('oscilador',{});assert r['metricas']['v(0)']==0
   seq=[]
   for n,k in ((100,1),(100,7),(250,1),(250,25),(100,1)):
    r=post('svd',{'n':n,'k':k});seq.append(r['conteo'])
   assert seq==[1,1,2,2,3]
   resultados.extend([{'prueba':'recursos_HTTP','resultado':'HTML, JS y CSS incluidos; código 200'}, {'prueba':'búsqueda_10_millones','resultado':'índice 9999999; profundidad 24'}, {'prueba':'100_escalas_FFT','resultado':'contador constante en 1; pico 440 Hz'}, {'prueba':'entradas_inválidas_y_reinicio_nominal','resultado':'HTTP 400; modelo válido conservado'}, {'prueba':'cache_SVD','resultado':seq}])
   assert post('liberar',{})['metricas']['Entradas de caché']==0
   post('cerrar',{});p.wait(timeout=10);assert p.returncode==0
  finally:
   if p.poll() is None:p.terminate();p.wait(timeout=10)
 # [U1/U4] Igualdad entre C++ nativo y Python con los mismos datos deterministas.
 sys.path.insert(0,str(ROOT/'src'));import modelo as m
 cpp=ROOT/'distribucion/laboratorio_cpp_macos_arm64'
 r=subprocess.run([str(cpp),'--muestra'],capture_output=True,text=True,check=True)
 maxerr=0
 for line in r.stdout.splitlines():
  d,i,value=line.split(',');expected=m.distancias_vectoriales(m.puntos(10,int(d)))[int(i)];maxerr=max(maxerr,abs(expected-float(value)))
 assert maxerr<1e-10
 resultados.append({'prueba':'equivalencia_C++_Python_20_distancias','error_maximo':maxerr})
 (ROOT/'resultados/pruebas_distribucion.json').write_text(json.dumps(resultados,ensure_ascii=False,indent=2))
 print('Caja negra del ejecutable reubicado: todas las verificaciones correctas.')
if __name__=='__main__':main()
