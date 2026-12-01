from pathlib import Path
import csv,json,html
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,PageBreak,Image,Table,TableStyle,KeepTogether
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from PIL import Image as PI
R=Path(__file__).resolve().parents[1]; F=Path('/System/Library/Fonts/Supplemental')
for name,file in [('TimesAPA','Times New Roman.ttf'),('TimesAPAB','Times New Roman Bold.ttf'),('TimesAPAI','Times New Roman Italic.ttf')]:pdfmetrics.registerFont(TTFont(name,str(F/file)))
pdfmetrics.registerFontFamily('TimesAPA',normal='TimesAPA',bold='TimesAPAB',italic='TimesAPAI',boldItalic='TimesAPAB')
styles={'caption':ParagraphStyle('caption',fontName='TimesAPAI',fontSize=11,leading=14,spaceAfter=8),'p':ParagraphStyle('p',fontName='TimesAPA',fontSize=12,leading=24,firstLineIndent=36,spaceAfter=0),'h':ParagraphStyle('h',fontName='TimesAPAB',fontSize=12,leading=24,spaceAfter=6,alignment=1),'sub':ParagraphStyle('sub',fontName='TimesAPAB',fontSize=12,leading=24,spaceAfter=0),'note':ParagraphStyle('note',fontName='TimesAPA',fontSize=10,leading=14,spaceAfter=10),'ref':ParagraphStyle('ref',fontName='TimesAPA',fontSize=12,leading=24,leftIndent=36,firstLineIndent=-36,spaceAfter=0),'cell':ParagraphStyle('cell',fontName='TimesAPA',fontSize=10,leading=13)}
story=[]; md=[];fig_no=0;tab_no=0

def p(s,style='p'):
 escaped=html.escape(s)
 for chars,tag in [('₀₁₂₃₄₅₆₇₈₉','sub'),('⁰¹²³⁴⁵⁶⁷⁸⁹','super')]:
  for i,ch in enumerate(chars):escaped=escaped.replace(ch,f'<{tag}>{i}</{tag}>')
 escaped=escaped.replace('⁻','<super>-</super>').replace('x_d','x<sub>d</sub>').replace('A_k','A<sub>k</sub>')
 if style=='ref':
  for title in ['Student paper setup guide','Arquitectura de interfaces gráficas y programación orientada a eventos: Patrones MVC, ciclos de eventos y flujos reactivos en ingeniería de software científico','Prototipado científico y vectorización: Eficiencia algorítmica en MATLAB y Python','Entornos de ejecución, compilación y despliegue de software científico','Fundamentos de análisis algorítmico y arquitectura de memoria: Una perspectiva comparativa entre MATLAB y Python','Broadcasting','Copies and views','numpy.linalg.svd','Run-time information','venv - Creation of virtual environments','tracemalloc - Trace memory allocations']:
   escaped=escaped.replace(title,'<i>'+title+'</i>',1)
 story.append(Paragraph(escaped,styles[style]));md.append(s+'\n')
def h(s):p(s,'h');md[-1]='## '+md[-1]
def page():story.append(PageBreak());md.append('\n---\n')
def fig(file,title,maxh=245):
 global fig_no
 fig_no+=1;p('Figura '+str(fig_no),'sub');p(title,'caption');im=PI.open(R/'capturas'/file);w,he=im.size;scale=min(468/w,min(maxh,180)/he);story.append(Image(str(R/'capturas'/file),width=w*scale,height=he*scale));p('Nota. Elaboración propia a partir del código y de los resultados experimentales del proyecto.','note');md.append(f'![{title}](../capturas/{file})\n')
def table(headers,rows,title):
 global tab_no
 tab_no+=1;p('Tabla '+str(tab_no),'sub');p(title,'caption');data=[[Paragraph(html.escape(str(x)),styles['cell']) for x in row] for row in [headers]+rows];t=Table(data,colWidths=[468/len(headers)]*len(headers),repeatRows=1,hAlign='LEFT');t.setStyle(TableStyle([('LINEABOVE',(0,0),(-1,0),1,colors.black),('LINEBELOW',(0,0),(-1,0),.6,colors.black),('LINEBELOW',(0,-1),(-1,-1),1,colors.black),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4)]));story.append(t);story.append(Spacer(1,10));md.append('| '+' | '.join(headers)+' |\n|'+'---|'*len(headers)+'\n'+'\n'.join('| '+' | '.join(map(str,row))+' |' for row in rows)+'\n')
py=list(csv.DictReader(open(R/'resultados/benchmark_python.csv')));cpp=list(csv.DictReader(open(R/'resultados/benchmark_cpp.csv')));env=json.loads((R/'resultados/entorno.json').read_text())
def row(method,n,d=1):return next(x for x in py+cpp if x['metodo']==method and int(x['n'])==n and int(x['dimension'])==d)
def t(method,n,d=1):return float(row(method,n,d)['segundos'])
# cover
story.append(Spacer(1,140));h('Laboratorio científico interactivo: integración de vectorización, análisis algorítmico, arquitectura MVC y despliegue');p('Proyecto final de Programación avanzada','h');p('Python, ampliación GNU Octave y complemento C++','h');p('1 de diciembre de 2026','h');story.append(Spacer(1,70));p('Portada sin datos personales, institucionales ni del docente, por indicación del solicitante.','note');page()
h('Introducción')
p('El objetivo del proyecto es convertir los prototipos científicos de la asignatura en una aplicación ejecutable, comprobable y reutilizable. Se integran cinco actividades: distancias cartesianas, búsqueda binaria, análisis de una señal mediante FFT, respuesta de un oscilador y aproximación de una matriz mediante SVD. Estas actividades integran las cuatro unidades (Domínguez Mayorga, s. f.; Fundamentos de análisis algorítmico y arquitectura de memoria, s. f.; Arquitectura de interfaces gráficas y programación orientada a eventos, s. f.; Entornos de ejecución, compilación y despliegue de software científico, s. f.).')
p('La aplicación principal utiliza Python, NumPy y una interfaz local de navegador. C++ se entrega como extensión para contrastar algoritmos compilados. MATLAB Compiler, Streamlit y la nube son alternativas, no implementaciones de esta entrega.')
p('Se entregan código comentado, datos CSV y JSON, pruebas, figuras, un ejecutable autónomo para macOS con Apple Silicon y este reporte. Los comentarios [U1], [U2], [U3] y [U4] identifican la relación con cada unidad. La evaluación distingue las garantías matemáticas y estructurales de las observaciones experimentales limitadas al equipo utilizado.')
h('Marco teórico: representación y eficiencia')
p('Para un punto de d coordenadas, la distancia es r = √(x₁² + … + x_d²). Tanto el bucle como la versión vectorial requieren O(Nd) operaciones; con d fijo, O(N). Vectorizar reduce el trabajo interpretado y permite que bibliotecas compiladas recorran los datos. No cambia por sí solo la complejidad asintótica ni demuestra ejecución SIMD. NumPy ofrece operaciones sobre arreglos y reglas de broadcasting que evitan replicaciones innecesarias cuando las formas son compatibles (NumPy Developers, s. f.-a).')
page();h('Marco teórico: algoritmos, memoria y separación de responsabilidades')
p('La búsqueda binaria mantiene un intervalo ordenado y descarta aproximadamente la mitad en cada comparación. Su recurrencia es T(N) = T(N/2) + O(1), por lo que el tiempo es O(log N). La versión iterativa utiliza espacio auxiliar O(1); la recursiva conserva O(log N) marcos. Con diez millones de elementos, la búsqueda del último valor requiere 24 niveles: no implica diez millones de llamadas recursivas. El caso base es un intervalo vacío y cada llamada reduce su longitud; esto demuestra terminación (Fundamentos de análisis algorítmico y arquitectura de memoria, s. f.).')
p('El tamaño de un arreglo no equivale a la memoria total del proceso. Se distinguen datos de entrada, asignaciones auxiliares, pila de llamadas y memoria residente. Una vista puede compartir el almacenamiento original; una copia crea otro búfer. La contigüidad y el tipo homogéneo explican parte de la diferencia respecto de una lista de objetos Python. En MATLAB, copy-on-write es una estrategia distinta y no se debe suponer que las vistas NumPy la reproducen (NumPy Developers, s. f.-b).')
p('MVC separa el cálculo del modelo, la coordinación del controlador y la representación de la vista. Los eventos de la interfaz inician solicitudes; el modelo devuelve datos sin crear ventanas. En este proyecto, el navegador conserva su ciclo de eventos y el servidor atiende solicitudes mediante hilos, con un bloqueo que impide cálculos simultáneos sobre la misma caché. Esto es diferente de la reevaluación completa típica de una interfaz reactiva como Streamlit (Arquitectura de interfaces gráficas y programación orientada a eventos, s. f.).')
p('La FFT obtiene amplitudes por frecuencia; el oscilador satisface x″ + 2ζω₀x′ + ω₀²x = 0 en régimen subamortiguado; la SVD expresa A = UΣVᵀ y permite construir A_k con las primeras k componentes. La selección de rango intercambia almacenamiento y error. La rutina de NumPy devuelve los valores singulares ordenados y los factores necesarios para esa reconstrucción (NumPy Developers, s. f.-c).')
page();h('Desarrollo: correspondencia con las cuatro unidades')
table(['Unidad y propiedad','Implementación y evidencia'],[
['U1: vectores, preasignación, máscaras y vectorización','modelo.py: puntos, distancias_iterativas, distancias_vectoriales y filtro_radio. Dos y tres dimensiones, hasta 1 000 000 de puntos. Igualdad con tolerancia numérica.'],
['U2: finitud, determinismo y complejidad','Intervalo decreciente y caso base en buscar_recursivo; búsqueda iterativa equivalente; entradas deterministas y semilla fija en SVD.'],
['U2: memoria y estructuras','Arreglos tipados, vistas/copias, dataclass con slots; pico auxiliar con tracemalloc y RSS en ensayo de 200 ciclos.'],
['U3: eventos, MVC, estado y validación','Modelo sin dependencias de interfaz; controlador con caché acotada; vista HTML/JS; errores recuperables y restablecimiento.'],
['U4: aislamiento, empaquetado y prueba externa','Manifiestos fijados, .spec con rutas relativas, recursos incluidos, binario reubicado probado con entorno mínimo.'],
['Trazabilidad y apoyo de IA','Marcadores de unidad y de asistencia de interfaz, pruebas y límites documentados; código fuente y resultados entregados.']], 'Matriz de cumplimiento y localización de evidencias')
p('La tabla identifica las evidencias de cada unidad. Los frameworks, compiladores y servicios de nube se analizan como alternativas; los principios compartidos se implementan en la solución local.')
p('Procedimiento: crear un entorno aislado; implementar modelos puros; añadir casos conocidos y límites; medir por separado tiempo y memoria; conectar el controlador y la vista; empaquetar; trasladar el binario a una carpeta temporal; comprobar recursos y operaciones mediante HTTP; conservar datos y generar este documento.')
page();h('Desarrollo: protocolo experimental')
p('Las mediciones se realizaron el 28 de noviembre de 2026 en macOS 26.6.2, arquitectura arm64, ocho CPU lógicas y 16 GiB de RAM, con Python 3.12.14 y NumPy 2.3.5. Se utiliza la mediana de cinco bloques tras un calentamiento; cada bloque de búsqueda repite 1 000 llamadas. Se excluyen generación, validación, HTTP y gráficas. La interfaz muestra tiempos individuales, no estas medianas.')
p('Las distancias usan N = 10, 100, 1 000, 10 000, 100 000 y 1 000 000, en 2D y 3D. La búsqueda añade N = 10 000 000 y busca el último valor de un arreglo de pares ordenados. Las entradas de distancias se obtienen con una fórmula modular idéntica en Python y C++. C++ se compiló con optimización -O2; el resultado incluye el efecto legítimo del compilador y no atribuye toda la diferencia al lenguaje.')
p('La memoria auxiliar se mide en una ejecución separada con tracemalloc, después de construir los datos. El RSS registra memoria residente del proceso durante el ensayo de repetición. No son magnitudes equivalentes: tracemalloc no garantiza cobertura de toda la memoria nativa (Python Software Foundation, s. f.-b).')
fig('02_datos_distancias.png','Datos deterministas y distribución de distancias',220)
page();h('Resultados de la unidad 1: procesamiento escalar y vectorial')
rows=[]
for d in (2,3):
 for m in ('python_bucle','python_vector','cpp_bucle'):rows.append([f'{d}D',m,f'{t(m,1000000,d)*1000:.3f}'])
table(['Dimensión','Método','Tiempo (ms)'],rows,'Comparación para 1 000 000 de puntos')
p('El tiempo del bucle Python incluye la interpretación de cada operación; la versión vectorial traslada el recorrido a NumPy. Para 2D, la aceleración medida es %.1f veces y para 3D, %.1f veces. El bucle compilado de C++ demuestra que eliminar la sintaxis for no es una condición universal para obtener buen rendimiento. Todos los métodos conservan orden O(N) con dimensión fija.'%(t('python_bucle',1000000,2)/t('python_vector',1000000,2),t('python_bucle',1000000,3)/t('python_vector',1000000,3)))
fig('01_tiempos_distancias.png','Escalamiento temporal en 2D y 3D',230)
page();h('Implementación de la vectorización y exactitud')
fig('10_codigo_vectorizacion.png','Operación vectorial y filtro mediante máscara lógica',260)
p('La entrada se genera una sola vez y ambas implementaciones reciben los mismos puntos. La salida del bucle se reserva antes de iterar. La versión algebraica emplea einsum para sumar productos por fila sin construir una matriz completa de cuadrados. La salida ocupa O(N) y los datos O(Nd); las asignaciones temporales no desaparecen completamente. El filtro por radio utiliza una máscara lógica y se puede modificar sin recalcular las distancias.')
p('Las pruebas incluyen los puntos (3, 4), (0, 0) y (5, 12), cuyos resultados exactos son 5, 0 y 13. También se contrastan las salidas para ambas dimensiones y se rechazan formas o valores no válidos. El contraste C++/Python de 20 puntos obtuvo un error absoluto máximo de 1.42 × 10⁻¹⁴. Esto respalda equivalencia dentro de tolerancia de coma flotante, no identidad bit a bit para todos los datos posibles.')
page();h('Resultados de la unidad 2: iteración y recursión')
methods=['python_iterativo','python_recursivo','cpp_iterativo','cpp_recursivo']
# nombres exactos conservados en CSV
available=sorted(set(x['metodo'] for x in py+cpp if x['actividad']=='busqueda'))
table(['Método','Tiempo por búsqueda (µs)'],[[m,f'{t(m,10000000)*1e6:.4f}'] for m in available],'Búsqueda del último valor entre 10 000 000 de elementos')
p('Ambas versiones encuentran el índice 9 999 999. La versión recursiva Python incurre en llamadas adicionales, aunque comparte el mismo número de comparaciones. Los resultados C++ son de búsquedas repetidas con cachés calientes y entradas fijas: no representan todas las consultas ni permiten inferir rendimiento de una aplicación completa. La profundidad máxima observada es 24; no fue necesario aumentar el límite de recursión.')
fig('03_busqueda.png','Tiempo de búsqueda y crecimiento de la profundidad',235)
page();h('Memoria: datos, estructuras y espacio auxiliar')
search=[x for x in py if x['actividad']=='busqueda' and int(x['n'])==10000000]
table(['Concepto','Valor medido'],[['Datos de búsqueda: 10 000 000 int64','80 000 000 bytes']]+[[x['metodo']+': pico auxiliar',x['pico_asignaciones_bytes']+' bytes'] for x in search]+[['Lista Python: 10 000 enteros','360 056 bytes (estimación)'],['Arreglo NumPy: 10 000 int64','80 000 bytes (búfer)']], 'Magnitudes de memoria con alcances diferenciados')
p('El arreglo grande es compartido por ambas búsquedas; no se copia en las llamadas recursivas. La mayor memoria auxiliar recursiva corresponde a sus marcos y objetos temporales. La comparación lista/arreglo muestra sobrecarga de objetos, pero nbytes omite la cabecera del ndarray y la suma getsizeof es una estimación específica de esta construcción. Se comprobó que un slice comparte memoria y una copia explícita no. Los registros con slots evitan un diccionario de atributos por instancia (NumPy Developers, s. f.-b).')
fig('04_memoria_estructuras.png','Espacio auxiliar y representación de datos',210)
page();h('Actividad de señal: FFT y validación')
fig('05_fft.png','Señal de 440 Hz y espectro unilateral',250)
p('Con frecuencia de señal 440 Hz, muestreo 10 000 Hz y duración de un segundo, el pico aparece exactamente en el bin 440 Hz y su amplitud es aproximadamente 1. Se normaliza el espectro unilateral, evitando duplicar las componentes de continua y Nyquist. Las pruebas contemplan tamaños pares e impares. La detección coincide aquí con un bin de la FFT; no garantiza igual precisión para duraciones o frecuencias que produzcan fuga espectral.')
p('Se exige fs > 2f, además de valores finitos y duración y tamaño válidos. Una solicitud con fs = 880 Hz se rechaza y conserva el último cálculo correcto. Al alternar 100 veces la escala lineal y logarítmica, el contador de FFT permaneció en 1: cambiar la presentación no exige recalcular la transformada. La separación entre cálculo y visualización concreta el criterio de reutilización de la unidad 3 (Arquitectura de interfaces gráficas y programación orientada a eventos, s. f.).')
page();h('Actividad de oscilador: condiciones iniciales y estabilidad')
fig('06_oscilador.png','Desplazamiento y plano de fase del oscilador amortiguado',255)
p('El modelo evalúa la solución analítica subamortiguada, con frecuencia natural 2.5 Hz, ζ = 0.15, desplazamiento inicial 1 y velocidad inicial 3 para esta figura. La función sinc evita una división numéricamente problemática cuando la frecuencia amortiguada se aproxima a cero. Se limita 0 ≤ ζ < 1 porque la expresión implementada corresponde a ese régimen; no se extrapola a amortiguamiento crítico ni sobreamortiguado.')
p('Las pruebas comprueban x(0), v(0), el rechazo de parámetros inválidos y el descenso de la energía mecánica para un caso amortiguado. El plano de fase conserva el orden temporal de los puntos y evidencia la convergencia hacia el origen. El restablecimiento de la interfaz devuelve sus valores nominales, incluido v(0) = 0; la velocidad 3 de esta figura corresponde a una actividad adicional, no al valor predeterminado.')
page();h('Actividad de matriz: SVD, precisión y almacenamiento')
fig('07_svd.png','Valores singulares y aproximación de rango 7',230)
table(['Indicador para n = 100, k = 7','Resultado'],[['Error relativo de Frobenius','0.876584'],['Reducción teórica de almacenamiento de factores','85.93 %'],['Arreglos considerados por el modelo','320 800 bytes']], 'Evaluación de la aproximación matricial')
p('Se conservan las siete componentes de mayor valor singular. La matriz aleatoria no presenta necesariamente una estructura de rango bajo; por eso el error es elevado pese a la reducción teórica. Esta reducción compara n² valores con 2nk + k factores, y no expresa la reducción real del RSS: la aplicación conserva factores completos para reutilizarlos. El error se contrasta con la energía de los valores singulares descartados (NumPy Developers, s. f.-c).')
page();h('Arquitectura MVC, caché y manejo de eventos')
fig('09_cache.png','Número acumulado de factorizaciones al variar n y k',200)
p('La secuencia (100, 1), (100, 7), (250, 1), (250, 25), (100, 1) produce contadores 1, 1, 2, 2 y 3. Variar k reutiliza los factores; cambiar n sustituye la única entrada SVD. Regresar a 100 requiere recalcular porque la caché no conserva un historial ilimitado. La actualización ocurre después de validar y calcular con éxito, de modo que un error no destruye el estado válido.')
p('El controlador mantiene hasta cuatro entradas: distancias, búsqueda, FFT y SVD. La vista dibuja SVG y formatea números, pero no resuelve los modelos. Las llamadas fetch son asíncronas y los controles se bloquean durante la operación. Un bloqueo del controlador evita modificaciones simultáneas. La exportación JSON conserva los parámetros efectivamente calculados y no los valores editados después del cálculo.')
p('La revisión estática de importaciones confirmó que los modelos no importan bibliotecas de interfaz. Las pruebas DOM con jsdom ejercitaron las cinco actividades, mensajes de error, restablecimiento y liberación. Estas pruebas verifican eventos y estructura DOM; no equivalen a inspección visual en un navegador real, cuyo arranque quedó bloqueado por el entorno de ejecución.')
page();h('Ensayo de memoria y alcance de las verificaciones')
fig('08_estres_memoria.png','Memoria durante 200 ciclos de actualización',240)
p('Después de 20 ciclos de calentamiento se ejecutaron 200 ciclos con cambios de escala, rango, oscilador y entradas inválidas. Se registró memoria cada 20 ciclos. El RSS pasó de 173.33 a 125.39 MiB, sin crecimiento acumulativo observado al final del ensayo. La caída se relaciona con la recuperación de memoria del proceso después de las mediciones previas; no debe interpretarse como consumo negativo de una actividad.')
p('La memoria trazada retenida pasó de 96 a 3 904 bytes; el propio registro de muestras también genera objetos. Los contadores de FFT y SVD permanecieron en 1 durante este ensayo con dimensión fija. Liberar la caché eliminó las referencias controladas, aunque los asignadores pueden retener memoria para reutilizarla. Este resultado automatizado acotado no demuestra ausencia universal de fugas ni constituye una medición manual documentada (Python Software Foundation, s. f.-b).')
p('Se ejecutaron nueve pruebas de modelos, caja negra del ejecutable y pruebas DOM. Los archivos de resultados conservan las evidencias. Las figuras son gráficas experimentales y capturas del código real, no capturas de un navegador.')
page();h('Despliegue y ejecución del producto')
p('El entorno virtual separa dependencias y los manifiestos fijan sus versiones. PyInstaller agrupa el intérprete, NumPy y recursos web en una distribución onedir. El .spec usa rutas relativas y los recursos se resuelven desde __file__, sin depender del directorio de inicio (Python Software Foundation, s. f.-a; PyInstaller Development Team, s. f.).')
p('El binario se copió a una carpeta temporal con espacios, se ejecutó con PATH limitado a /usr/bin:/bin y desde un directorio ajeno al código. La autoprueba y las llamadas HTTP fueron satisfactorias. Esto acredita independencia del entorno virtual original en el mismo equipo. La entrega nativa corresponde a macOS arm64; Windows y Linux requieren reconstrucción en su plataforma.')
p('Para abrirlo se ejecuta distribucion/Abrir_laboratorio.command o el binario LaboratorioCientifico dentro de su carpeta. Se abre el navegador en una dirección local con puerto disponible. Funciona sin Internet. Escucha en 127.0.0.1 y exige un token efímero. Cerrar aplicación termina el servidor.')
fig('13_codigo_despliegue.png','Resolución de recursos y estructura del servidor local',190)
page();h('C++ como extensión y reproducibilidad')
p('El complemento C++ implementa el mismo generador determinista, distancias y búsqueda iterativa y recursiva. No sustituye las cinco actividades gráficas de Python. Su ejecutable permite autopruebas y exportación de mediciones CSV. Se entrega el código C++17 y CMakeLists.txt; puede recompilarse con clang++ -O2 -std=c++17. Un acumulador observable evita eliminar los cálculos medidos como código sin efectos.')
p('La equivalencia cruzada de distancias se verificó con 20 resultados. En 2D, el contenedor C++ conserva tres coordenadas por punto para unificar la estructura; por tanto, su almacenamiento no debe compararse como si coincidiera con la matriz NumPy de dos columnas. La implementación compilada puede aplicar optimizaciones, incluida la transformación de llamadas recursivas; no se supone una garantía general de eliminación de recursión de cola.')
h('Asistencia de inteligencia artificial y auditoría')
p('Se utilizó IA generativa como apoyo en la organización del proyecto, generación de código, interfaz HTML/CSS/JavaScript, pruebas, gráficos y redacción. Los encabezados [IA] identifican la asistencia de interfaz. La verificación se realizó con casos analíticos, equivalencia entre implementaciones, pruebas automatizadas, mediciones y revisión estructural. No se atribuye al usuario una auditoría manual que no esté documentada, ni se afirma que la IA garantice corrección por sí misma.')
page();h('Conclusiones')
p('La integración demuestra que rendimiento, claridad arquitectónica y distribución deben verificarse con evidencias distintas. La vectorización redujo el costo de interpretación sin cambiar el orden lineal de las distancias; la búsqueda recursiva conservó profundidad logarítmica con mayor espacio auxiliar en Python. La caché evitó cálculos repetidos y la separación MVC permitió probar los modelos sin ventanas. El ejecutable funcionó fuera del entorno original, y el reporte conserva las condiciones de medición y sus límites. Queda como ampliación la validación visual en navegadores y la distribución firmada y probada en más equipos.')
p('Nota editorial. Se aplican márgenes de 2.54 cm, fuente Times New Roman de 12 puntos, doble espaciado en el cuerpo, numeración superior y sangría francesa en referencias, siguiendo la guía de APA (American Psychological Association, 2020). Las tablas y notas utilizan espaciado compacto para facilitar la lectura. Se omiten los datos personales de portada por solicitud expresa.','note')
page();h('Ampliación: implementación ejecutada en GNU Octave')
p('Se incorpora una versión de consola ejecutada en GNU Octave 10.3.0 el 1 de diciembre de 2026. Los archivos .m implementan distancias, búsqueda binaria, FFT, oscilador y SVD. Python conserva la interfaz de navegador y C++ el complemento compilado. La sintaxis de Octave es ampliamente compatible con MATLAB, pero no se ejecutó MATLAB ni se le atribuyen estos resultados (GNU Octave, s. f.).')
p('modelo_octave.m contiene las funciones numéricas; controlador_octave.m recibe y devuelve un estado explícito con caché; ejecutar_octave.m actúa como entrada de consola, ejecuta verificaciones y exporta datos. Los modelos no crean ventanas. Los comentarios [U1] a [U4] vinculan las propiedades del curso. Octave requiere instalación independiente.')
p('Las pruebas verifican distancias 2D/3D, búsqueda hasta diez millones, FFT par/impar, entradas inválidas, oscilador, SVD, caché y liberación. La SVD usa la matriz de Python exportada con 17 cifras significativas.')
table(['Comprobación GNU Octave','Resultado'],[['FFT nominal','440 Hz; amplitud 1'],['Oscilador','x(0)=1; v(0)=3; energía no creciente'],['SVD n=100, k=7','Error 0.876583826782; reducción 85.93 %'],['100 escalas FFT','Una transformada'],['Cambio de rango y matriz SVD','Contadores 1, 1, 2, 3']], 'Resultados de la ampliación numérica')
p('La coincidencia del error SVD con Python se verifica dentro del redondeo de coma flotante. El cambio de escala no recalcula la FFT y el cambio de rango reutiliza factores. La reducción SVD es teórica, no un porcentaje medido del RSS.')
page();h('GNU Octave: medición temporal y procedimiento de ejecución')
octrows=list(csv.DictReader(open(R/'resultados/benchmark_octave.csv')))
maximos=[r for r in octrows if int(r['n'])==(1000000 if r['actividad']=='distancias' else 10000000)]
table(['Actividad / dimensión','Método','Tiempo (ms)'],[[r['actividad']+' / '+r['dimension'],r['metodo'],f"{float(r['segundos'])*1000:.6f}"] for r in maximos], 'Octave en el tamaño máximo de cada experimento')
p('Se usa una ejecución de calentamiento y la mediana de cinco bloques. Cada bloque de búsqueda contiene 1 000 llamadas. La generación, validación de puntos y figuras quedan fuera del cronometraje; se incluye el despacho a la función .m. Estas mediciones son posteriores a las de Python/C++ del 28 de noviembre, por lo que no representan una comparación simultánea.')
fig('15_resultados_octave.png','Escalamiento temporal medido en GNU Octave',150)
p('El CSV registra bytes de datos, no pico auxiliar ni RSS. p.^2 crea un temporal N × d y whos no incluye la pila recursiva. Añadir octave al path y ejecutar ejecutar_octave(false) para pruebas o ejecutar_octave(true) para medir. Los comandos completos están en el README.')
page();h('Referencias')
refs=[
'American Psychological Association. (2020). Student paper setup guide. https://apastyle.apa.org/instructional-aids/student-paper-setup-guide.pdf',
'Arquitectura de interfaces gráficas y programación orientada a eventos: Patrones MVC, ciclos de eventos y flujos reactivos en ingeniería de software científico. (s. f.). [Diapositivas de clase no publicadas].',
'Domínguez Mayorga, C. R. (s. f.). Prototipado científico y vectorización: Eficiencia algorítmica en MATLAB y Python [Diapositivas de clase no publicadas].',
'Entornos de ejecución, compilación y despliegue de software científico. (s. f.). [Diapositivas de clase no publicadas].',
'Fundamentos de análisis algorítmico y arquitectura de memoria: Una perspectiva comparativa entre MATLAB y Python. (s. f.). [Diapositivas de clase no publicadas].',
'GNU Octave. (s. f.). GNU Octave. https://octave.org/',
'NumPy Developers. (s. f.-a). Broadcasting. NumPy documentation. https://numpy.org/doc/stable/user/basics.broadcasting.html',
'NumPy Developers. (s. f.-b). Copies and views. NumPy documentation. https://numpy.org/doc/stable/user/basics.copies.html',
'NumPy Developers. (s. f.-c). numpy.linalg.svd. NumPy documentation. https://numpy.org/doc/stable/reference/generated/numpy.linalg.svd.html',
'PyInstaller Development Team. (s. f.). Run-time information. PyInstaller documentation. https://pyinstaller.org/en/stable/runtime-information.html',
'Python Software Foundation. (s. f.-a). venv — Creation of virtual environments. Python documentation. https://docs.python.org/3/library/venv.html',
'Python Software Foundation. (s. f.-b). tracemalloc — Trace memory allocations. Python documentation. https://docs.python.org/3/library/tracemalloc.html']
for ref in refs:p(ref.replace('—','-'),'ref')

def footer(c,doc):c.setFont('TimesAPA',12);c.drawRightString(540,756,str(doc.page))
doc=SimpleDocTemplate(str(R/'Reporte_Proyecto_Final.pdf'),pagesize=(612,792),rightMargin=72,leftMargin=72,topMargin=72,bottomMargin=72,title='Laboratorio científico interactivo - Proyecto final',author='')
doc.build(story,onFirstPage=footer,onLaterPages=footer)
(R/'documentacion/Reporte_Proyecto_Final.md').write_text('\n'.join(md))
print('Reporte generado')
