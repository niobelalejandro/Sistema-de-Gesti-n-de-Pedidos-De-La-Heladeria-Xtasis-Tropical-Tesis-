import os
import sys
from pathlib import Path

def obtener_ruta_base():
    """Obtiene la ruta base para recursos (imágenes, iconos, etc.)"""
    try:
        if getattr(sys, 'frozen', False):
            # PyInstaller crea una carpeta temporal en _MEIPASS
            base_path = getattr(sys, '_MEIPASS', os.path.dirname(sys.executable))
        else:
            # En desarrollo
            base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        return base_path
    except Exception:
        return os.path.abspath(".")

def obtener_ruta(*args):
    """Construye una ruta completa para recursos"""
    try:
        base_path = obtener_ruta_base()
        ruta_completa = os.path.join(base_path, *args)
        return ruta_completa
    except Exception:
        return os.path.join(os.path.abspath("."), *args)

def get_icono():
    """Obtiene ruta del icono"""
    return obtener_ruta("img", "iconos", "icono_ventana.ico")

def get_fondo():
    """Obtiene ruta del fondo"""
    return obtener_ruta("img", "fondo_ventana_inicio.jpg")

def get_logo():
    """Obtiene ruta del logo"""
    return obtener_ruta("img", "logo_para_tarjeta.png")

def get_base_datos():
    """Obtiene ruta de la base de datos - siempre en Documents para persistencia"""
    try:
        carpeta_documents = Path.home() / "Documents" / "SistemaGestionPedidos" / "data"
        carpeta_documents.mkdir(parents=True, exist_ok=True)
        return str(carpeta_documents / "sistema_gestion.db")
    except Exception:
        return str(Path.home() / "Documents" / "sistema_gestion.db")

def get_ruta_exportaciones():
    """Obtiene ruta para exportaciones"""
    try:
        carpeta_export = Path.home() / "Documents" / "SistemaGestionPedidos" / "EXPORTACIONES"
        carpeta_export.mkdir(parents=True, exist_ok=True)
        return str(carpeta_export)
    except Exception:
        return str(Path.home() / "Documents" / "EXPORTACIONES")