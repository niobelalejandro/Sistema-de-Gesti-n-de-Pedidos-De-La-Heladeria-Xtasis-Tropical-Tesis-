import sys
import tkinter as tk
import importlib.util
import os
from utils.utils_rutas import get_icono
from utils.messagebox_personalizado import mostrar_mensaje

class LogicaInicio:
    def __init__(self):
        self.ventanas_abiertas = {}
    
    def abrir_modulo_pedidos(self, ventana_principal):
        """Pregunta antes de abrir módulo de pedidos"""
        respuesta = mostrar_mensaje(
            "Abrir Módulo",
            "¿Desea abrir el módulo de PEDIDOS?",
            "question",
            ventana_principal
        )
        if respuesta:
            self._ejecutar_modulo(ventana_principal, "PEDIDOS", "pedidos")
    
    def abrir_modulo_historial(self, ventana_principal):
        """Pregunta antes de abrir módulo de historial"""
        respuesta = mostrar_mensaje(
            "Abrir Módulo",
            "¿Desea abrir el módulo de HISTORIAL?",
            "question",
            ventana_principal
        )
        if respuesta:
            self._ejecutar_modulo(ventana_principal, "HISTORIAL", "historial")
    
    def abrir_modulo_clientes(self, ventana_principal):
        """Pregunta antes de abrir módulo de clientes"""
        respuesta = mostrar_mensaje(
            "Abrir Módulo",
            "¿Desea abrir el módulo de CLIENTES?",
            "question",
            ventana_principal
        )
        if respuesta:
            self._ejecutar_modulo(ventana_principal, "CLIENTES", "clientes")
    
    def abrir_modulo_configuracion(self, ventana_principal):
        """Pregunta antes de abrir módulo de configuración"""
        respuesta = mostrar_mensaje(
            "Abrir Módulo",
            "¿Desea abrir el módulo de CONFIGURACIÓN?",
            "question",
            ventana_principal
        )
        if respuesta:
            self._ejecutar_modulo(ventana_principal, "CONFIGURACIÓN", "configuracion")
    
    def _ejecutar_modulo(self, ventana_principal, nombre_modulo, modulo):
        """Importa y abre el módulo"""
        ventana_principal.after(100, lambda: self._importar_y_abrir_ventana(modulo))
    
    def _importar_y_abrir_ventana(self, nombre_modulo):
        """Importa y abre módulos"""
        try:
            nombre_archivo = f"ventana_{nombre_modulo}"
            
            mapeo_clases = {
                'clientes': 'VentanaClientes',
                'pedidos': 'VentanaPedidos',
                'historial': 'VentanaHistorial',
                'configuracion': 'VentanaConfiguracion'
            }
            
            nombre_clase = mapeo_clases.get(nombre_modulo)
            if not nombre_clase:
                self._mostrar_error("No se definió clase para módulo", nombre_modulo)
                return
            
            base_dir = sys._MEIPASS if getattr(sys, 'frozen', False) else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            ruta_ventana = os.path.join(base_dir, 'ventanas', f'{nombre_archivo}.py')
            
            if not os.path.exists(ruta_ventana):
                self._mostrar_error("No se encontró el módulo", nombre_archivo)
                return
            
            if self._ventana_ya_abierta(nombre_modulo):
                return
            
            spec = importlib.util.spec_from_file_location(nombre_archivo, ruta_ventana)
            modulo_importado = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(modulo_importado)
            
            clase_ventana = getattr(modulo_importado, nombre_clase)
            ventana_instancia = clase_ventana()
            
            self.ventanas_abiertas[nombre_modulo] = ventana_instancia
            
            def cerrar_ventana_modulo():
                if nombre_modulo in self.ventanas_abiertas:
                    del self.ventanas_abiertas[nombre_modulo]
                ventana_instancia.ventana.destroy()
            
            ventana_instancia.ventana.protocol("WM_DELETE_WINDOW", cerrar_ventana_modulo)
                
        except AttributeError:
            self._mostrar_error("No se encontró la clase", nombre_clase)
        except Exception as e:
            self._mostrar_error("Error al abrir módulo", f"{nombre_modulo}: {str(e)}")
    
    def _ventana_ya_abierta(self, nombre_modulo):
        if nombre_modulo in self.ventanas_abiertas:
            try:
                ventana = self.ventanas_abiertas[nombre_modulo]
                if ventana.ventana.winfo_exists():
                    ventana.ventana.lift()
                    ventana.ventana.focus_force()
                    return True
            except:
                pass
        return False
    
    def cerrar_todas_ventanas(self):
        for nombre_modulo, ventana_instancia in list(self.ventanas_abiertas.items()):
            try:
                if hasattr(ventana_instancia, 'ventana') and ventana_instancia.ventana.winfo_exists():
                    ventana_instancia.ventana.destroy()
            except:
                pass
        self.ventanas_abiertas.clear()
    
    def _mostrar_error(self, titulo, mensaje):
        """Usa messagebox personalizado"""
        mostrar_mensaje(titulo, mensaje, "error")