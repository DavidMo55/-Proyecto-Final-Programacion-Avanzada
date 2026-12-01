function varargout = modelo_octave(accion, varargin)
% [U3] Modelo puro: no crea ventanas ni mantiene estado de interfaz.
% Sintaxis .m; ejecutado y verificado en GNU Octave, no en MATLAB.
 switch accion
 case 'puntos'
  n=varargin{1}; d=varargin{2}; entero(n,1,1e6); assert(any(d==[2 3]),'Dimension invalida');
  % [U1] Preasignacion y datos identicos a Python/C++.
  p=zeros(n,d); i=(0:n-1)';
  for j=0:d-1, p(:,j+1)=mod(i*(17+2*j)+13*j,1009)/10-50; end
  varargout={p};
 case 'distancias'
  p=varargin{1}; vectorial=varargin{2};
  % El benchmark omite esta validacion sobre datos ya comprobados.
  if numel(varargin)<3 || varargin{3}
   assert(isnumeric(p)&&ismatrix(p)&&any(size(p,2)==[2 3])&&all(isfinite(p(:))),'Puntos invalidos');
  end
  if vectorial
   % [U1/U2] O(Nd); p.^2 materializa una matriz temporal, a diferencia de einsum.
   r=sqrt(sum(p.^2,2));
  else
   r=zeros(size(p,1),1);
   for i=1:size(p,1)
    acumulado=0;
    for j=1:size(p,2), acumulado=acumulado+p(i,j)^2; end
    r(i)=sqrt(acumulado);
   end
  end
  varargout={r};
 case 'buscar'
  a=varargin{1}; objetivo=varargin{2}; recursiva=varargin{3};
  % [U2] Precondicion: a ordenado. No copiar subarreglos; reducir indices.
  if recursiva, [indice,comparaciones]=buscar_rec(a,objetivo,1,numel(a),0);
  else
   izquierda=1; derecha=numel(a); indice=-1; comparaciones=0;
   while izquierda<=derecha
    medio=floor((izquierda+derecha)/2); comparaciones=comparaciones+1;
    if a(medio)==objetivo, indice=medio-1; break;
    elseif a(medio)<objetivo, izquierda=medio+1;
    else, derecha=medio-1; end
   end
  end
  % Indice de salida base cero para comparar con Python/C++; -1 si ausente.
  varargout={indice,comparaciones};
 case 'fft'
  f=varargin{1}; fs=varargin{2}; duracion=varargin{3};
  assert(all(isfinite([f fs duracion]))&&f>0&&fs>2*f&&duracion>0,'Nyquist o parametros invalidos');
  cantidad=fs*duracion; assert(cantidad>=2&&cantidad<=1e6,'Tamano invalido');
  n=round(cantidad); t=(0:n-1)/fs; y=sin(2*pi*f*t);
  amp=abs(fft(y))/n; amp=amp(1:floor(n/2)+1);
  if mod(n,2)==0, amp(2:end-1)=2*amp(2:end-1); else, amp(2:end)=2*amp(2:end); end
  freq=(0:floor(n/2))*fs/n; varargout={t,y,freq,amp};
 case 'oscilador'
  f=varargin{1}; z=varargin{2}; v0=varargin{3};
  assert(all(isfinite([f z v0]))&&f>0&&f<=50&&z>=0&&z<1&&abs(v0)<=1e6,'Parametros invalidos');
  t=linspace(0,5,2000); w=2*pi*f; a=z*w; wd=w*sqrt((1-z)*(1+z)); u=wd*t;
  % [U1] Mascara logica evita 0/0 sin paquetes adicionales.
  sinc_u=ones(size(u)); nz=(u~=0); sinc_u(nz)=sin(u(nz))./u(nz); q=t.*sinc_u;
  x=exp(-a*t).*(cos(u)+(v0+a)*q);
  v=exp(-a*t).*(v0*cos(u)-(w*w+a*v0)*q); varargout={t,x,v};
 case 'factores'
  A=varargin{1}; assert(ismatrix(A)&&size(A,1)==size(A,2)&&all(isfinite(A(:))),'Matriz invalida');
  [U,S,V]=svd(A,'econ'); varargout={struct('A',A,'U',U,'s',diag(S),'V',V)};
 case 'reconstruir'
  F=varargin{1}; k=varargin{2}; n=size(F.A,1); entero(k,1,floor(n/10));
  Ak=F.U(:,1:k)*diag(F.s(1:k))*F.V(:,1:k)';
  denominador=norm(F.A,'fro'); err=0; if denominador>0, err=norm(F.A-Ak,'fro')/denominador; end
  reduccion=100*(1-(2*n*k+k)/n^2); varargout={Ak,err,reduccion};
 otherwise, error('Accion desconocida');
 end
end
function entero(n,minimo,maximo)
 assert(isnumeric(n)&&isscalar(n)&&isfinite(n)&&n==fix(n)&&n>=minimo&&n<=maximo,'Entero fuera de rango');
end
function [indice,c]=buscar_rec(a,obj,izq,der,c)
 % [U2] Caso base y avance estricto: O(log N) tiempo y pila.
 if izq>der, indice=-1; return; end
 m=floor((izq+der)/2); c=c+1;
 if a(m)==obj, indice=m-1;
 elseif a(m)<obj, [indice,c]=buscar_rec(a,obj,m+1,der,c);
 else, [indice,c]=buscar_rec(a,obj,izq,m-1,c); end
end
