import tkinter as tk
from tkinter import messagebox
from utils.utils_rutas import get_icono
from logicas.logicas_inicio import LogicaInicio
from logicas.logicas_inicio_diseño import LogicaInicioDiseño

class VentanaInicio:
    
    def __init__(self):
        self.logica = LogicaInicio()
        self.diseño = LogicaInicioDiseño()
        
        self.ventana = tk.Tk()
        self._configurar_ventana()
        self.cargar_interfaz()
        self.ventana.mainloop()
    
    def _configurar_ventana(self):
        self.ventana.title("Sistema de Gestión de Pedidos - Inicio")
        self.ventana.geometry("900x500")
        self.ventana.resizable(False, False)
        self.ventana.iconbitmap(get_icono())
        self.ventana.protocol("WM_DELETE_WINDOW", self._on_close)
        self.ventana.configure(bg="#000060")
    
    def _on_close(self):
        respuesta = messagebox.askyesno(
            "Cerrar Sistema", 
            "¿Está seguro de cerrar el sistema?\n\nSe cerrarán todos los módulos abiertos.",
            parent=self.ventana
        )
        
        if respuesta:
            self.logica.cerrar_todas_ventanas()
            self.ventana.destroy()
    
    def cargar_interfaz(self):
        COLOR_BARRAS = "#000060"
        COLOR_TEXTO = "#ECF0F1"
        COLOR_FONDO = "#000060"
        
        self.ventana.configure(bg=COLOR_FONDO)
        
        # Crear barras
        self.diseño.crear_barra_superior(self.ventana, COLOR_BARRAS, COLOR_TEXTO)
        self.diseño.crear_barra_inferior(self.ventana, COLOR_BARRAS, COLOR_TEXTO)
        
        # Crear barra lateral
        barra_lateral = self.diseño.crear_barra_lateral(self.ventana, COLOR_BARRAS, COLOR_TEXTO)
        
        # Crear botones
        botones_info = [
            {"texto": "📋 PEDIDOS", "comando": self._abrir_pedidos},
            {"texto": "📚 HISTORIAL", "comando": self._abrir_historial},
            {"texto": "👨‍💼 CLIENTES", "comando": self._abrir_clientes},
            {"texto": "⚙️ CONFIGURACIÓN", "comando": self._abrir_config}
        ]
        
        self.diseño.crear_botones_modulos(barra_lateral, botones_info, COLOR_BARRAS)
        
        # Crear área principal con imagen
        area = self.diseño.crear_area_principal(self.ventana, COLOR_FONDO)
        self.diseño.cargar_imagen_fondo(area)
    
    def _abrir_pedidos(self):
        self.logica.abrir_modulo_pedidos(self.ventana)
    
    def _abrir_historial(self):
        self.logica.abrir_modulo_historial(self.ventana)
    
    def _abrir_clientes(self):
        self.logica.abrir_modulo_clientes(self.ventana)
    
    def _abrir_config(self):
        self.logica.abrir_modulo_configuracion(self.ventana)