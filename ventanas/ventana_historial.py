import tkinter as tk
from tkinter import ttk, filedialog
from datetime import datetime
from utils.messagebox_personalizado import mostrar_mensaje
from utils.utils_rutas import get_icono
from logicas.logicas_historial import LogicaHistorial
from logicas.logicas_historial_diseño import DiseñoHistorial
import pandas as pd
import os

class VentanaHistorial:
    
    def __init__(self, pedido_id_editar=None):
        self.ventana = tk.Toplevel()
        self.ventana.title("Historial de Pedidos - Negocios González S.R.L")
        self.ventana.geometry("1400x750")
        self.ventana.resizable(True, True)
        
        try:
            self.ventana.iconbitmap(get_icono())
        except:
            pass
        
        self.logica = LogicaHistorial()
        self.diseño = DiseñoHistorial(self.ventana)
        self.pedidos_pagina = 15
        self.pagina_actual = 1
        self.orden_actual = "fecha_desc"
        self.modo_busqueda = False
        self.pedidos_filtrados = []
        self.busqueda_actual = ""
        self.pedido_seleccionado_id = None
        
        self.ventana.bind('<Escape>', lambda e: self.cerrar_ventana())
        self.ventana.protocol("WM_DELETE_WINDOW", self.cerrar_ventana)
        
        self.crear_interfaz()
        self.ventana.after(100, self.centrar_ventana)
        
        if pedido_id_editar:
            self.ventana.after(300, lambda: self.abrir_pedido_para_editar(pedido_id_editar))
        
        self.ventana.after(200, self.cargar_datos)
    
    def centrar_ventana(self):
        self.diseño.centrar_ventana()
    
    def crear_interfaz(self):
        try:
            elementos = self.diseño.crear_interfaz()
            self.tree = elementos['tree']
            self.lbl_paginacion = elementos['lbl_paginacion']
            self.lbl_estado = elementos['lbl_estado']
            self.combo_orden = elementos['combo_orden']
            self.entry_busqueda = elementos['entry_busqueda']
            self.combo_campo_busqueda = elementos['combo_campo_busqueda']
            
            self.configurar_eventos()
            
        except Exception as e:
            mostrar_mensaje("Error", f"Error al crear interfaz: {str(e)}", "error", self.ventana)
            self.ventana.destroy()
    
    def configurar_eventos(self):
        self.diseño.btn_anterior.config(command=self.pagina_anterior)
        self.diseño.btn_siguiente.config(command=self.pagina_siguiente)
        self.diseño.btn_actualizar_lista.config(command=self.actualizar_lista)
        self.diseño.btn_ver_detalles.config(command=self.ver_detalles_pedido)
        self.diseño.btn_eliminar_pedido.config(command=self.eliminar_pedido)
        self.diseño.btn_exportar_excel.config(command=self.exportar_excel)
        self.diseño.btn_editar_pedido.config(command=self.editar_pedido)
        
        self.combo_orden.bind('<<ComboboxSelected>>', self.cambiar_orden)
        self.entry_busqueda.bind('<KeyRelease>', self.buscar_automatica)
        self.tree.bind('<<TreeviewSelect>>', self.on_seleccion)
    
    def cargar_datos(self):
        try:
            for item in self.tree.get_children():
                self.tree.delete(item)
            
            if self.modo_busqueda and self.busqueda_actual:
                campo_busqueda = self.combo_campo_busqueda.get()
                resultados = self.logica.buscar_pedidos(self.busqueda_actual, campo_busqueda)
                self.pedidos_filtrados = resultados
                self.total_pedidos = len(resultados)
                estado_info = f"Búsqueda: '{self.busqueda_actual}' - {self.total_pedidos} resultados"
            else:
                pedidos_lista = self.logica.obtener_pedidos_ordenados(self.orden_actual)
                self.pedidos_filtrados = pedidos_lista
                self.total_pedidos = len(pedidos_lista)
                estado_info = "Modo: Todos los pedidos"
                self.modo_busqueda = False
            
            if self.total_pedidos == 0:
                mensaje_vacio = "No hay pedidos que coincidan con la búsqueda" if self.modo_busqueda else "No hay pedidos registrados"
                self.lbl_paginacion.config(text="Sin resultados")
                self.actualizar_estado(mensaje_vacio)
                return
            
            total_paginas = (self.total_pedidos + self.pedidos_pagina - 1) // self.pedidos_pagina
            if total_paginas == 0:
                total_paginas = 1
            
            if self.pagina_actual > total_paginas:
                self.pagina_actual = total_paginas
            
            inicio = (self.pagina_actual - 1) * self.pedidos_pagina
            fin = inicio + self.pedidos_pagina
            pedidos_pagina = self.pedidos_filtrados[inicio:fin]
            
            for pedido in pedidos_pagina:
                pedido_id = pedido[0]
                cliente = pedido[1]
                telefono = pedido[2]
                fecha_solicitud = pedido[3]
                fecha_entrega = pedido[4] if pedido[4] else "Pendiente"
                metodo_pago = pedido[5]
                total = pedido[6]
                dias_atraso = pedido[9]
                dias_atraso_str = f"{dias_atraso} días" if dias_atraso > 0 else "0 días"
                
                if metodo_pago == "Mitad Efectivo y Mitad Transferencia":
                    metodo_pago = "Mitad/Mitad"
                
                tag = "normal"
                if dias_atraso > 0:
                    tag = "atraso"
                
                self.tree.insert('', 'end', values=(
                    f"#{pedido_id}",
                    cliente,
                    telefono,
                    fecha_solicitud,
                    fecha_entrega,
                    dias_atraso_str,
                    metodo_pago,
                    f"${total:.2f}" if total else "$0.00"
                ), tags=(f"pedido_{pedido_id}", tag))
            
            self.tree.tag_configure('atraso', foreground='red', font=('Arial', 9, 'bold'))
            self.tree.tag_configure('normal', foreground='#000060')
            
            paginacion_text = f"Página {self.pagina_actual}/{total_paginas}"
            if self.modo_busqueda and self.busqueda_actual:
                paginacion_text += " 🔍"
            self.lbl_paginacion.config(text=paginacion_text)
            
            self.actualizar_estadisticas(estado_info)
            
        except Exception as e:
            self.actualizar_estado(f"Error al cargar datos: {str(e)}", error=True)
    
    def on_seleccion(self, event):
        seleccion = self.tree.selection()
        if not seleccion:
            self.diseño.btn_ver_detalles.config(state='disabled')
            self.diseño.btn_eliminar_pedido.config(state='disabled')
            self.diseño.btn_editar_pedido.config(state='disabled')
            self.pedido_seleccionado_id = None
            return
        
        item = seleccion[0]
        tags = self.tree.item(item, 'tags')
        
        if tags:
            try:
                for tag in tags:
                    if tag.startswith('pedido_'):
                        self.pedido_seleccionado_id = int(tag.replace('pedido_', ''))
                        break
                
                if self.pedido_seleccionado_id:
                    self.diseño.btn_ver_detalles.config(state='normal')
                    self.diseño.btn_eliminar_pedido.config(state='normal')
                    self.diseño.btn_editar_pedido.config(state='normal')
                else:
                    self.pedido_seleccionado_id = None
                    self.diseño.btn_ver_detalles.config(state='disabled')
                    self.diseño.btn_eliminar_pedido.config(state='disabled')
                    self.diseño.btn_editar_pedido.config(state='disabled')
                    
            except Exception as e:
                self.pedido_seleccionado_id = None
                self.diseño.btn_ver_detalles.config(state='disabled')
                self.diseño.btn_eliminar_pedido.config(state='disabled')
                self.diseño.btn_editar_pedido.config(state='disabled')
    
    def buscar_automatica(self, event=None):
        try:
            texto_busqueda = self.entry_busqueda.get().strip()
            
            if texto_busqueda:
                self.busqueda_actual = texto_busqueda
                self.modo_busqueda = True
                self.diseño.entry_busqueda.config(fg='blue')
            else:
                self.busqueda_actual = ""
                self.modo_busqueda = False
                self.diseño.entry_busqueda.config(fg='black')
            
            self.pagina_actual = 1
            self.cargar_datos()
                
        except Exception as e:
            pass
    
    def actualizar_estadisticas(self, estado_info=""):
        try:
            if self.modo_busqueda and self.busqueda_actual:
                total_pedidos = len(self.pedidos_filtrados)
                total_monto = sum(pedido[6] for pedido in self.pedidos_filtrados if pedido[6])
                pedidos_atrasados = sum(1 for pedido in self.pedidos_filtrados if pedido[9] > 0)
                
                estadisticas = f"🔍 {estado_info} | Pedidos: {total_pedidos} | Monto: ${total_monto:.2f} | Atrasados: {pedidos_atrasados}"
            else:
                total_pedidos = self.total_pedidos
                total_monto = self.logica.obtener_total_montos()
                pedidos_atrasados = self.logica.obtener_pedidos_atrasados()
                
                estadisticas = f"📊 {estado_info} | Pedidos: {total_pedidos} | Monto total: ${total_monto:.2f} | Atrasados: {pedidos_atrasados}"
            
            self.lbl_estado.config(text=estadisticas, fg='#000060')
            
        except Exception as e:
            pass
    
    def cambiar_orden(self, event):
        orden = self.combo_orden.get()
        
        if orden == "Más reciente (↓)":
            self.orden_actual = "fecha_desc"
        elif orden == "Más antiguo (↑)":
            self.orden_actual = "fecha_asc"
        elif orden == "Mayor monto (↓)":
            self.orden_actual = "monto_desc"
        elif orden == "Menor monto (↑)":
            self.orden_actual = "monto_asc"
        elif orden == "Cliente (A-Z)":
            self.orden_actual = "cliente_asc"
        elif orden == "Cliente (Z-A)":
            self.orden_actual = "cliente_desc"
        elif orden == "Más atrasos (↓)":
            self.orden_actual = "atraso_desc"
        elif orden == "Menos atrasos (↑)":
            self.orden_actual = "atraso_asc"
        
        self.pagina_actual = 1
        self.cargar_datos()
    
    def ver_detalles_pedido(self):
        if not self.pedido_seleccionado_id:
            self.actualizar_estado("Seleccione un pedido para ver detalles", error=True)
            return
        
        try:
            pedido_detalles = self.logica.obtener_pedido_por_id(self.pedido_seleccionado_id)
            if not pedido_detalles:
                self.actualizar_estado("No se pudo obtener información del pedido", error=True)
                return
            
            items_pedido = self.logica.obtener_items_pedido(self.pedido_seleccionado_id)
            self.mostrar_ventana_detalles(pedido_detalles, items_pedido)
            
        except Exception as e:
            self.actualizar_estado(f"Error: {str(e)}", error=True)
            mostrar_mensaje("Error", f"Error al mostrar detalles: {str(e)}", "error", self.ventana)
    
    def mostrar_ventana_detalles(self, pedido_detalles, items_pedido):
        ventana_detalles = tk.Toplevel(self.ventana)
        ventana_detalles.title(f"Detalles del Pedido #{self.pedido_seleccionado_id}")
        ventana_detalles.geometry("900x650")
        ventana_detalles.resizable(True, True)
        ventana_detalles.minsize(800, 600)
        
        try:
            ventana_detalles.iconbitmap(get_icono())
        except:
            pass
        
        ventana_detalles.transient(self.ventana)
        ventana_detalles.grab_set()
        
        main_container = tk.Frame(ventana_detalles, bg='#ECF0F1')
        main_container.pack(fill='both', expand=True, padx=10, pady=10)
        
        canvas = tk.Canvas(main_container, bg='#ECF0F1')
        scrollbar = ttk.Scrollbar(main_container, orient='vertical', command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='#ECF0F1')
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        main_frame = tk.Frame(scrollable_frame, bg='#ECF0F1', padx=20, pady=20)
        main_frame.pack(fill='both', expand=True)
        
        tk.Label(main_frame, text=f"DETALLES DEL PEDIDO #{self.pedido_seleccionado_id}",
                font=("Arial", 14, "bold"), bg='#ECF0F1', fg='#000060').pack(pady=(0, 20))
        
        info_frame = tk.Frame(main_frame, bg='#ECF0F1')
        info_frame.pack(fill='x', pady=(0, 20))
        
        datos_pedido = [
            ("Cliente:", pedido_detalles[1]),
            ("Teléfono:", pedido_detalles[2]),
            ("Fecha Solicitud:", pedido_detalles[3]),
            ("Fecha Entrega:", pedido_detalles[4] if pedido_detalles[4] else "Pendiente"),
            ("Método de Pago:", pedido_detalles[5]),
            ("Total:", f"${pedido_detalles[6]:.2f}")
        ]
        
        for etiqueta, valor in datos_pedido:
            frame = tk.Frame(info_frame, bg='#ECF0F1')
            frame.pack(fill='x', pady=2)
            
            tk.Label(frame, text=etiqueta, font=('Arial', 10, 'bold'), 
                    bg='#ECF0F1', fg='#000060', width=25, anchor='w').pack(side='left')
            tk.Label(frame, text=valor, font=('Arial', 10), 
                    bg='#ECF0F1', fg='#000060', anchor='w').pack(side='left')
        
        if len(pedido_detalles) > 7 and pedido_detalles[7]:
            frame = tk.Frame(info_frame, bg='#ECF0F1')
            frame.pack(fill='x', pady=2)
            
            tk.Label(frame, text="Unidades Transferencia:", font=('Arial', 10, 'bold'), 
                    bg='#ECF0F1', fg='#000060', width=25, anchor='w').pack(side='left')
            tk.Label(frame, text=pedido_detalles[7], font=('Arial', 10), 
                    bg='#ECF0F1', fg='#000060', anchor='w').pack(side='left')
        
        if len(pedido_detalles) > 8 and pedido_detalles[8]:
            tk.Label(info_frame, text="Notas:", font=('Arial', 10, 'bold'), 
                    bg='#ECF0F1', fg='#000060', anchor='w').pack(anchor='w', pady=(10, 0))
            
            notas_frame = tk.Frame(info_frame, bg='#ECF0F1', relief='groove', bd=1)
            notas_frame.pack(fill='x', pady=(5, 0))
            
            tk.Label(notas_frame, text=pedido_detalles[8], font=('Arial', 10), 
                    bg='#ECF0F1', fg='#000060', wraplength=600, justify='left', padx=5, pady=5).pack(fill='x')
        
        tk.Label(main_frame, text="PRODUCTOS DEL PEDIDO",
                font=("Arial", 11, "bold"), bg='#ECF0F1', fg='#000060').pack(pady=(10, 5))
        
        columns = ('Producto', 'Tipo', 'Formato', 'Cantidad', 'Sabor', 'Precio', 'Subtotal')
        tree = ttk.Treeview(main_frame, columns=columns, show='headings', height=8)
        
        anchos = [150, 100, 100, 70, 120, 80, 90]
        for i, col in enumerate(columns):
            tree.heading(col, text=col)
            tree.column(col, width=anchos[i], anchor='center')
        
        tree_scroll_x = ttk.Scrollbar(main_frame, orient='horizontal', command=tree.xview)
        tree.configure(xscrollcommand=tree_scroll_x.set)
        
        tree_scroll_y = ttk.Scrollbar(main_frame, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=tree_scroll_y.set)
        
        tree.pack(side='top', fill='both', expand=True)
        tree_scroll_x.pack(side='bottom', fill='x')
        tree_scroll_y.pack(side='right', fill='y')
        
        total_items = 0
        total_valor = 0
        for item in items_pedido:
            tree.insert('', 'end', values=(
                item[0],
                item[1],
                item[2],
                item[3],
                item[4] if item[4] else "N/A",
                f"${item[5]:.2f}",
                f"${item[6]:.2f}"
            ))
            total_items += item[3]
            total_valor += item[6]
        
        resumen_frame = tk.Frame(main_frame, bg='#ECF0F1')
        resumen_frame.pack(fill='x', pady=(10, 0))
        
        tk.Label(resumen_frame, text=f"Total de productos: {len(items_pedido)} items, {total_items} unidades",
                font=('Arial', 10, 'bold'), bg='#ECF0F1', fg='#000060').pack(side='left')
        
        tk.Label(resumen_frame, text=f"Valor total: ${total_valor:.2f}",
                font=('Arial', 10, 'bold'), bg='#ECF0F1', fg='#006400').pack(side='right')
        
        btn_frame = tk.Frame(main_frame, bg='#ECF0F1')
        btn_frame.pack(fill='x', pady=(20, 0))
        
        btn_cerrar = tk.Button(btn_frame, text="CERRAR",
                             font=('Arial', 10, 'bold'), relief='flat',
                             bg='#ECF0F1', fg='#000060', cursor='hand2',
                             padx=30, pady=8, command=ventana_detalles.destroy)
        btn_cerrar.pack()
        
        def on_enter(e):
            btn_cerrar.config(bg='#D6DBDF')
        def on_leave(e):
            btn_cerrar.config(bg='#ECF0F1')
        btn_cerrar.bind("<Enter>", on_enter)
        btn_cerrar.bind("<Leave>", on_leave)
    
    def eliminar_pedido(self):
        if not self.pedido_seleccionado_id:
            self.actualizar_estado("Seleccione un pedido para eliminar", error=True)
            return
        
        try:
            pedido_detalles = self.logica.obtener_pedido_por_id(self.pedido_seleccionado_id)
            if not pedido_detalles:
                self.actualizar_estado("No se pudo obtener información del pedido", error=True)
                return
            
            cliente_nombre = pedido_detalles[1]
            total = pedido_detalles[6]
            fecha_solicitud = pedido_detalles[3]
            
            respuesta = mostrar_mensaje("ELIMINAR PEDIDO",
                                      f"¿Está seguro de ELIMINAR PERMANENTEMENTE el pedido #{self.pedido_seleccionado_id}?\n\n"
                                      f"Cliente: {cliente_nombre}\n"
                                      f"Fecha: {fecha_solicitud}\n"
                                      f"Total: ${total:.2f}\n\n"
                                      f"Se eliminarán TODOS los productos asociados a este pedido.\n"
                                      f"Esta acción NO se puede deshacer.",
                                      "warning", self.ventana)
            
            if respuesta:
                if self.logica.eliminar_pedido(self.pedido_seleccionado_id):
                    self.actualizar_estado(f"Pedido #{self.pedido_seleccionado_id} eliminado permanentemente", success=True)
                    mostrar_mensaje("Éxito", f"Pedido #{self.pedido_seleccionado_id} eliminado correctamente.\n\n"
                                           f"Cliente: {cliente_nombre}\n"
                                           f"Total eliminado: ${total:.2f}",
                                    "info", self.ventana)
                    
                    self.pedido_seleccionado_id = None
                    self.diseño.btn_ver_detalles.config(state='disabled')
                    self.diseño.btn_eliminar_pedido.config(state='disabled')
                    self.diseño.btn_editar_pedido.config(state='disabled')
                    self.cargar_datos()
                else:
                    self.actualizar_estado("Error al eliminar el pedido", error=True)
                    
        except Exception as e:
            self.actualizar_estado(f"Error: {str(e)}", error=True)
            mostrar_mensaje("Error", f"Error al eliminar pedido: {str(e)}", "error", self.ventana)
    
    def editar_pedido(self):
        if not self.pedido_seleccionado_id:
            self.actualizar_estado("Seleccione un pedido para editar", error=True)
            return
        
        try:
            self.cerrar_ventana()
            
            try:
                from ventana_pedidos import VentanaPedidos
            except ImportError:
                import os
                import sys
                current_dir = os.path.dirname(os.path.abspath(__file__))
                if current_dir not in sys.path:
                    sys.path.insert(0, current_dir)
                from ventana_pedidos import VentanaPedidos
            
            ventana_edicion = VentanaPedidos(self.pedido_seleccionado_id)
            self.actualizar_estado(f"Abriendo pedido #{self.pedido_seleccionado_id} para editar", success=True)
            
        except ImportError as e:
            self.actualizar_estado("Error: No se pudo importar VentanaPedidos", error=True)
            mostrar_mensaje("Error", 
                          f"Error al abrir editor:\n\n"
                          f"Asegúrese de que el archivo 'ventana_pedidos.py' esté en el mismo directorio.\n\n"
                          f"Error: {str(e)}\n"
                          f"Directorio: {os.path.dirname(os.path.abspath(__file__))}",
                          "error", self.ventana)
        except Exception as e:
            self.actualizar_estado(f"Error: {str(e)}", error=True)
            mostrar_mensaje("Error", f"Error al editar pedido: {str(e)}", "error", self.ventana)
    
    def abrir_pedido_para_editar(self, pedido_id):
        self.pedido_seleccionado_id = pedido_id
        self.editar_pedido()
    
    def exportar_excel(self):
        try:
            if self.modo_busqueda and self.busqueda_actual:
                datos = self.pedidos_filtrados
                nombre_archivo = f"pedidos_busqueda_{self.busqueda_actual}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            else:
                datos = self.logica.obtener_pedidos_ordenados("fecha_desc")
                nombre_archivo = f"pedidos_completos_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            if not datos:
                mostrar_mensaje("Exportar", "No hay datos para exportar", "warning", self.ventana)
                return
            
            df_data = []
            for pedido in datos:
                df_data.append({
                    'ID': pedido[0],
                    'Cliente': pedido[1],
                    'Teléfono': pedido[2],
                    'Fecha Solicitud': pedido[3],
                    'Fecha Entrega': pedido[4] if pedido[4] else "Pendiente",
                    'Método de Pago': pedido[5],
                    'Total': pedido[6] if pedido[6] else 0,
                    'Unidades Transferencia': pedido[7] if len(pedido) > 7 and pedido[7] else "N/A",
                    'Notas': pedido[8] if len(pedido) > 8 and pedido[8] else "",
                    'Días Atraso': pedido[9] if len(pedido) > 9 else 0
                })
            
            df = pd.DataFrame(df_data)
            
            ruta_guardar = filedialog.asksaveasfilename(
                defaultextension=".xlsx",
                filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")],
                initialfile=nombre_archivo,
                title="Guardar archivo Excel"
            )
            
            if ruta_guardar:
                df.to_excel(ruta_guardar, index=False)
                self.actualizar_estado(f"Exportado a Excel: {len(datos)} pedidos", success=True)
                mostrar_mensaje("Exportar Excel", 
                              f"Archivo exportado exitosamente:\n{ruta_guardar}\n\n"
                              f"Total de pedidos: {len(datos)}\n"
                              f"Total exportado: ${sum(p['Total'] for p in df_data):.2f}",
                              "info", self.ventana)
                
        except Exception as e:
            self.actualizar_estado(f"Error al exportar: {str(e)}", error=True)
            mostrar_mensaje("Error", f"Error al exportar a Excel: {str(e)}", "error", self.ventana)
    
    def pagina_anterior(self):
        if self.pagina_actual > 1:
            self.pagina_actual -= 1
            self.cargar_datos()
    
    def pagina_siguiente(self):
        total_paginas = (self.total_pedidos + self.pedidos_pagina - 1) // self.pedidos_pagina
        if total_paginas == 0:
            total_paginas = 1
            
        if self.pagina_actual < total_paginas:
            self.pagina_actual += 1
            self.cargar_datos()
    
    def actualizar_lista(self):
        self.busqueda_actual = ""
        self.modo_busqueda = False
        self.diseño.entry_busqueda.delete(0, tk.END)
        self.diseño.entry_busqueda.config(fg='black')
        self.pagina_actual = 1
        self.cargar_datos()
    
    def actualizar_estado(self, mensaje, error=False, success=False, info=False):
        try:
            if error:
                color = 'red'
            elif success:
                color = 'green'
            elif info:
                color = 'blue'
            else:
                color = '#000060'
            
            self.lbl_estado.config(text=mensaje, fg=color)
        except:
            pass
    
    def cerrar_ventana(self):
        try:
            self.ventana.grab_release()
            self.ventana.destroy()
        except:
            pass