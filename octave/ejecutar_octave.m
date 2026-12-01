function ejecutar_octave(medir)
% [U4] Entrada reproducible: octave --quiet --eval "addpath('octave'); ejecutar_octave(true)"
% Vista de consola; los modelos y el controlador no dependen de esta salida.
 if nargin<1, medir=false; end
 raiz=fileparts(fileparts(mfilename('fullpath'))); salida=fullfile(raiz,'resultados');
 if ~exist(salida,'dir'), mkdir(salida); end
 log=fopen(fullfile(salida,'pruebas_octave.log'),'w'); cleanup=onCleanup(@() fclose(log));
 fprintf(log,'GNU Octave %s\nFecha: %s\n',version,datestr(now,31));
 for d=[2 3]
  p=modelo_octave('puntos',1000,d); a=modelo_octave('distancias',p,false); b=modelo_octave('distancias',p,true); assert(max(abs(a-b))<1e-10);
 end
 assert(isequal(modelo_octave('distancias',[3 4;0 0;5 12],true),[5;0;13]));
 for n=[0 10 1000 10000000]
  a=int64(2)*int64((0:n-1)');
  for obj=[-1 2*(n-1) 2*n+1]
   [i,c]=modelo_octave('buscar',a,obj,false); [j,h]=modelo_octave('buscar',a,obj,true);
   assert(i==j&&c==h); if n>0, assert(h<=floor(log2(n))+1); end
  end
 end
 fprintf(log,'PASS distancias conocidas y equivalencia 2D/3D; busquedas hasta 10000000, presentes y ausentes.\n');
 p=struct('f',440,'fs',10000,'duracion',1,'escala','lineal'); estado=[];
 for i=1:100
  p.escala=mod(i,2); [r,estado]=controlador_octave('fft',p,estado);
 end
 [amplitud,pos]=max(r.a); pico=r.f(pos); assert(pico==440&&abs(amplitud-1)<1e-12&&estado.fft_n==1);
 fallo=false; try, modelo_octave('fft',440,880,1); catch, fallo=true; end; assert(fallo);
 [~,~,freq,amp]=modelo_octave('fft',3,101,1); assert(abs(amp(4)-1)<1e-12&&freq(4)==3);
 [t,x,v]=modelo_octave('oscilador',2.5,.15,3); assert(abs(x(1)-1)<1e-12&&abs(v(1)-3)<1e-12);
 energia=(v.^2+(2*pi*2.5)^2*x.^2)/2; assert(all(diff(energia)<1e-9));
 fallo=false; try, modelo_octave('oscilador',2.5,1,0); catch, fallo=true; end; assert(fallo);
 fprintf(log,'PASS FFT par/impar, pico 440 Hz, 100 escalas sin recalculo; validacion Nyquist; oscilador y energia.\n');
 A=dlmread(fullfile(raiz,'octave','matriz_comun_100.csv'),',');
 [r1,estado]=controlador_octave('svd',struct('A',A,'k',1),estado);
 [r7,estado]=controlador_octave('svd',struct('A',A,'k',7),estado);
 assert(estado.svd_n==1&&r7.error<=r1.error);
 esperado=sqrt(sum(r7.singulares(8:end).^2)/sum(r7.singulares.^2)); assert(abs(esperado-r7.error)<1e-12);
 [~,estado]=controlador_octave('svd',struct('A',eye(250),'k',1),estado);
 [~,estado]=controlador_octave('svd',struct('A',A,'k',7),estado); assert(estado.svd_n==3);
 [~,estado]=controlador_octave('liberar',struct(),estado); assert(~isfield(estado,'factores')&&~isfield(estado,'fft'));
 fprintf(log,'PASS SVD, identidad del error, cache 1-1-2-3 y liberacion.\nTODAS LAS PRUEBAS CORRECTAS\n');
 fid=fopen(fullfile(salida,'resumen_octave.csv'),'w'); fprintf(fid,'metrica,valor\nfft_pico_hz,%.17g\nfft_amplitud,%.17g\noscilador_x0,%.17g\noscilador_v0,%.17g\nsvd_error_n100_k7,%.17g\nsvd_reduccion_pct,%.17g\n',pico,amplitud,x(1),v(1),r7.error,r7.reduccion); fclose(fid);
 fid=fopen(fullfile(salida,'entorno_octave.txt'),'w'); fprintf(fid,'GNU Octave %s\nPlataforma %s\nMedicion %s\n',version,computer,datestr(now,31)); fclose(fid);
 fprintf('GNU Octave %s: pruebas correctas. FFT %.0f Hz; SVD error %.9f.\n',version,pico,r7.error);
 if medir, benchmark_octave(salida); end
end
function benchmark_octave(salida)
 fid=fopen(fullfile(salida,'benchmark_octave.csv'),'w'); cleanup=onCleanup(@() fclose(fid));
 fprintf(fid,'actividad,n,dimension,metodo,segundos,bytes_datos,comparaciones,repeticiones,batch\n');
 for d=[2 3]
  for n=[10 100 1000 10000 100000 1000000]
   p=modelo_octave('puntos',n,d);
   for vectorial=[false true]
    metodo='octave_bucle'; if vectorial, metodo='octave_vector'; end
    modelo_octave('distancias',p,vectorial); % validar fuera del cronometraje
    fn=@() modelo_octave('distancias',p,vectorial,false); tiempo=mediana(fn,1);
    fprintf(fid,'distancias,%d,%d,%s,%.17g,%d,0,5,1\n',n,d,metodo,tiempo,8*n*(d+1));
   end
   fprintf('Distancias %dD N=%d terminadas\n',d,n); fflush(stdout);
  end
 end
 for n=[10 100 1000 10000 100000 1000000 10000000]
  a=int64(2)*int64((0:n-1)'); w=whos('a');
  for rec=[false true]
   metodo='octave_iterativa'; if rec, metodo='octave_recursiva'; end
   fn=@() modelo_octave('buscar',a,2*(n-1),rec); tiempo=mediana(fn,1000); [idx,c]=modelo_octave('buscar',a,2*(n-1),rec); assert(idx==n-1);
   fprintf(fid,'busqueda,%d,1,%s,%.17g,%d,%d,5,1000\n',n,metodo,tiempo,w.bytes,c);
  end
 end
end
function t=mediana(fn,batch)
 fn(); tiempos=zeros(1,5);
 for k=1:5
  inicio=tic; for j=1:batch, fn(); end; tiempos(k)=toc(inicio)/batch;
 end
 t=median(tiempos);
end
