import tkinter as tk
from tkinter import ttk
from utils.messagebox_personalizado import mostrar_mensaje
from utils.utils_rutas import get_icono
from logicas.logicas_clientes import LogicaClientes
from logicas.logicas_clientes_diseño import DiseñoClientes

class VentanaClientes:
    """Ventana de consulta de clientes - Negocios González S.R.L"""
    
    def __init__(self):
        self.ventana = tk.Toplevel()
        self.ventana.title("Consulta de Clientes - Negocios González S.R.L")
        self.ventana.geometry("1200x700")
        self.ventana.resizable(True, True)
        
        try:
            self.ventana.iconbitmap(get_icono())
        except:
            pass
        
        self.logica = LogicaClientes()
        self.diseño = DiseñoClientes(self.ventana)
        self.clientes_pagina = 15
        self.pagina_actual = 1
        self.orden_actual = "pedidos_desc"
        self.modo_busqueda = False
        self.clientes_filtrados = []
        self.busqueda_actual = ""
        self.cliente_seleccionado_id = None
        
        # Timer para búsqueda automática
        self.timer_busqueda = None
        
        # Configurar eventos
        self.ventana.bind('<Escape>', lambda e: self.cerrar_ventana())
        self.ventana.protocol("WM_DELETE_WINDOW", self.cerrar_ventana)
        
        # Crear interfaz
        self.crear_interfaz()
        
        # Centrar ventana
        self.ventana.after(100, self.centrar_ventana)
        
        # Cargar datos
        self.ventana.after(200, self.cargar_datos)
    
    def centrar_ventana(self):
        """Centra la ventana"""
        self.diseño.centrar_ventana()
    
    def crear_interfaz(self):
        """Crea la interfaz de la ventana"""
        try:
            elementos = self.diseño.crear_interfaz()
            self.tree = elementos['tree']
            self.lbl_paginacion = elementos['lbl_paginacion']
            self.lbl_estado = elementos['lbl_estado']
            self.combo_orden = elementos['combo_orden']
            self.entry_busqueda = elementos['entry_busqueda']
            self.combo_campo_busqueda = elementos['combo_campo_busqueda']
            self.btn_eliminar = elementos['btn_eliminar']
            
            # Configurar eventos
            self.configurar_eventos()
            
        except Exception as e:
            mostrar_mensaje("Error", f"Error al crear interfaz: {str(e)}", "error", self.ventana)
            self.ventana.destroy()
    
    def configurar_eventos(self):
        """Configura los eventos de los controles"""
        self.diseño.btn_anterior.config(command=self.pagina_anterior)
        self.diseño.btn_siguiente.config(command=self.pagina_siguiente)
        self.diseño.btn_actualizar_lista.config(command=self.actualizar_lista)
        self.btn_eliminar.config(command=self.eliminar_cliente)
        
        # Eventos de teclado
        self.combo_orden.bind('<<ComboboxSelected>>', self.cambiar_orden)
        
        # Configurar eventos para búsqueda automática
        self.entry_busqueda.bind('<KeyRelease>', self.busqueda_automatica)
        self.combo_campo_busqueda.bind('<<ComboboxSelected>>', self.busqueda_automatica)
        
        # Evento clic en tabla
        self.tree.bind('<ButtonRelease-1>', self.seleccionar_cliente)
    
    def busqueda_automatica(self, event=None):
        """Realiza búsqueda automática al escribir o cambiar campo"""
        # Cancelar timer anterior si existe
        if self.timer_busqueda:
            self.ventana.after_cancel(self.timer_busqueda)
        
        # Programar nueva búsqueda después de 300ms (para no buscar con cada tecla)
        self.timer_busqueda = self.ventana.after(300, self.ejecutar_busqueda_automatica)
    
    def ejecutar_busqueda_automatica(self):
        """Ejecuta la búsqueda automática"""
        try:
            texto_busqueda = self.entry_busqueda.get().strip()
            campo_busqueda = self.combo_campo_busqueda.get()
            
            # Si el campo está vacío o solo tiene el placeholder, mostrar todos
            if not texto_busqueda or texto_busqueda == "Buscar por...":
                self.limpiar_busqueda()
                return
            
            # Mapear el campo seleccionado a formato interno
            campo_mapeado = self.mapear_campo_busqueda(campo_busqueda)
            
            # Realizar búsqueda
            resultados = self.logica.buscar_clientes(texto_busqueda, campo_mapeado)
            self.clientes_filtrados = resultados
            self.busqueda_actual = texto_busqueda
            self.modo_busqueda = True
            self.pagina_actual = 1
            
            # Cambiar color del campo para indicar búsqueda activa
            self.entry_busqueda.config(fg='blue')
            
            # Ordenar resultados si hay criterio de orden
            if self.modo_busqueda and self.clientes_filtrados:
                self.ordenar_resultados_busqueda()
            
            # Recargar datos
            self.cargar_datos()
            
            # Actualizar estado
            if resultados:
                self.actualizar_estado(f"🔍 Mostrando {len(resultados)} resultado(s) con '{texto_busqueda}'", success=True)
            else:
                self.actualizar_estado(f"❌ No se encontraron clientes con '{texto_busqueda}'", error=True)
                
        except Exception as e:
            self.actualizar_estado(f"❌ Error en búsqueda: {str(e)}", error=True)
    
    def mapear_campo_busqueda(self, campo_seleccionado):
        """Mapea el campo seleccionado en el combo al formato interno"""
        mapeo = {
            "Todos los campos": "todos",
            "Nombre": "nombre",
            "Teléfono": "telefono",
            "Código": "codigo",
            "Tipo Cliente": "tipo_cliente"
        }
        return mapeo.get(campo_seleccionado, "todos")
    
    def seleccionar_cliente(self, event):
        """Selecciona un cliente al hacer clic en la tabla"""
        item = self.tree.selection()
        if item:
            # Limpiar selección anterior
            for iid in self.tree.get_children():
                self.tree.tag_configure(f"cliente_{iid}", background='white')
            
            # Resaltar nueva selección
            self.tree.tag_configure(f"cliente_{item[0]}", background='#FFF3CD')
            self.cliente_seleccionado_id = self.obtener_id_cliente_seleccionado()
    
    def obtener_id_cliente_seleccionado(self):
        """Obtiene el ID del cliente seleccionado"""
        seleccion = self.tree.selection()
        if not seleccion:
            return None
        
        try:
            # Obtener datos de la fila seleccionada
            item = self.tree.item(seleccion[0])
            cliente_nombre = item['values'][0]  # Nombre está en la primera columna
            
            # Buscar ID en la base de datos
            return self.logica.obtener_id_por_nombre(cliente_nombre)
        except Exception as e:
            print(f"Error al obtener ID del cliente: {e}")
            return None
    
    def eliminar_cliente(self):
        """Elimina el cliente seleccionado"""
        if not self.cliente_seleccionado_id:
            mostrar_mensaje("Advertencia", "Seleccione un cliente de la tabla primero", "warning", self.ventana)
            return
        
        # Obtener información del cliente
        cliente_info = self.logica.obtener_cliente_por_id(self.cliente_seleccionado_id)
        if not cliente_info:
            mostrar_mensaje("Error", "No se pudo obtener información del cliente", "error", self.ventana)
            return
        
        # Mostrar confirmación
        nombre_cliente = cliente_info[1]
        confirmacion = mostrar_mensaje(
            "Confirmar Eliminación",
            f"⚠️ ¿Está seguro de eliminar al cliente?\n\n"
            f"Nombre: {nombre_cliente}\n\n"
            f"Esta acción eliminará:\n"
            f"• El cliente y toda su información\n"
            f"• Todos sus pedidos asociados\n"
            f"• Todo su historial\n\n"
            f"⚠️ Esta acción NO se puede deshacer.",
            "question",
            self.ventana
        )
        
        if not confirmacion:
            # Limpiar selección
            for iid in self.tree.get_children():
                self.tree.tag_configure(f"cliente_{iid}", background='white')
            self.cliente_seleccionado_id = None
            self.actualizar_estado("Eliminación cancelada")
            return
        
        try:
            # Eliminar cliente
            success = self.logica.eliminar_cliente(self.cliente_seleccionado_id)
            
            if success:
                mostrar_mensaje("Éxito", f"Cliente '{nombre_cliente}' eliminado correctamente", "success", self.ventana)
                
                # Recargar datos
                self.actualizar_lista()
                
                # Limpiar selección
                self.cliente_seleccionado_id = None
                
                self.actualizar_estado(f"✅ Cliente '{nombre_cliente}' eliminado correctamente", success=True)
            else:
                mostrar_mensaje("Error", "No se pudo eliminar el cliente", "error", self.ventana)
                
        except Exception as e:
            mostrar_mensaje("Error", f"Error al eliminar cliente: {str(e)}", "error", self.ventana)
    
    def cargar_datos(self):
        """Carga los clientes en la tabla con paginación y ordenamiento"""
        try:
            # Limpiar tabla
            for item in self.tree.get_children():
                self.tree.delete(item)
            
            # Determinar qué lista de clientes usar
            if self.modo_busqueda:
                clientes_lista = self.clientes_filtrados
                self.total_clientes = len(clientes_lista)
                estado_info = f"Búsqueda: '{self.busqueda_actual}' - {self.total_clientes} resultados"
            else:
                # Obtener todos los clientes ordenados
                clientes_lista = self.logica.obtener_clientes_ordenados(self.orden_actual)
                self.total_clientes = len(clientes_lista)
                estado_info = "Modo: Todos los clientes"
            
            if self.total_clientes == 0:
                mensaje_vacio = "No hay clientes que coincidan con la búsqueda" if self.modo_busqueda else "No hay clientes registrados"
                self.lbl_paginacion.config(text="Sin resultados")
                self.actualizar_estado(mensaje_vacio)
                return
            
            # Calcular paginación
            total_paginas = (self.total_clientes + self.clientes_pagina - 1) // self.clientes_pagina
            if total_paginas == 0:
                total_paginas = 1
            
            # Ajustar página actual si es necesario
            if self.pagina_actual > total_paginas:
                self.pagina_actual = total_paginas
            
            # Calcular índices para la página actual
            inicio = (self.pagina_actual - 1) * self.clientes_pagina
            fin = inicio + self.clientes_pagina
            clientes_pagina = clientes_lista[inicio:fin]
            
            # Llenar tabla
            for cliente in clientes_pagina:
                # Formatear tipo de cliente
                tipo_cliente = cliente[2]
                
                # Formatear número de contrato si aplica
                if tipo_cliente == "Contrato" and cliente[3]:
                    tipo_cliente = f"{tipo_cliente} #{cliente[3]}"
                
                # Formatear fechas
                fecha_solicitud = cliente[6] if cliente[6] else "Sin pedidos"
                fecha_entrega = cliente[7] if cliente[7] else "Sin pedidos"
                
                # Formatear total gastado
                total_gastado = f"${cliente[8]:.2f}" if cliente[8] > 0 else "$0.00"
                
                self.tree.insert('', 'end', values=(
                    cliente[1],      # Nombre
                    cliente[4],      # Teléfono
                    cliente[5],      # Código
                    tipo_cliente,    # Tipo cliente
                    cliente[9],      # Cantidad de pedidos
                    fecha_solicitud, # Última solicitud
                    fecha_entrega,   # Última entrega
                    total_gastado    # Total gastado
                ), tags=(f"cliente_{cliente[0]}",))
            
            # Actualizar controles de paginación
            paginacion_text = f"Página {self.pagina_actual}/{total_paginas}"
            if self.modo_busqueda:
                paginacion_text += " 🔍"
            self.lbl_paginacion.config(text=paginacion_text)
            
            # Actualizar estadísticas
            self.actualizar_estadisticas(estado_info)
            
        except Exception as e:
            self.actualizar_estado(f"❌ Error al cargar datos: {str(e)}", error=True)
    
    def limpiar_busqueda(self):
        """Limpia la búsqueda automáticamente al vaciar el campo"""
        self.modo_busqueda = False
        self.clientes_filtrados = []
        self.busqueda_actual = ""
        self.pagina_actual = 1
        self.cliente_seleccionado_id = None
        
        # Restaurar apariencia
        self.entry_busqueda.config(fg='grey')
        
        # Recargar datos
        self.cargar_datos()
        self.actualizar_estado("Modo: Todos los clientes")
    
    def actualizar_estadisticas(self, estado_info=""):
        """Actualiza las estadísticas en la parte inferior"""
        try:
            if self.modo_busqueda:
                total_clientes = len(self.clientes_filtrados)
                total_pedidos = sum(cliente[9] for cliente in self.clientes_filtrados)
                total_monto = sum(cliente[8] for cliente in self.clientes_filtrados)
                
                estadisticas = f"🔍 {estado_info} | Clientes: {total_clientes} | Pedidos: {total_pedidos} | Monto: ${total_monto:.2f}"
            else:
                total_clientes = self.total_clientes
                total_pedidos = self.logica.obtener_total_pedidos()
                total_monto = self.logica.obtener_total_montos()
                
                estadisticas = f"📊 {estado_info} | Clientes: {total_clientes} | Pedidos totales: {total_pedidos} | Monto total: ${total_monto:.2f}"
            
            self.lbl_estado.config(text=estadisticas, fg='#000060')
            
        except Exception as e:
            print(f"Error al actualizar estadísticas: {e}")
    
    def cambiar_orden(self, event):
        """Cambia el criterio de ordenamiento"""
        orden = self.combo_orden.get()
        
        # Mapear texto del combo a código interno
        if orden == "Más pedidos (↓)":
            self.orden_actual = "pedidos_desc"
        elif orden == "Menos pedidos (↑)":
            self.orden_actual = "pedidos_asc"
        elif orden == "Mayor monto (↓)":
            self.orden_actual = "monto_desc"
        elif orden == "Menor monto (↑)":
            self.orden_actual = "monto_asc"
        elif orden == "Nombre (A-Z)":
            self.orden_actual = "nombre_asc"
        elif orden == "Nombre (Z-A)":
            self.orden_actual = "nombre_desc"
        elif orden == "Más reciente":
            self.orden_actual = "fecha_desc"
        elif orden == "Más antiguo":
            self.orden_actual = "fecha_asc"
        
        # Ordenar resultados si está en modo búsqueda
        if self.modo_busqueda:
            self.ordenar_resultados_busqueda()
        
        # Volver a la primera página y recargar
        self.pagina_actual = 1
        self.cargar_datos()
    
    def ordenar_resultados_busqueda(self):
        """Ordena los resultados de búsqueda localmente"""
        if not self.clientes_filtrados:
            return
        
        orden = self.combo_orden.get()
        
        # Ordenar la lista localmente
        if orden == "Más pedidos (↓)":
            self.clientes_filtrados.sort(key=lambda x: x[9], reverse=True)
        elif orden == "Menos pedidos (↑)":
            self.clientes_filtrados.sort(key=lambda x: x[9])
        elif orden == "Mayor monto (↓)":
            self.clientes_filtrados.sort(key=lambda x: x[8], reverse=True)
        elif orden == "Menor monto (↑)":
            self.clientes_filtrados.sort(key=lambda x: x[8])
        elif orden == "Nombre (A-Z)":
            self.clientes_filtrados.sort(key=lambda x: str(x[1]).lower())
        elif orden == "Nombre (Z-A)":
            self.clientes_filtrados.sort(key=lambda x: str(x[1]).lower(), reverse=True)
        elif orden == "Más reciente":
            self.clientes_filtrados.sort(key=lambda x: x[6] if x[6] else "", reverse=True)
        elif orden == "Más antiguo":
            self.clientes_filtrados.sort(key=lambda x: x[6] if x[6] else "")
    
    def pagina_anterior(self):
        """Va a la página anterior"""
        if self.pagina_actual > 1:
            self.pagina_actual -= 1
            self.cargar_datos()
    
    def pagina_siguiente(self):
        """Va a la página siguiente"""
        total_paginas = (self.total_clientes + self.clientes_pagina - 1) // self.clientes_pagina
        if total_paginas == 0:
            total_paginas = 1
            
        if self.pagina_actual < total_paginas:
            self.pagina_actual += 1
            self.cargar_datos()
    
    def actualizar_lista(self):
        """Actualiza la lista completa de clientes"""
        self.limpiar_busqueda()
    
    def actualizar_estado(self, mensaje, error=False, success=False):
        """Actualiza el mensaje de estado"""
        try:
            if error:
                color = 'red'
            elif success:
                color = 'green'
            else:
                color = '#000060'
            
            self.lbl_estado.config(text=mensaje, fg=color)
        except:
            pass
    
    def cerrar_ventana(self):
        """Cierra la ventana de forma segura"""
        try:
            # Cancelar timer si existe
            if self.timer_busqueda:
                self.ventana.after_cancel(self.timer_busqueda)
            
            self.ventana.grab_release()
            self.ventana.destroy()
        except:
            pass