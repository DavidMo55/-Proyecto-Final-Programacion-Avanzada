# Proyecto final: laboratorio científico

**Desarrollo completo, procedimiento, resultados y conclusiones.** Python es la implementación principal, GNU Octave aporta una versión numérica en `.m` y C++ es el extra compilado. Este README permite revisar la solución sin abrir el PDF.

## Entrega y apertura
- [Reporte editable, procedimiento y explicación de cada tabla](documentacion/Reporte_Proyecto_Final.md).
- [Ejecutable de apertura](distribucion/Abrir_laboratorio.command): doble clic en macOS Apple Silicon. Conservar toda la carpeta `LaboratorioCientifico`, incluido `_internal`.
- [C++ extra](cpp/laboratorio.cpp) y binario `distribucion/laboratorio_cpp_macos_arm64`.
- [Gráficas y fragmentos de código](capturas/), [datos originales y pruebas](resultados/).

La aplicación funciona **localmente y sin Internet**, abre el navegador y elige un puerto libre. Para cerrarla, usar **Cerrar aplicación**. El binario entregado es macOS arm64; no es un ejecutable de Windows ni de Linux. Se probó reubicándolo con un entorno mínimo en el mismo equipo. Un sistema macOS puede pedir autorización para abrir software local no firmado.

Desde la terminal integrada de VS Code, abierta en esta carpeta:

```sh
./distribucion/Abrir_laboratorio.command
```

Si no abre automáticamente el navegador:

```sh
./distribucion/LaboratorioCientifico/LaboratorioCientifico --no-browser
```

Abrir la dirección `LAB_URL` que aparece en la terminal. La autoprueba no abre ventanas:

```sh
./distribucion/LaboratorioCientifico/LaboratorioCientifico --self-test
./distribucion/laboratorio_cpp_macos_arm64 --test
```

## Procedimiento de cada actividad
1. **Distancias:** elegir número de puntos (hasta un millón), dimensión y radio; calcular. Se generan puntos deterministas, se aplican bucle y vectorización a la misma entrada y se compara el error. Cambiar solo el radio reutiliza distancias y aplica una máscara.
2. **Búsqueda:** elegir N (hasta diez millones) y el objetivo. El arreglo contiene 0, 2, 4, …, 2(N−1). Para buscar el último valor con N = 10 000 000 introducir 19 999 998. Las dos versiones deben devolver 9 999 999; la recursiva alcanza 24 niveles.
3. **FFT:** usar 440 Hz, fs = 10 000 Hz y duración 1 s. El pico debe situarse en 440 Hz. Cambiar escala reutiliza la FFT; fs = 880 debe mostrar error. Restablecer recupera los parámetros nominales.
4. **Oscilador:** variar frecuencia, amortiguamiento y velocidad inicial; revisar desplazamiento y fase. Solo se admite el régimen subamortiguado, 0 ≤ ζ < 1. Restablecer vuelve a v0 = 0.
5. **SVD:** con n = 100 variar k de 1 a 10. Cambiar k conserva los factores; cambiar n los sustituye. El error relativo y la reducción teórica se interpretan por separado: reducir factores no implica reducir en ese porcentaje la RAM del proceso.
6. **Exportar JSON** conserva parámetros y resultado del último cálculo exitoso. **Liberar datos** elimina referencias de la caché, sin prometer devolución inmediata de memoria al sistema operativo.

## Introducción

El objetivo del proyecto es convertir los prototipos científicos de la asignatura en una aplicación ejecutable, comprobable y reutilizable. Se integran cinco actividades: distancias cartesianas, búsqueda binaria, análisis de una señal mediante FFT, respuesta de un oscilador y aproximación de una matriz mediante SVD. Estas actividades integran las cuatro unidades (Domínguez Mayorga, s. f.; Fundamentos de análisis algorítmico y arquitectura de memoria, s. f.; Arquitectura de interfaces gráficas y programación orientada a eventos, s. f.; Entornos de ejecución, compilación y despliegue de software científico, s. f.).

La aplicación principal utiliza Python, NumPy y una interfaz local de navegador. C++ se entrega como extensión para contrastar algoritmos compilados. MATLAB Compiler, Streamlit y la nube son alternativas, no implementaciones de esta entrega.

Se entregan código comentado, datos CSV y JSON, pruebas, figuras, un ejecutable autónomo para macOS con Apple Silicon y este reporte. Los comentarios [U1], [U2], [U3] y [U4] identifican la relación con cada unidad. La evaluación distingue las garantías matemáticas y estructurales de las observaciones experimentales limitadas al equipo utilizado.

## Marco teórico: representación y eficiencia

Para un punto de d coordenadas, la distancia es r = √(x₁² + … + x_d²). Tanto el bucle como la versión vectorial requieren O(Nd) operaciones; con d fijo, O(N). Vectorizar reduce el trabajo interpretado y permite que bibliotecas compiladas recorran los datos. No cambia por sí solo la complejidad asintótica ni demuestra ejecución SIMD. NumPy ofrece operaciones sobre arreglos y reglas de broadcasting que evitan replicaciones innecesarias cuando las formas son compatibles (NumPy Developers, s. f.-a).


## Marco teórico: algoritmos, memoria y separación de responsabilidades

La búsqueda binaria mantiene un intervalo ordenado y descarta aproximadamente la mitad en cada comparación. Su recurrencia es T(N) = T(N/2) + O(1), por lo que el tiempo es O(log N). La versión iterativa utiliza espacio auxiliar O(1); la recursiva conserva O(log N) marcos. Con diez millones de elementos, la búsqueda del último valor requiere 24 niveles: no implica diez millones de llamadas recursivas. El caso base es un intervalo vacío y cada llamada reduce su longitud; esto demuestra terminación (Fundamentos de análisis algorítmico y arquitectura de memoria, s. f.).

El tamaño de un arreglo no equivale a la memoria total del proceso. Se distinguen datos de entrada, asignaciones auxiliares, pila de llamadas y memoria residente. Una vista puede compartir el almacenamiento original; una copia crea otro búfer. La contigüidad y el tipo homogéneo explican parte de la diferencia respecto de una lista de objetos Python. En MATLAB, copy-on-write es una estrategia distinta y no se debe suponer que las vistas NumPy la reproducen (NumPy Developers, s. f.-b).

MVC separa el cálculo del modelo, la coordinación del controlador y la representación de la vista. Los eventos de la interfaz inician solicitudes; el modelo devuelve datos sin crear ventanas. En este proyecto, el navegador conserva su ciclo de eventos y el servidor atiende solicitudes mediante hilos, con un bloqueo que impide cálculos simultáneos sobre la misma caché. Esto es diferente de la reevaluación completa típica de una interfaz reactiva como Streamlit (Arquitectura de interfaces gráficas y programación orientada a eventos, s. f.).

La FFT obtiene amplitudes por frecuencia; el oscilador satisface x″ + 2ζω₀x′ + ω₀²x = 0 en régimen subamortiguado; la SVD expresa A = UΣVᵀ y permite construir A_k con las primeras k componentes. La selección de rango intercambia almacenamiento y error. La rutina de NumPy devuelve los valores singulares ordenados y los factores necesarios para esa reconstrucción (NumPy Developers, s. f.-c).


## Desarrollo: correspondencia con las cuatro unidades

**Tabla 1.**

Matriz de cumplimiento y localización de evidencias

| Unidad y propiedad | Implementación y evidencia |
|---|---|
| U1: vectores, preasignación, máscaras y vectorización | modelo.py: puntos, distancias_iterativas, distancias_vectoriales y filtro_radio. Dos y tres dimensiones, hasta 1 000 000 de puntos. Igualdad con tolerancia numérica. |
| U2: finitud, determinismo y complejidad | Intervalo decreciente y caso base en buscar_recursivo; búsqueda iterativa equivalente; entradas deterministas y semilla fija en SVD. |
| U2: memoria y estructuras | Arreglos tipados, vistas/copias, dataclass con slots; pico auxiliar con tracemalloc y RSS en ensayo de 200 ciclos. |
| U3: eventos, MVC, estado y validación | Modelo sin dependencias de interfaz; controlador con caché acotada; vista HTML/JS; errores recuperables y restablecimiento. |
| U4: aislamiento, empaquetado y prueba externa | Manifiestos fijados, .spec con rutas relativas, recursos incluidos, binario reubicado probado con entorno mínimo. |
| Trazabilidad y apoyo de IA | Marcadores de unidad y de asistencia de interfaz, pruebas y límites documentados; código fuente y resultados entregados. |

La tabla identifica las evidencias de cada unidad. Los frameworks, compiladores y servicios de nube se analizan como alternativas; los principios compartidos se implementan en la solución local.

Procedimiento: crear un entorno aislado; implementar modelos puros; añadir casos conocidos y límites; medir por separado tiempo y memoria; conectar el controlador y la vista; empaquetar; trasladar el binario a una carpeta temporal; comprobar recursos y operaciones mediante HTTP; conservar datos y generar este documento.


## Desarrollo: protocolo experimental

Las mediciones se realizaron el 28 de noviembre de 2026 en macOS 26.6.2, arquitectura arm64, ocho CPU lógicas y 16 GiB de RAM, con Python 3.12.14 y NumPy 2.3.5. Se utiliza la mediana de cinco bloques tras un calentamiento; cada bloque de búsqueda repite 1 000 llamadas. Se excluyen generación, validación, HTTP y gráficas. La interfaz muestra tiempos individuales, no estas medianas.

Las distancias usan N = 10, 100, 1 000, 10 000, 100 000 y 1 000 000, en 2D y 3D. La búsqueda añade N = 10 000 000 y busca el último valor de un arreglo de pares ordenados. Las entradas de distancias se obtienen con una fórmula modular idéntica en Python y C++. C++ se compiló con optimización -O2; el resultado incluye el efecto legítimo del compilador y no atribuye toda la diferencia al lenguaje.

La memoria auxiliar se mide en una ejecución separada con tracemalloc, después de construir los datos. El RSS registra memoria residente del proceso durante el ensayo de repetición. No son magnitudes equivalentes: tracemalloc no garantiza cobertura de toda la memoria nativa (Python Software Foundation, s. f.-b).

**Figura 1.**

Datos deterministas y distribución de distancias

![Datos deterministas y distribución de distancias](capturas/02_datos_distancias.png)

*Nota. Elaboración propia a partir del código y de los resultados experimentales del proyecto.*


### Procedimiento matemático y código utilizado

Para cada fila de la matriz de puntos se calcula:

$$
r_i=\sqrt{\sum_{j=1}^{d}p_{ij}^{2}}, \qquad d\in\{2,3\}.
$$

1. Validar N y la dimensión; crear una matriz contigua `float64` con datos deterministas.
2. Reservar el vector de salida del método escalar antes del bucle.
3. Acumular los cuadrados de las coordenadas y aplicar la raíz cuadrada.
4. Ejecutar la contracción por filas con `einsum` y la raíz sobre el mismo arreglo.
5. Comparar mediante `allclose` con tolerancias relativas y absolutas de `1e-12`.
6. Medir ambos métodos por separado y aplicar después la máscara `distancias <= radio`.

Fragmento real de [src/modelo.py](src/modelo.py):

```python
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
```

La operación `einsum` es una contracción por filas; no requiere una matriz adicional N × d con todos los cuadrados. Los puntos y el vector de salida siguen ocupando memoria proporcional a N. La igualdad se valida numéricamente; el cronometraje no incluye esa validación.

## Resultados de la unidad 1: procesamiento escalar y vectorial

**Tabla 2.**

Comparación para 1 000 000 de puntos

| Dimensión | Método | Tiempo (ms) |
|---|---|---|
| 2D | python_bucle | 747.848 |
| 2D | python_vector | 6.268 |
| 2D | cpp_bucle | 1.263 |
| 3D | python_bucle | 1000.216 |
| 3D | python_vector | 7.530 |
| 3D | cpp_bucle | 1.121 |

El tiempo del bucle Python incluye la interpretación de cada operación; la versión vectorial traslada el recorrido a NumPy. Para 2D, la aceleración medida es 119.3 veces y para 3D, 132.8 veces. El bucle compilado de C++ demuestra que eliminar la sintaxis for no es una condición universal para obtener buen rendimiento. Todos los métodos conservan orden O(N) con dimensión fija.

**Figura 2.**

Escalamiento temporal en 2D y 3D

![Escalamiento temporal en 2D y 3D](capturas/01_tiempos_distancias.png)

*Nota. Elaboración propia a partir del código y de los resultados experimentales del proyecto.*


## Implementación de la vectorización y exactitud

**Figura 3.**

Operación vectorial y filtro mediante máscara lógica

![Operación vectorial y filtro mediante máscara lógica](capturas/10_codigo_vectorizacion.png)

*Nota. Elaboración propia a partir del código y de los resultados experimentales del proyecto.*

La entrada se genera una sola vez y ambas implementaciones reciben los mismos puntos. La salida del bucle se reserva antes de iterar. La versión algebraica emplea einsum para sumar productos por fila sin construir una matriz completa de cuadrados. La salida ocupa O(N) y los datos O(Nd); las asignaciones temporales no desaparecen completamente. El filtro por radio utiliza una máscara lógica y se puede modificar sin recalcular las distancias.

Las pruebas incluyen los puntos (3, 4), (0, 0) y (5, 12), cuyos resultados exactos son 5, 0 y 13. También se contrastan las salidas para ambas dimensiones y se rechazan formas o valores no válidos. El contraste C++/Python de 20 puntos obtuvo un error absoluto máximo de 1.42 × 10⁻¹⁴. Esto respalda equivalencia dentro de tolerancia de coma flotante, no identidad bit a bit para todos los datos posibles.


### Procedimiento de búsqueda iterativa y recursiva

1. Construir el arreglo ordenado `a = 2 * arange(N)` una sola vez.
2. Iniciar los límites izquierdo y derecho en 0 y N − 1.
3. Comparar el objetivo con el elemento central.
4. Conservar solo el intervalo que podría contenerlo; terminar al encontrarlo o al quedar vacío.
5. En la versión iterativa, actualizar los índices dentro de un bucle. En la recursiva, llamar con el intervalo reducido, sin crear copias del arreglo.
6. Comprobar índice y número de comparaciones, y medir bloques de 1 000 llamadas.

La recurrencia `T(N) = T(N/2) + O(1)` da tiempo `O(log N)`. El espacio auxiliar es `O(1)` iterativo y `O(log N)` recursivo. La ordenación de entrada es una precondición; estas funciones no ordenan los datos durante la búsqueda.

## Resultados de la unidad 2: iteración y recursión

**Tabla 3.**

Búsqueda del último valor entre 10 000 000 de elementos

| Método | Tiempo por búsqueda (µs) |
|---|---|
| cpp_iterativa | 0.0661 |
| cpp_recursiva | 0.0610 |
| python_iterativa | 9.0847 |
| python_recursiva | 15.7049 |

Ambas versiones encuentran el índice 9 999 999. La versión recursiva Python incurre en llamadas adicionales, aunque comparte el mismo número de comparaciones. Los resultados C++ son de búsquedas repetidas con cachés calientes y entradas fijas: no representan todas las consultas ni permiten inferir rendimiento de una aplicación completa. La profundidad máxima observada es 24; no fue necesario aumentar el límite de recursión.

**Figura 4.**

Tiempo de búsqueda y crecimiento de la profundidad

![Tiempo de búsqueda y crecimiento de la profundidad](capturas/03_busqueda.png)

*Nota. Elaboración propia a partir del código y de los resultados experimentales del proyecto.*


## Memoria: datos, estructuras y espacio auxiliar

**Tabla 4.**

Magnitudes de memoria con alcances diferenciados

| Concepto | Valor medido |
|---|---|
| Datos de búsqueda: 10 000 000 int64 | 80 000 000 bytes |
| python_iterativa: pico auxiliar | 240 bytes |
| python_recursiva: pico auxiliar | 2752 bytes |
| Lista Python: 10 000 enteros | 360 056 bytes (estimación) |
| Arreglo NumPy: 10 000 int64 | 80 000 bytes (búfer) |

El arreglo grande es compartido por ambas búsquedas; no se copia en las llamadas recursivas. La mayor memoria auxiliar recursiva corresponde a sus marcos y objetos temporales. La comparación lista/arreglo muestra sobrecarga de objetos, pero nbytes omite la cabecera del ndarray y la suma getsizeof es una estimación específica de esta construcción. Se comprobó que un slice comparte memoria y una copia explícita no. Los registros con slots evitan un diccionario de atributos por instancia (NumPy Developers, s. f.-b).

**Figura 5.**

Espacio auxiliar y representación de datos

![Espacio auxiliar y representación de datos](capturas/04_memoria_estructuras.png)

*Nota. Elaboración propia a partir del código y de los resultados experimentales del proyecto.*


## Actividad de señal: FFT y validación

**Figura 6.**

Señal de 440 Hz y espectro unilateral

![Señal de 440 Hz y espectro unilateral](capturas/05_fft.png)

*Nota. Elaboración propia a partir del código y de los resultados experimentales del proyecto.*

Con frecuencia de señal 440 Hz, muestreo 10 000 Hz y duración de un segundo, el pico aparece exactamente en el bin 440 Hz y su amplitud es aproximadamente 1. Se normaliza el espectro unilateral, evitando duplicar las componentes de continua y Nyquist. Las pruebas contemplan tamaños pares e impares. La detección coincide aquí con un bin de la FFT; no garantiza igual precisión para duraciones o frecuencias que produzcan fuga espectral.

Se exige fs > 2f, además de valores finitos y duración y tamaño válidos. Una solicitud con fs = 880 Hz se rechaza y conserva el último cálculo correcto. Al alternar 100 veces la escala lineal y logarítmica, el contador de FFT permaneció en 1: cambiar la presentación no exige recalcular la transformada. La separación entre cálculo y visualización concreta el criterio de reutilización de la unidad 3 (Arquitectura de interfaces gráficas y programación orientada a eventos, s. f.).


## Actividad de oscilador: condiciones iniciales y estabilidad

**Figura 7.**

Desplazamiento y plano de fase del oscilador amortiguado

![Desplazamiento y plano de fase del oscilador amortiguado](capturas/06_oscilador.png)

*Nota. Elaboración propia a partir del código y de los resultados experimentales del proyecto.*

El modelo evalúa la solución analítica subamortiguada, con frecuencia natural 2.5 Hz, ζ = 0.15, desplazamiento inicial 1 y velocidad inicial 3 para esta figura. La función sinc evita una división numéricamente problemática cuando la frecuencia amortiguada se aproxima a cero. Se limita 0 ≤ ζ < 1 porque la expresión implementada corresponde a ese régimen; no se extrapola a amortiguamiento crítico ni sobreamortiguado.

Las pruebas comprueban x(0), v(0), el rechazo de parámetros inválidos y el descenso de la energía mecánica para un caso amortiguado. El plano de fase conserva el orden temporal de los puntos y evidencia la convergencia hacia el origen. El restablecimiento de la interfaz devuelve sus valores nominales, incluido v(0) = 0; la velocidad 3 de esta figura corresponde a una actividad adicional, no al valor predeterminado.


## Actividad de matriz: SVD, precisión y almacenamiento

**Figura 8.**

Valores singulares y aproximación de rango 7

![Valores singulares y aproximación de rango 7](capturas/07_svd.png)

*Nota. Elaboración propia a partir del código y de los resultados experimentales del proyecto.*

**Tabla 5.**

Evaluación de la aproximación matricial

| Indicador para n = 100, k = 7 | Resultado |
|---|---|
| Error relativo de Frobenius | 0.876584 |
| Reducción teórica de almacenamiento de factores | 85.93 % |
| Arreglos considerados por el modelo | 320 800 bytes |

Se conservan las siete componentes de mayor valor singular. La matriz aleatoria no presenta necesariamente una estructura de rango bajo; por eso el error es elevado pese a la reducción teórica. Esta reducción compara n² valores con 2nk + k factores, y no expresa la reducción real del RSS: la aplicación conserva factores completos para reutilizarlos. El error se contrasta con la energía de los valores singulares descartados (NumPy Developers, s. f.-c).


## Arquitectura MVC, caché y manejo de eventos

**Figura 9.**

Número acumulado de factorizaciones al variar n y k

![Número acumulado de factorizaciones al variar n y k](capturas/09_cache.png)

*Nota. Elaboración propia a partir del código y de los resultados experimentales del proyecto.*

La secuencia (100, 1), (100, 7), (250, 1), (250, 25), (100, 1) produce contadores 1, 1, 2, 2 y 3. Variar k reutiliza los factores; cambiar n sustituye la única entrada SVD. Regresar a 100 requiere recalcular porque la caché no conserva un historial ilimitado. La actualización ocurre después de validar y calcular con éxito, de modo que un error no destruye el estado válido.

El controlador mantiene hasta cuatro entradas: distancias, búsqueda, FFT y SVD. La vista dibuja SVG y formatea números, pero no resuelve los modelos. Las llamadas fetch son asíncronas y los controles se bloquean durante la operación. Un bloqueo del controlador evita modificaciones simultáneas. La exportación JSON conserva los parámetros efectivamente calculados y no los valores editados después del cálculo.

La revisión estática de importaciones confirmó que los modelos no importan bibliotecas de interfaz. Las pruebas DOM con jsdom ejercitaron las cinco actividades, mensajes de error, restablecimiento y liberación. Estas pruebas verifican eventos y estructura DOM; no equivalen a inspección visual en un navegador real, cuyo arranque quedó bloqueado por el entorno de ejecución.


## Ensayo de memoria y alcance de las verificaciones

**Figura 10.**

Memoria durante 200 ciclos de actualización

![Memoria durante 200 ciclos de actualización](capturas/08_estres_memoria.png)

*Nota. Elaboración propia a partir del código y de los resultados experimentales del proyecto.*

Después de 20 ciclos de calentamiento se ejecutaron 200 ciclos con cambios de escala, rango, oscilador y entradas inválidas. Se registró memoria cada 20 ciclos. El RSS pasó de 173.33 a 125.39 MiB, sin crecimiento acumulativo observado al final del ensayo. La caída se relaciona con la recuperación de memoria del proceso después de las mediciones previas; no debe interpretarse como consumo negativo de una actividad.

La memoria trazada retenida pasó de 96 a 3 904 bytes; el propio registro de muestras también genera objetos. Los contadores de FFT y SVD permanecieron en 1 durante este ensayo con dimensión fija. Liberar la caché eliminó las referencias controladas, aunque los asignadores pueden retener memoria para reutilizarla. Este resultado automatizado acotado no demuestra ausencia universal de fugas ni constituye una medición manual documentada (Python Software Foundation, s. f.-b).

Se ejecutaron nueve pruebas de modelos, caja negra del ejecutable y pruebas DOM. Los archivos de resultados conservan las evidencias. Las figuras son gráficas experimentales y capturas del código real, no capturas de un navegador.


## Despliegue y ejecución del producto

El entorno virtual separa dependencias y los manifiestos fijan sus versiones. PyInstaller agrupa el intérprete, NumPy y recursos web en una distribución onedir. El .spec usa rutas relativas y los recursos se resuelven desde __file__, sin depender del directorio de inicio (Python Software Foundation, s. f.-a; PyInstaller Development Team, s. f.).

El binario se copió a una carpeta temporal con espacios, se ejecutó con PATH limitado a /usr/bin:/bin y desde un directorio ajeno al código. La autoprueba y las llamadas HTTP fueron satisfactorias. Esto acredita independencia del entorno virtual original en el mismo equipo. La entrega nativa corresponde a macOS arm64; Windows y Linux requieren reconstrucción en su plataforma.

Para abrirlo se ejecuta distribucion/Abrir_laboratorio.command o el binario LaboratorioCientifico dentro de su carpeta. Se abre el navegador en una dirección local con puerto disponible. Funciona sin Internet. Escucha en 127.0.0.1 y exige un token efímero. Cerrar aplicación termina el servidor.

**Figura 11.**

Resolución de recursos y estructura del servidor local

![Resolución de recursos y estructura del servidor local](capturas/13_codigo_despliegue.png)

*Nota. Elaboración propia a partir del código y de los resultados experimentales del proyecto.*


## C++ como extensión y reproducibilidad

El complemento C++ implementa el mismo generador determinista, distancias y búsqueda iterativa y recursiva. No sustituye las cinco actividades gráficas de Python. Su ejecutable permite autopruebas y exportación de mediciones CSV. Se entrega el código C++17 y CMakeLists.txt; puede recompilarse con clang++ -O2 -std=c++17. Un acumulador observable evita eliminar los cálculos medidos como código sin efectos.

La equivalencia cruzada de distancias se verificó con 20 resultados. En 2D, el contenedor C++ conserva tres coordenadas por punto para unificar la estructura; por tanto, su almacenamiento no debe compararse como si coincidiera con la matriz NumPy de dos columnas. La implementación compilada puede aplicar optimizaciones, incluida la transformación de llamadas recursivas; no se supone una garantía general de eliminación de recursión de cola.

## Resultados completos por tamaño de entrada

Se transcriben los CSV originales para que todas las comparaciones puedan consultarse directamente en este README. Las tablas de distancias usan **milisegundos**; las búsquedas, **microsegundos por llamada**. Se mantienen las unidades explícitas para evitar comparar cifras de distinta escala.

### Distancias 2D: todas las escalas

| N | Python bucle (ms) | Python vector (ms) | C++ bucle (ms) | Aceleración Python |
|---|---|---|---|---|
| 10 | 0.013417 | 0.004125 | 0.000084 | 3.25× |
| 100 | 0.080792 | 0.003042 | 0.000208 | 26.56× |
| 1,000 | 0.726417 | 0.009000 | 0.001292 | 80.71× |
| 10,000 | 7.253000 | 0.064708 | 0.011167 | 112.09× |
| 100,000 | 73.604333 | 0.609167 | 0.108917 | 120.83× |
| 1,000,000 | 747.847917 | 6.267958 | 1.262791 | 119.31× |

**Explicación:** cada fila usa los mismos 2 componentes por punto en ambos métodos Python. La última columna divide tiempo del bucle entre tiempo vectorial. En entradas pequeñas influyen los costos fijos; en las grandes domina el recorrido de los datos. El bucle C++ está compilado con `-O2`, por lo que su comparación incluye optimizaciones del compilador. Vectorizar mejora la constante temporal sin cambiar el orden O(N) con d fijo.

### Distancias 3D: todas las escalas

| N | Python bucle (ms) | Python vector (ms) | C++ bucle (ms) | Aceleración Python |
|---|---|---|---|---|
| 10 | 0.010209 | 0.002625 | 0.000084 | 3.89× |
| 100 | 0.096375 | 0.003333 | 0.000250 | 28.92× |
| 1,000 | 0.994459 | 0.008875 | 0.001291 | 112.05× |
| 10,000 | 9.847916 | 0.064708 | 0.011250 | 152.19× |
| 100,000 | 99.291459 | 0.608500 | 0.110250 | 163.17× |
| 1,000,000 | 1000.216125 | 7.530250 | 1.121167 | 132.83× |

**Explicación:** cada fila usa los mismos 3 componentes por punto en ambos métodos Python. La última columna divide tiempo del bucle entre tiempo vectorial. En entradas pequeñas influyen los costos fijos; en las grandes domina el recorrido de los datos. El bucle C++ está compilado con `-O2`, por lo que su comparación incluye optimizaciones del compilador. Vectorizar mejora la constante temporal sin cambiar el orden O(N) con d fijo.

### Búsqueda binaria: todas las escalas

| N | Python iter. (µs) | Python rec. (µs) | C++ iter. (µs) | C++ rec. (µs) | Profundidad |
|---|---|---|---|---|---|
| 10 | 0.999125 | 1.577417 | 0.003792 | 0.005125 | 4 |
| 100 | 1.628750 | 2.314458 | 0.009333 | 0.008250 | 7 |
| 1,000 | 2.520834 | 3.487000 | 0.016375 | 0.011375 | 10 |
| 10,000 | 3.772833 | 4.872166 | 0.028333 | 0.015292 | 14 |
| 100,000 | 5.262000 | 7.311459 | 0.037917 | 0.018583 | 17 |
| 1,000,000 | 7.499958 | 9.971000 | 0.048291 | 0.021709 | 20 |
| 10,000,000 | 9.084750 | 15.704917 | 0.066083 | 0.061000 | 24 |

**Explicación:** se busca el último valor de cada arreglo ordenado. La profundidad aumenta lentamente, hasta 24 niveles en diez millones de elementos. Los tiempos no tienen que crecer de manera estrictamente monótona: cachés, resolución del reloj y optimizaciones influyen en mediciones pequeñas. Son búsquedas repetidas de una entrada fija, no una distribución de consultas aleatorias.

### Memoria auxiliar de la búsqueda

| N | Entrada (bytes) | Pico iterativo (bytes) | Pico recursivo (bytes) |
|---|---|---|---|
| 10 | 80 | 104 | 448 |
| 100 | 800 | 104 | 448 |
| 1,000 | 8000 | 232 | 1408 |
| 10,000 | 80000 | 240 | 1792 |
| 100,000 | 800000 | 240 | 2080 |
| 1,000,000 | 8000000 | 240 | 2368 |
| 10,000,000 | 80000000 | 240 | 2752 |

**Explicación:** la entrada ocupa 8N bytes (`int64`) y está creada antes de activar el trazado. El pico auxiliar se mide durante cada búsqueda, no durante la creación del arreglo. La recursión conserva marcos adicionales, mientras que la iteración mantiene pocos índices. No se instrumentó un perfilador auxiliar equivalente en C++, por lo que no se inventa una columna comparable.

### Datos y asignaciones de las distancias en Python

| Dimensión | N | Entrada + salida (bytes) | Pico bucle (bytes) | Pico vector (bytes) |
|---|---|---|---|---|
| 2D | 10 | 240 | 432 | 1489 |
| 2D | 100 | 2400 | 1152 | 2209 |
| 2D | 1,000 | 24000 | 8384 | 16488 |
| 2D | 10,000 | 240000 | 80384 | 160488 |
| 2D | 100,000 | 2400000 | 800384 | 1600488 |
| 2D | 1,000,000 | 24000000 | 8000384 | 16000488 |
| 3D | 10 | 320 | 432 | 1489 |
| 3D | 100 | 3200 | 1152 | 2209 |
| 3D | 1,000 | 32000 | 8384 | 16488 |
| 3D | 10,000 | 320000 | 80384 | 160488 |
| 3D | 100,000 | 3200000 | 800384 | 1600488 |
| 3D | 1,000,000 | 32000000 | 8000384 | 16000488 |

**Explicación:** «entrada + salida» cuenta el arreglo de puntos y un vector de resultados. El pico trazado registra asignaciones durante el cálculo, incluyendo la salida creada en ese intervalo; no se suma directamente a la columna anterior porque habría doble conteo. La versión vectorial puede tener un pico mayor por sus vectores intermedios aunque sea más rápida. Tiempo y memoria son criterios diferentes.

### Seguimiento de memoria durante 200 ciclos

| Ciclo | RSS (MiB) | Trazado retenido (bytes) | Pico trazado (bytes) | Entradas de caché | FFT / SVD |
|---|---|---|---|---|---|
| 0 | 173.328 | 96 | 144 | 2 | 1 / 1 |
| 20 | 158.562 | 532 | 308928 | 2 | 1 / 1 |
| 40 | 143.281 | 896 | 309292 | 2 | 1 / 1 |
| 60 | 143.109 | 1260 | 309656 | 2 | 1 / 1 |
| 80 | 143.047 | 1624 | 310020 | 2 | 1 / 1 |
| 100 | 143.062 | 2020 | 310416 | 2 | 1 / 1 |
| 120 | 143.062 | 2384 | 310780 | 2 | 1 / 1 |
| 140 | 125.672 | 2748 | 311144 | 2 | 1 / 1 |
| 160 | 125.672 | 3112 | 311508 | 2 | 1 / 1 |
| 180 | 125.672 | 3540 | 311936 | 2 | 1 / 1 |
| 200 | 125.391 | 3904 | 312300 | 2 | 1 / 1 |

**Explicación:** cada muestra corresponde al mismo proceso después del calentamiento y de los bloques de cambios. El RSS final es inferior al inicial; la memoria trazada crece unos pocos kilobytes, incluyendo el registro de muestras. Los dos contadores se mantienen en 1 porque las variaciones ensayadas reutilizan resultados. El experimento respalda un comportamiento acotado bajo estas condiciones, sin demostrar ausencia universal de fugas.

## Resultados condensados en el tamaño máximo
Los tiempos son medianas de cinco bloques tras un calentamiento. En búsqueda se usan 1 000 llamadas por bloque y se reporta el tiempo por llamada. Se excluye creación de datos, validación e interfaz. `benchmark_python.csv` y `benchmark_cpp.csv` conservan todas las escalas desde 10.

| Actividad | N | Dimensión | Método | Tiempo (ms) |
|---|---:|---:|---|---:|
| distancias | 1000000 | 2 | python_bucle | 747.847917 |
| distancias | 1000000 | 2 | python_vector | 6.267958 |
| distancias | 1000000 | 3 | python_bucle | 1000.216125 |
| distancias | 1000000 | 3 | python_vector | 7.530250 |
| busqueda | 10000000 | 1 | python_iterativa | 0.009085 |
| busqueda | 10000000 | 1 | python_recursiva | 0.015705 |
| distancias | 1000000 | 2 | cpp_bucle | 1.262791 |
| distancias | 1000000 | 3 | cpp_bucle | 1.121167 |
| busqueda | 10000000 | 1 | cpp_iterativa | 0.000066 |
| busqueda | 10000000 | 1 | cpp_recursiva | 0.000061 |

**Explicación:** la vectorización reduce sobrecarga interpretada; el bucle compilado también es rápido. La búsqueda mantiene orden logarítmico en ambas versiones. Estos resultados corresponden al hardware, compilación y entradas del ensayo; no son un ranking universal de lenguajes. No se incluye memoria auxiliar C++ porque no se instrumentó un perfilador equivalente.

| Evidencia | Resultado | Interpretación |
|---|---|---|
| FFT nominal | Pico 440 Hz, amplitud ≈ 1 | Coincide con la señal y los bins elegidos |
| 100 cambios de escala FFT | Contador 1 | No se repite la transformada |
| SVD: (100,1), (100,7), (250,1), (250,25), (100,1) | Contadores 1, 1, 2, 2, 3 | Reutiliza rango; sustituye dimensión, sin historial ilimitado |
| SVD n=100, k=7 | Error 0.876584; reducción teórica 85.93 % | Una matriz aleatoria no es necesariamente compresible con poco error |
| 200 ciclos de control | RSS 173.33 → 125.39 MiB | No se observó crecimiento acumulativo final; no demuestra ausencia universal de fugas |
| Distancias C++/Python | Error máximo 1.42e-14 en 20 puntos | Equivalencia dentro de tolerancia, no identidad bit a bit |

Las tablas del PDF se explican individualmente. La memoria de entrada de búsqueda es 80 000 000 bytes; el pico auxiliar Python es 240 bytes iterativo y 2 752 recursivo. No sumar directamente esos valores al RSS ni confundirlos con todo el consumo del proceso. C++ usa tres coordenadas de almacenamiento incluso para el caso 2D.

## Conclusiones

La integración demuestra que rendimiento, claridad arquitectónica y distribución deben verificarse con evidencias distintas. La vectorización redujo el costo de interpretación sin cambiar el orden lineal de las distancias; la búsqueda recursiva conservó profundidad logarítmica con mayor espacio auxiliar en Python. La caché evitó cálculos repetidos y la separación MVC permitió probar los modelos sin ventanas. El ejecutable funcionó fuera del entorno original, y el reporte conserva las condiciones de medición y sus límites. Queda como ampliación la validación visual en navegadores y la distribución firmada y probada en más equipos.


## Archivos principales y función

| Archivo o carpeta | Función |
|---|---|
| [src/modelo.py](src/modelo.py) | Puntos, distancias, máscaras, búsqueda y estructuras |
| [src/modelo_senales.py](src/modelo_senales.py) | FFT, oscilador y SVD sin interfaz |
| [src/controlador.py](src/controlador.py) | Validación, métricas, bloqueo y caché |
| [src/app.py](src/app.py) | Servidor local, recursos y cierre |
| [src/web/](src/web/) | Vista HTML, estilos y eventos JavaScript |
| [cpp/laboratorio.cpp](cpp/laboratorio.cpp) | Implementación adicional C++17 |
| [pruebas/](pruebas/) | Casos de modelos, caja negra y vista DOM |
| [scripts/](scripts/) | Medición, figuras, PDF y empaquetado |
| [resultados/](resultados/) | CSV, entorno y registros de pruebas |
| [capturas/](capturas/) | Figuras científicas y fragmentos reales del código |
| [distribucion/](distribucion/) | Ejecutables y lanzador macOS arm64 |

## Reproducir desde código
Con Python 3.12 y desde la raíz del proyecto:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python src/app.py
```

Pruebas y mediciones (pueden tardar por los bucles de un millón de puntos):

```sh
python -m pip install -r requirements-test.txt
python -m unittest discover -s pruebas -p 'test_modelos.py' -v
python scripts/medir.py
python pruebas/test_distribucion.py
```

La última prueba necesita ambos binarios entregados para la plataforma. El ensayo de memoria se incluye en `medir.py`; no requiere interacción manual.

C++17, compilación y ejecución:

```sh
c++ -O2 -std=c++17 cpp/laboratorio.cpp -o distribucion/laboratorio_cpp_macos_arm64
./distribucion/laboratorio_cpp_macos_arm64 --test
./distribucion/laboratorio_cpp_macos_arm64 --benchmark resultados/benchmark_cpp.csv
```

También se admite CMake: `cmake -S cpp -B build-cpp -DCMAKE_BUILD_TYPE=Release`, seguido de `cmake --build build-cpp`.

Reconstruir el ejecutable Python en macOS arm64:

```sh
python -m pip install -r requirements-build.lock.txt
python scripts/empaquetar.py
```

El archivo `.spec` es portable y añade `src/web` como recurso. La caché de construcción queda en `.build`. Para otro sistema operativo hay que reconstruir allí y repetir las pruebas; el manifiesto de construcción incluido corresponde a macOS.

Para regenerar las figuras y el reporte: instalar `requirements-report.txt`; ejecutar `python scripts/generar_figuras.py` y `python scripts/generar_reporte.py`. Las fuentes de las figuras de código y el PDF utilizan fuentes de macOS (Times New Roman, Arial y Courier New); en otro sistema hay que adaptar las rutas de fuente. La medición y la aplicación no dependen de estas bibliotecas editoriales.

## Validación y límites
- Nueve pruebas de modelos satisfactorias: resultados conocidos, límites, FFT, oscilador, SVD, caché, importaciones sin interfaz y estructuras.
- Caja negra satisfactoria: binario reubicado, entorno mínimo, recursos HTTP, operaciones y cierre.
- Pruebas jsdom satisfactorias: cinco actividades, SVG en DOM, error, restablecimiento y liberación. Registro: `resultados/pruebas_vista.json`.
- Las imágenes del reporte son gráficas de los datos y capturas de fragmentos reales de código. No se presentan como capturas de una ventana abierta.
- La composición visual en un navegador real no pudo validarse en este entorno. Tampoco se efectuó una auditoría manual de memoria ni una prueba en otro equipo. Las evidencias automatizadas se distinguen de esas verificaciones pendientes.
- `tracemalloc` y RSS tienen alcances diferentes. La caché es acotada y se libera por referencias; la RAM reservada por bibliotecas puede mantenerse para reutilización.

## Justificación y trazabilidad de IA
La IA asistió en la propuesta de código, formularios y pestañas HTML, estilos CSS, eventos JavaScript, SVG, presentación de estados, pruebas, documentación y preparación de figuras. El encabezado `[IA]` de `src/web/vista.js` identifica esa asistencia. Se verificaron resultados con casos analíticos, equivalencia entre implementaciones y pruebas de eventos; no se atribuye una revisión manual inexistente. La separación Vista/Modelo se contrastó mediante importaciones del modelo y ejecución sin ventanas. El ensayo de memoria de 200 ciclos es evidencia acotada, no garantía absoluta de ausencia de fugas.

Las referencias APA completas se incluyen al final de este README y en el [reporte editable](documentacion/Reporte_Proyecto_Final.md). El ejecutable incluye Python y NumPy; sus licencias se conservan en `documentacion/licencias/`. No se incorporan claves, servicios de nube ni datos personales.

Para repetir la prueba DOM: `npm install --prefix pruebas` y `node pruebas/test_vista.cjs` con el entorno Python activado. No utiliza un motor de composición visual.

## Ampliación en GNU Octave

Se añadió una implementación **ejecutada en GNU Octave 10.3.0**, con archivos `.m`. Python conserva la aplicación de navegador y C++ sigue siendo el extra compilado. Octave aporta una versión de consola con modelos, controlador y pruebas independientes. **No se ejecutó MATLAB**: compartir sintaxis no equivale a validar en ese producto ni permite atribuirle estos tiempos.

### Archivos y ejecución

- [Modelo Octave](octave/modelo_octave.m): distancias, búsqueda, FFT, oscilador y SVD; comentarios `[U1]`, `[U2]` y `[U3]`.
- [Controlador Octave](octave/controlador_octave.m): estado explícito, validación, caché y liberación.
- [Vista de consola y pruebas](octave/ejecutar_octave.m): verifica resultados, imprime el resumen y exporta CSV; marcador `[U4]`.
- [Matriz común](octave/matriz_comun_100.csv): la misma matriz 100 × 100 usada en Python, exportada con 17 cifras significativas.
- [Registro de pruebas](resultados/pruebas_octave.log), [entorno](resultados/entorno_octave.txt), [mediciones completas](resultados/benchmark_octave.csv) y [resultados numéricos](resultados/resumen_octave.csv).

Con GNU Octave instalado y disponible en PATH, abrir la terminal de VS Code en esta carpeta:

```sh
octave-cli --no-init-file --no-site-file --no-history --quiet --eval "addpath('octave'); ejecutar_octave(false);"
```

Para ejecutar también todas las mediciones:

```sh
octave-cli --no-init-file --no-site-file --no-history --quiet --eval "addpath('octave'); ejecutar_octave(true);"
```

En este equipo, también puedes usar la instalación local que se utilizó para verificar las tareas:

```sh
export OCTAVE_HOME="/Users/salieri/Documents/Codex/2026-11-08/sol/work/runtime/octave"
PROYECTO_OCTAVE="$OCTAVE_HOME/bin/octave-cli" ./octave/Ejecutar_Octave.command
```

Para regenerar la gráfica de Octave con las dependencias editoriales instaladas: `python octave/graficar_resultados.py`.

También se incluye `octave/Ejecutar_Octave.command`; acepta la variable `PROYECTO_OCTAVE` si el ejecutable no está en PATH. Octave se instala aparte: no está integrado en el binario autónomo Python. En un entorno relocatable puede ser necesario definir `OCTAVE_HOME` con la carpeta raíz de esa instalación. No se requieren paquetes Octave adicionales.

### Procedimiento y propiedades verificadas

1. Generar los mismos puntos deterministas que en Python y C++; reservar salidas y comparar bucle con `sqrt(sum(p.^2,2))`.
2. Buscar sobre un arreglo `int64` de pares ordenados, hasta diez millones de elementos. La salida se convierte a índice base cero para coincidir con Python y C++; se retorna −1 si no existe.
3. Sintetizar 440 Hz y normalizar el espectro unilateral. Probar tamaños pares e impares y rechazar `fs <= 2*f`.
4. Evaluar la solución analítica del oscilador, verificar x(0)=1, v(0)=3 y descenso de energía; rechazar ζ=1.
5. Factorizar la matriz común y reconstruir con k=7. Contrastar el error con los valores singulares descartados.
6. Alternar 100 escalas FFT sin recalcular; variar k conservando la SVD; cambiar la matriz y comprobar que la única entrada se sustituye. Liberar referencias al terminar.

La caché SVD compara también el contenido de la matriz, no solo su dimensión. El modelo no abre ventanas; el controlador conserva el estado y la función de entrada presenta resultados de consola. Esta ampliación no incluye una interfaz gráfica Octave ni sustituye la interfaz de navegador ya entregada.

### Cronometría y memoria

Una ejecución de calentamiento y mediana de cinco bloques. Búsqueda: 1 000 llamadas por bloque. Se excluyen generación, validación de puntos y gráficas; se incluye el despacho a la función `.m`. La nueva medición se efectuó el **1 de diciembre de 2026**, separadamente de las mediciones Python/C++ del 28 de noviembre. No se presentan como ejecuciones simultáneas.

El CSV registra bytes de datos, **no pico de asignaciones ni RSS de Octave**. Para distancias cuenta entrada y una salida; para búsqueda se verifica el almacenamiento con `whos`. La expresión `p.^2` crea una matriz temporal; el ahorro de memoria de `einsum` en Python no debe trasladarse automáticamente a Octave. La búsqueda recursiva mantiene espacio auxiliar O(log N), sin copiar intervalos.

### Resultados GNU Octave: todas las escalas

**Distancias 2D.**

| N | Bucle (ms) | Vector (ms) | Aceleración |
|---|---|---|---|
| 10 | 0.221014 | 0.051975 | 4.25× |
| 100 | 1.606941 | 0.051975 | 30.92× |
| 1,000 | 15.076876 | 0.082970 | 181.72× |
| 10,000 | 148.762941 | 0.371933 | 399.97× |
| 100,000 | 1499.701023 | 3.401995 | 440.83× |
| 1,000,000 | 15061.141014 | 33.727884 | 446.55× |

**Explicación:** se divide el tiempo del bucle entre el vectorial; ambos siguen siendo O(N) con dimensión fija. La operación vectorial evita la interpretación de los bucles, aunque conserva temporales y depende de las bibliotecas numéricas de esta instalación.

**Distancias 3D.**

| N | Bucle (ms) | Vector (ms) | Aceleración |
|---|---|---|---|
| 10 | 0.259876 | 0.050068 | 5.19× |
| 100 | 1.915932 | 0.056028 | 34.20× |
| 1,000 | 17.983913 | 0.086069 | 208.95× |
| 10,000 | 180.494070 | 0.391960 | 460.49× |
| 100,000 | 1791.115999 | 3.540039 | 505.96× |
| 1,000,000 | 17824.225903 | 35.774946 | 498.23× |

**Explicación:** se divide el tiempo del bucle entre el vectorial; ambos siguen siendo O(N) con dimensión fija. La operación vectorial evita la interpretación de los bucles, aunque conserva temporales y depende de las bibliotecas numéricas de esta instalación.

| N | Iterativa (µs) | Recursiva (µs) | Comparaciones | Datos (bytes) |
|---|---|---|---|---|
| 10 | 69.502 | 109.429 | 4 | 80 |
| 100 | 97.138 | 173.247 | 7 | 800 |
| 1,000 | 122.740 | 236.468 | 10 | 8000 |
| 10,000 | 158.648 | 325.675 | 14 | 80000 |
| 100,000 | 186.094 | 392.855 | 17 | 800000 |
| 1,000,000 | 210.612 | 454.361 | 20 | 8000000 |
| 10,000,000 | 246.454 | 540.324 | 24 | 80000000 |

**Explicación:** las dos versiones devuelven el mismo índice. El número de comparaciones crece logarítmicamente hasta 24. Los bytes corresponden al arreglo compartido, no a los marcos recursivos. La diferencia temporal incluye el costo de las llamadas de función de Octave.

| Comprobación | Resultado |
|---|---|
| FFT | Pico 440 Hz; amplitud 1.000000000000 |
| Oscilador | x(0)=1; v(0)=3; energía no creciente |
| SVD n=100, k=7 | Error relativo 0.876583826782 |
| Reducción teórica SVD | 85.93 % |
| Caché FFT | 100 cambios de escala; una transformada |
| Caché SVD | Contadores 1, 1, 2, 3 para rango y cambios de matriz |

**Explicación:** al compartir la matriz con Python, la SVD reproduce el error 0.876583826782 dentro de redondeo de coma flotante. La reducción de 85.93 % es almacenamiento teórico de factores truncados; no es una reducción medida del consumo total del proceso. Las validaciones y la liberación se ejecutaron automáticamente; no se afirma una auditoría manual de memoria.

![Resultados medidos en GNU Octave](capturas/15_resultados_octave.png)

*Nota. Elaboración propia a partir de `benchmark_octave.csv`. Gráficas generadas en Python a partir de mediciones realizadas en GNU Octave; los cálculos y tiempos pertenecen a Octave.*

**Referencia:** GNU Octave. (s. f.). *GNU Octave*. https://octave.org/ La documentación describe una sintaxis ampliamente compatible con MATLAB, sin garantizar equivalencia completa.

## Referencias


American Psychological Association. (2020). Student paper setup guide. https://apastyle.apa.org/instructional-aids/student-paper-setup-guide.pdf

Arquitectura de interfaces gráficas y programación orientada a eventos: Patrones MVC, ciclos de eventos y flujos reactivos en ingeniería de software científico. (s. f.). [Diapositivas de clase no publicadas, archivo s3.pdf].

Domínguez Mayorga, C. R. (s. f.). Prototipado científico y vectorización: Eficiencia algorítmica en MATLAB y Python [Diapositivas de clase no publicadas, archivo s1.pdf].

Entornos de ejecución, compilación y despliegue de software científico. (s. f.). [Diapositivas de clase no publicadas, archivo S4 - Despliegue de Software Científico.pdf].

Fundamentos de análisis algorítmico y arquitectura de memoria: Una perspectiva comparativa entre MATLAB y Python. (s. f.). [Diapositivas de clase no publicadas, archivo S2 - Análisis Algorítmico y Memoria.pdf].

NumPy Developers. (s. f.-a). Broadcasting. NumPy documentation. https://numpy.org/doc/stable/user/basics.broadcasting.html

NumPy Developers. (s. f.-b). Copies and views. NumPy documentation. https://numpy.org/doc/stable/user/basics.copies.html

NumPy Developers. (s. f.-c). numpy.linalg.svd. NumPy documentation. https://numpy.org/doc/stable/reference/generated/numpy.linalg.svd.html

PyInstaller Development Team. (s. f.). Run-time information. PyInstaller documentation. https://pyinstaller.org/en/stable/runtime-information.html

Python Software Foundation. (s. f.-a). venv - Creation of virtual environments. Python documentation. https://docs.python.org/3/library/venv.html

Python Software Foundation. (s. f.-b). tracemalloc - Trace memory allocations. Python documentation. https://docs.python.org/3/library/tracemalloc.html
