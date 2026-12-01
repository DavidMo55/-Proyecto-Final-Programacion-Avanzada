"""[U1/U2/U3] Núcleo puro: sin HTTP, gráficos, archivos ni variables de interfaz."""
from dataclasses import dataclass
import math
import numpy as np


def entero(valor, nombre, minimo, maximo):
    if isinstance(valor, bool) or not isinstance(valor, (int, np.integer)) or not minimo <= valor <= maximo:
        raise ValueError(f'{nombre}: se requiere un entero entre {minimo} y {maximo}.')
    return int(valor)


def puntos(n, dimension=3):
    """[U1] Datos reproducibles, contiguos, con el mismo esquema en C++."""
    n=entero(n,'N',1,1_000_000);dimension=entero(dimension,'Dimensión',2,3)
    i=np.arange(n,dtype=np.int64)
    p=np.empty((n,dimension),dtype=np.float64)  # [U2] Preasignación; sin append por fila.
    for j in range(dimension):
        p[:,j]=((i*(17+2*j)+13*j)%1009)/10.0-50.0
    return p


def validar_puntos(p):
    p=np.asarray(p,dtype=np.float64)
    if p.ndim!=2 or p.shape[1] not in (2,3) or not 1<=p.shape[0]<=1_000_000 or not np.isfinite(p).all():
        raise ValueError('Se requiere una matriz finita N × 2 o N × 3, con 1 ≤ N ≤ 1000000.')
    return p


def distancias_iterativas(p):
    """[U1] Línea base escalar. Precondición: matriz validada por el controlador."""
    r=np.empty(p.shape[0],dtype=np.float64)
    for i in range(p.shape[0]):
        acumulado=0.0
        for j in range(p.shape[1]):
            acumulado+=float(p[i,j])*float(p[i,j])
        r[i]=math.sqrt(acumulado)
    return r


def distancias_vectoriales(p):
    """[U1] Contracción y reducción: Θ(Nd) como el bucle, menor sobrecarga."""
    # [U2] einsum evita materializar una segunda matriz N × d de cuadrados.
    return np.sqrt(np.einsum('ij,ij->i',p,p))


def filtro_radio(distancias,radio):
    if not math.isfinite(float(radio)) or radio<0:raise ValueError('Radio finito y no negativo.')
    return distancias<=radio  # [U2] Máscara lógica vectorial, un bool por dato.


def arreglo_ordenado(n):
    n=entero(n,'N',1,10_000_000)
    return 2*np.arange(n,dtype=np.int64)


def buscar_iterativo(a,objetivo):
    """[U2] Precondición a ordenado. Θ(log N) tiempo; O(1) espacio auxiliar."""
    lo,hi,pasos=0,len(a)-1,0
    while lo<=hi:
        pasos+=1;mid=lo+(hi-lo)//2;v=int(a[mid])
        if v==objetivo:return mid,pasos
        if v<objetivo:lo=mid+1
        else:hi=mid-1
    return -1,pasos


def buscar_recursivo(a,objetivo):
    """[U2] Intervalos, no copias de subarreglos; O(log N) pila; sin elevar límites."""
    def visitar(lo,hi,profundidad):
        # [U2] Caso base y variante hi-lo: el intervalo disminuye en cada llamada.
        if lo>hi:return -1,profundidad-1
        mid=lo+(hi-lo)//2;v=int(a[mid])
        if v==objetivo:return mid,profundidad
        if v<objetivo:return visitar(mid+1,hi,profundidad+1)
        return visitar(lo,mid-1,profundidad+1)
    return visitar(0,len(a)-1,1)


@dataclass(slots=True)
class Registro:
    """[U2] __slots__ evita el diccionario por instancia; no vuelve estático a Python."""
    n:int
    tiempo:float
    bytes_datos:int
