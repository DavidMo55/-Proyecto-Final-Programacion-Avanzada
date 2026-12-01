function [r,estado] = controlador_octave(accion,parametros,estado)
% [U3] Estado explicito, sin variables globales ni graficas en el modelo.
 if nargin<3||isempty(estado), estado=struct('fft_n',0,'svd_n',0); end
 switch accion
 case 'fft'
  clave=[parametros.f parametros.fs parametros.duracion];
  if ~isfield(estado,'fft_clave')||~isequal(estado.fft_clave,clave)
   [t,y,f,a]=modelo_octave('fft',clave(1),clave(2),clave(3));
   % Confirmar cache solo despues de calcular sin errores.
   estado.fft=struct('t',t,'y',y,'f',f,'a',a); estado.fft_clave=clave; estado.fft_n=estado.fft_n+1;
  end
  r=estado.fft; % escala solo pertenece a la vista; no modifica la clave.
 case 'svd'
  n=size(parametros.A,1); k=parametros.k;
  assert(isscalar(k)&&isfinite(k)&&k==fix(k)&&k>=1&&k<=floor(n/10),'Rango invalido');
  if ~isfield(estado,'factores')||~isequal(estado.factores.A,parametros.A)
   F=modelo_octave('factores',parametros.A); estado.factores=F; estado.svd_n=estado.svd_n+1;
  end
  [Ak,err,red]=modelo_octave('reconstruir',estado.factores,k);
  r=struct('Ak',Ak,'error',err,'reduccion',red,'singulares',estado.factores.s);
 case 'liberar'
  estado=struct('fft_n',estado.fft_n,'svd_n',estado.svd_n); r=[];
 otherwise, error('Accion no disponible');
 end
end
