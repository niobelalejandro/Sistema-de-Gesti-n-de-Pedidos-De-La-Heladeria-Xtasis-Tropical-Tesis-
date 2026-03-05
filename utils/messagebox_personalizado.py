import tkinter as tk
from tkinter import messagebox
from utils.utils_rutas import get_icono

def mostrar_mensaje(titulo, mensaje, tipo="info", ventana_padre=None):
    """
    Muestra un messagebox personalizado que se asocia a una ventana específica.
    
    Args:
        titulo (str): Título del mensaje
        mensaje (str): Contenido del mensaje
        tipo (str): "info", "warning", "error", "question"
        ventana_padre: Ventana a la que se asociará el mensaje
    """
    if ventana_padre and ventana_padre.winfo_exists():
        padre = ventana_padre
    else:
        padre = _obtener_ventana_activa()
    
    if tipo.lower() == "info":
        respuesta = messagebox.showinfo(titulo, mensaje, parent=padre)
    elif tipo.lower() == "warning":
        respuesta = messagebox.showwarning(titulo, mensaje, parent=padre)
    elif tipo.lower() == "error":
        respuesta = messagebox.showerror(titulo, mensaje, parent=padre)
    elif tipo.lower() == "question":
        respuesta = messagebox.askyesno(titulo, mensaje, parent=padre)
    else:
        respuesta = messagebox.showinfo(titulo, mensaje, parent=padre)
    
    return respuesta

def _obtener_ventana_activa():
    """Obtiene la ventana activa actualmente"""
    for ventana in tk._default_root.winfo_children():
        if isinstance(ventana, (tk.Tk, tk.Toplevel)):
            if ventana.focus_displayof():
                return ventana
    return tk._default_root