## Ampliación en GNU Octave

Se añadió una implementación **ejecutada en GNU Octave 10.3.0**, con archivos `.m`. Python conserva la aplicación de navegador y C++ sigue siendo el extra compilado. Octave aporta una versión de consola con modelos, controlador y pruebas independientes. **No se ejecutó MATLAB**: compartir sintaxis no equivale a validar en ese producto ni permite atribuirle estos tiempos.

### Archivos y ejecución

- [Modelo Octave](../octave/modelo_octave.m): distancias, búsqueda, FFT, oscilador y SVD; comentarios `[U1]`, `[U2]` y `[U3]`.
- [Controlador Octave](../octave/controlador_octave.m): estado explícito, validación, caché y liberación.
- [Vista de consola y pruebas](../octave/ejecutar_octave.m): verifica resultados, imprime el resumen y exporta CSV; marcador `[U4]`.
- [Matriz común](../octave/matriz_comun_100.csv): la misma matriz 100 × 100 usada en Python, exportada con 17 cifras significativas.
- [Registro de pruebas](../resultados/pruebas_octave.log), [entorno](../resultados/entorno_octave.txt), [mediciones completas](../resultados/benchmark_octave.csv) y [resultados numéricos](../resultados/resumen_octave.csv).

Con GNU Octave instalado y disponible en PATH, abrir la terminal de VS Code en esta carpeta:

```sh
octave-cli --no-init-file --no-site-file --no-history --quiet --eval "addpath('octave'); ejecutar_octave(false);"
```

Para ejecutar también todas las mediciones:

```sh
octave-cli --no-init-file --no-site-file --no-history --quiet --eval "addpath('octave'); ejecutar_octave(true);"
```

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

![Resultados medidos en GNU Octave](../capturas/15_resultados_octave.png)

*Nota. Elaboración propia a partir de `benchmark_octave.csv`. Gráficas generadas en Python a partir de mediciones realizadas en GNU Octave; los cálculos y tiempos pertenecen a Octave.*

**Referencia:** GNU Octave. (s. f.). *GNU Octave*. https://octave.org/ La documentación describe una sintaxis ampliamente compatible con MATLAB, sin garantizar equivalencia completa.

