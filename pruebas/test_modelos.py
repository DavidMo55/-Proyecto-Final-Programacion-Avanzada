"""[U4] Contratos matemáticos y separación de capas, sin abrir una ventana."""
import ast
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import modelo as m
import modelo_senales as s
from controlador import Controlador

class Modelos(unittest.TestCase):
 def test_distancias_conocidas_y_equivalencia(self):
  p=np.array([[3.,4.],[0.,0.],[-5.,12.]])
  np.testing.assert_allclose(m.distancias_vectoriales(p),[5,0,13])
  for d in (2,3):
   p=m.puntos(1009,d);np.testing.assert_allclose(m.distancias_iterativas(p),m.distancias_vectoriales(p),rtol=1e-12,atol=1e-12)
   self.assertTrue(p.flags.c_contiguous)
 def test_contratos(self):
  for bad in (True,1.5,0,1000001):
   with self.assertRaises(ValueError):m.puntos(bad)
  with self.assertRaises(ValueError):m.validar_puntos([[np.nan,1]])
  with self.assertRaises(ValueError):m.filtro_radio(np.ones(2),-1)
 def test_busqueda_presente_ausente_vacia(self):
  for n in (0,1,10,10000):
   a=2*np.arange(n,dtype=np.int64)
   for v in (-1,0,2*(n-1),2*n+1):
    i,pi=m.buscar_iterativo(a,v);j,pj=m.buscar_recursivo(a,v)
    self.assertEqual(i,j);self.assertEqual(pi,pj)
    self.assertTrue(pi<=max(1,n.bit_length()))
    self.assertEqual(i,int(np.searchsorted(a,v)) if v in a else -1)
 def test_fft_impar_par_dc_nyquist(self):
  for n in (1000,1001):
   t=np.arange(n)/n;y=2+3*np.sin(2*np.pi*50*t)
   f,a=s.calcular_espectro_fft(y,n);self.assertAlmostEqual(a[0],2);self.assertAlmostEqual(a[50],3)
  _,a=s.calcular_espectro_fft((-1.)**np.arange(1000),1000);self.assertAlmostEqual(a[-1],1)
  with self.assertRaises(ValueError):s.sintetizar_senal(440,880,1)
 def test_oscilador(self):
  for z in (0,.15,.999999999):
   t,x,v=s.evaluar_amortiguamiento(2.5,z,3);self.assertAlmostEqual(x[0],1);self.assertAlmostEqual(v[0],3)
   energia=.5*(v*v+(2*np.pi*2.5*x)**2)
   self.assertTrue(np.all(np.diff(energia)<1e-9))
  for args in ((51,.1,0),(1,1,0),(1,.1,float('nan'))):
   with self.assertRaises(ValueError):s.evaluar_amortiguamiento(*args)
 def test_svd_identidad_error(self):
  f=s.calcular_svd_matriz(40)
  np.testing.assert_allclose((f.U*f.sigma)@f.Vt,f.A,atol=1e-12)
  _,e,r,b=s.reconstruir_svd(f,4)
  self.assertAlmostEqual(e,np.linalg.norm(f.sigma[4:])/np.linalg.norm(f.sigma));self.assertAlmostEqual(r,79.75)
 def test_cache_y_errores_atomicos(self):
  c=Controlador()
  with patch.object(s,'calcular_espectro_fft',wraps=s.calcular_espectro_fft) as fft:
   c.ejecutar('fft',{});c.ejecutar('fft',{'escala':'log'});self.assertEqual(fft.call_count,1)
   anterior=c.cache['fft']
   with self.assertRaises(ValueError):c.ejecutar('fft',{'fs':880})
   self.assertIs(c.cache['fft'],anterior)
  with patch.object(s,'calcular_svd_matriz',wraps=s.calcular_svd_matriz) as svd:
   c.ejecutar('svd',{'n':100,'k':1});c.ejecutar('svd',{'n':100,'k':7});self.assertEqual(svd.call_count,1)
   c.ejecutar('svd',{'n':250,'k':1});self.assertEqual(svd.call_count,2)
  c.ejecutar('liberar',{});self.assertFalse(c.cache)
 def test_modelos_sin_dependencias_graficas(self):
  root=Path(m.__file__).parent
  for name in ('modelo.py','modelo_senales.py'):
   tree=ast.parse((root/name).read_text())
   imports=[]
   for node in ast.walk(tree):
    if isinstance(node,ast.Import):imports.extend(x.name for x in node.names)
    if isinstance(node,ast.ImportFrom):imports.append(node.module or '')
   self.assertFalse(set(imports)&{'tkinter','streamlit','matplotlib','app','controlador'})
 def test_slots_y_vistas(self):
  r=m.Registro(1,0,8);self.assertFalse(hasattr(r,'__dict__'))
  a=np.arange(10);v=a[2:5];self.assertTrue(np.shares_memory(a,v));c=v.copy();self.assertFalse(np.shares_memory(a,c))

if __name__=='__main__':unittest.main(verbosity=2)
