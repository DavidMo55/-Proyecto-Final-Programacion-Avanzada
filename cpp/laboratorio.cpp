// [IA/U1-U4] Complemento nativo C++17. Sin dependencias de Python, Qt ni rutas absolutas.
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
using Clock=std::chrono::steady_clock;
using Points=std::vector<std::array<double,3>>;
volatile double observador=0;
// [U1/U2] Modelo sin interfaz: contenedores RAII, preasignación y esquema idéntico a Python.
Points puntos(std::size_t n){if(n<1||n>1000000)throw std::invalid_argument("N fuera de rango");Points p(n);for(std::size_t i=0;i<n;++i)for(int j=0;j<3;++j)p[i][j]=double((i*(17+2*j)+13*j)%1009)/10.-50.;return p;}
std::vector<double> distancias(const Points&p,int d){if(d!=2&&d!=3)throw std::invalid_argument("Dimensión inválida");std::vector<double> r(p.size());for(std::size_t i=0;i<p.size();++i){double s=0;for(int j=0;j<d;++j)s+=p[i][j]*p[i][j];r[i]=std::sqrt(s);}return r;}
// [U2] Contrato: arreglo ordenado. Índices inclusivos; búsqueda ausente devuelve -1.
long buscar_iterativo(const std::vector<std::int64_t>&a,std::int64_t t){long lo=0,hi=long(a.size())-1;while(lo<=hi){long m=lo+(hi-lo)/2;if(a[m]==t)return m;if(a[m]<t)lo=m+1;else hi=m-1;}return -1;}
long visitar(const std::vector<std::int64_t>&a,std::int64_t t,long lo,long hi){if(lo>hi)return -1;long m=lo+(hi-lo)/2;if(a[m]==t)return m;if(a[m]<t)return visitar(a,t,m+1,hi);return visitar(a,t,lo,m-1);}
long buscar_recursivo(const std::vector<std::int64_t>&a,std::int64_t t){return visitar(a,t,0,long(a.size())-1);}
template<class F> double medir(F f,int batch=1){std::vector<double> ts;f();for(int r=0;r<5;++r){auto t=Clock::now();for(int j=0;j<batch;++j)f();ts.push_back(std::chrono::duration<double>(Clock::now()-t).count()/batch);}std::sort(ts.begin(),ts.end());return ts[2];}
void verificar(){auto p=puntos(10);auto r=distancias(p,3);if(std::abs(r[0]-std::sqrt(2500+48.7*48.7+47.4*47.4))>1e-10)throw std::runtime_error("Distancia incorrecta");std::vector<std::int64_t>a{0,2,4,6};for(long t=-1;t<=7;t++){if(buscar_iterativo(a,t)!=buscar_recursivo(a,t))throw std::runtime_error("Búsquedas diferentes");}std::cout<<"SELF-TEST C++ OK\n";}
int main(int argc,char**argv){try{if(argc<2||std::string(argv[1])=="--test"){verificar();std::cout<<"Uso: laboratorio_cpp --benchmark salida.csv | --muestra\n";return 0;}
 if(std::string(argv[1])=="--muestra"){auto p=puntos(10);for(int d:{2,3}){auto r=distancias(p,d);for(int i=0;i<10;++i)std::cout<<d<<','<<i<<','<<std::setprecision(17)<<r[i]<<'\n';}return 0;}
 if(std::string(argv[1])!="--benchmark"||argc!=3)throw std::invalid_argument("Argumentos inválidos");
 // [U4] Ruta de salida suministrada por el usuario; no depende del equipo de desarrollo.
 std::ofstream out(argv[2]);if(!out)throw std::runtime_error("No se pudo abrir salida");out<<"actividad,n,dimension,metodo,segundos,bytes_datos\n"<<std::setprecision(17);
 for(int d:{2,3})for(std::size_t n=10;n<=1000000;n*=10){auto p=puntos(n);double t=medir([&]{auto r=distancias(p,d);observador=r.back();});out<<"distancias,"<<n<<','<<d<<",cpp_bucle,"<<t<<','<<(p.size()*sizeof(p[0])+n*sizeof(double))<<'\n';}
 for(std::size_t n=10;n<=10000000;n*=10){std::vector<std::int64_t>a(n);for(std::size_t i=0;i<n;i++)a[i]=2*i;std::int64_t t=2*n-2;auto x=medir([&]{observador=buscar_iterativo(a,t);},1000);auto y=medir([&]{observador=buscar_recursivo(a,t);},1000);out<<"busqueda,"<<n<<",1,cpp_iterativa,"<<x<<','<<n*sizeof(std::int64_t)<<'\n';out<<"busqueda,"<<n<<",1,cpp_recursiva,"<<y<<','<<n*sizeof(std::int64_t)<<'\n';}
 std::cout<<"Benchmark C++ terminado: "<<argv[2]<<'\n';
 }catch(const std::exception&e){std::cerr<<e.what()<<'\n';return 1;}}
