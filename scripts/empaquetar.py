"""[U4] Construcción reproducible desde el manifiesto y rutas relativas."""
from pathlib import Path
import subprocess,sys,os
root=Path(__file__).resolve().parents[1]
os.environ.setdefault('PYINSTALLER_CONFIG_DIR',str(root/'.build/pyinstaller-cache'))
subprocess.run([sys.executable,'-m','PyInstaller','--noconfirm','--clean','--distpath',str(root/'distribucion'),'--workpath',str(root/'.build'),str(root/'scripts/LaboratorioCientifico.spec')],check=True)
