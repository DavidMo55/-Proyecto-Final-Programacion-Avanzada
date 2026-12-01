"""[U4] Servidor local empaquetable; sin dependencias de CDN ni servicios externos."""
import argparse
import json
import os
from pathlib import Path
import secrets
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from controlador import Controlador

# [U4] __file__ se resuelve dentro del bundle de PyInstaller; nunca se usa el cwd.
RECURSOS=Path(__file__).resolve().parent/'web'


def crear_servidor(puerto=0):
    controlador=Controlador();token=secrets.token_urlsafe(32)
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def responder(self,codigo,data,tipo='application/json; charset=utf-8'):
            if not isinstance(data,bytes):data=json.dumps(data,ensure_ascii=False,allow_nan=False).encode()
            self.send_response(codigo);self.send_header('Content-Type',tipo);self.send_header('Content-Length',str(len(data)))
            self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.end_headers();self.wfile.write(data)
        def do_GET(self):
            ruta=self.path.split('?',1)[0]
            if ruta=='/api/info':return self.responder(200,{'token':token,'version':'1.0.0','python':sys.version.split()[0],'empaquetado':bool(getattr(sys,'frozen',False)),'arquitectura':'MVC · Python + NumPy','cache':'Una configuración por actividad; servicio local de un usuario'})
            archivos={'/':('index.html','text/html; charset=utf-8'),'/vista.js':('vista.js','text/javascript; charset=utf-8'),'/estilos.css':('estilos.css','text/css; charset=utf-8')}
            if ruta not in archivos:return self.responder(404,{'error':'Recurso no encontrado'})
            nombre,tipo=archivos[ruta];return self.responder(200,(RECURSOS/nombre).read_bytes(),tipo)
        def do_POST(self):
            # [U4] Token efímero por proceso: no hay credenciales incrustadas ni CORS abierto.
            if self.headers.get('X-Lab-Token')!=token:return self.responder(403,{'error':'Solicitud no autorizada'})
            try:
                longitud=int(self.headers.get('Content-Length','0'))
                if not 0<longitud<=8192:raise ValueError('Solicitud de tamaño inválido.')
                p=json.loads(self.rfile.read(longitud))
                if not isinstance(p,dict):raise ValueError('Se requiere un objeto de parámetros.')
                if self.path=='/api/cerrar':
                    self.responder(200,{'ok':True});threading.Thread(target=self.server.shutdown,daemon=True).start();return
                if not self.path.startswith('/api/'):raise ValueError('Ruta no válida.')
                self.responder(200,controlador.ejecutar(self.path[5:],p))
            except (ValueError,TypeError,OverflowError) as e:self.responder(400,{'error':str(e)})
            except RuntimeError as e:self.responder(409,{'error':str(e)})
            except Exception:self.responder(500,{'error':'No fue posible completar el cálculo.'})
    server=ThreadingHTTPServer(('127.0.0.1',puerto),Handler)
    server.controlador=controlador
    return server


def main():
    p=argparse.ArgumentParser(description='Laboratorio científico de las cuatro unidades')
    p.add_argument('--port',type=int,default=0);p.add_argument('--no-browser',action='store_true');p.add_argument('--self-test',action='store_true')
    args=p.parse_args()
    if args.self_test:
        c=Controlador();assert c.ejecutar('fft',{})['metricas']['Pico (Hz)']==440
        assert c.ejecutar('busqueda',{'n':1000,'objetivo':1998})['metricas']['Índice encontrado']==999
        assert (RECURSOS/'index.html').exists();print('SELF-TEST OK: modelo y recursos incluidos');return
    server=crear_servidor(args.port);url=f'http://127.0.0.1:{server.server_port}'
    print(f'LAB_URL={url}',flush=True)
    if not args.no_browser:webbrowser.open(url)
    try:server.serve_forever(poll_interval=.2)
    except KeyboardInterrupt:pass
    finally:server.server_close()

if __name__=='__main__':main()
