# VENTANA_CONFIGURACION.py
import tkinter as tk
from tkinter import messagebox
from utils.utils_rutas import get_icono
from logicas.logicas_configuracion import LogicaConfiguracion
from logicas.logicas_config_diseño import DiseñoConfiguracion
from utils.messagebox_personalizado import mostrar_mensaje  # Importar el messagebox personalizado

class VentanaConfiguracion:
    """Ventana de configuración de productos - Eliminación permanente"""
    
    def __init__(self):
        self.ventana = tk.Toplevel()
        self.ventana.title("Configuración de Productos - Negocios González S.R.L")
        self.ventana.geometry("1000x650")
        self.ventana.resizable(True, True)
        
        try:
            self.ventana.iconbitmap(get_icono())
        except:
            pass
        
        self.logica = LogicaConfiguracion()
        self.diseño = DiseñoConfiguracion(self.ventana)
        self.productos_pagina = 15
        self.pagina_actual = 1
        
        # Configurar tecla Escape para cerrar
        self.ventana.bind('<Escape>', lambda e: self.cerrar_ventana())
        self.ventana.protocol("WM_DELETE_WINDOW", self.cerrar_ventana)
        
        # Crear interfaz
        self.crear_interfaz()
        
        # Centrar ventana después de crear la interfaz
        self.ventana.after(100, self.centrar_ventana)
        
        # Cargar datos
        self.ventana.after(200, self.cargar_datos)
    
    def centrar_ventana(self):
        """Centra la ventana usando el método del diseño"""
        self.diseño.centrar_ventana()
    
    def crear_interfaz(self):
        """Crea la interfaz de la ventana"""
        try:
            elementos = self.diseño.crear_interfaz()
            self.tree = elementos['tree']
            self.lbl_paginacion = elementos['lbl_paginacion']
            self.lbl_estado = elementos['lbl_estado']
            
            # Configurar eventos
            self.configurar_eventos()
            
        except Exception as e:
            # Usar messagebox personalizado
            mostrar_mensaje("Error", f"Error al crear interfaz: {str(e)}", "error", self.ventana)
            self.ventana.destroy()
    
    def configurar_eventos(self):
        """Configura los eventos de los botones"""
        self.diseño.btn_agregar.config(command=self.agregar_producto)
        self.diseño.btn_actualizar.config(command=self.actualizar_producto)
        self.diseño.btn_limpiar.config(command=self.limpiar_formulario)
        self.diseño.btn_anterior.config(command=self.pagina_anterior)
        self.diseño.btn_siguiente.config(command=self.pagina_siguiente)
        self.diseño.btn_eliminar.config(command=self.eliminar_producto)
        self.diseño.btn_actualizar_lista.config(command=self.cargar_datos)
        
        # Ocultar botón de reactivar ya que eliminamos permanentemente
        self.diseño.btn_reactivar.pack_forget()
        
        # Vincular selección en la tabla
        self.tree.bind('<<TreeviewSelect>>', self.on_seleccion)
    
    def cargar_datos(self):
        """Carga los productos en la tabla con paginación"""
        try:
            # Limpiar tabla
            for item in self.tree.get_children():
                self.tree.delete(item)
            
            # Obtener todos los productos
            productos = self.logica.obtener_todos_productos()
            self.total_productos = len(productos)
            
            if self.total_productos == 0:
                self.lbl_paginacion.config(text="Sin productos")
                self.actualizar_estado("No hay productos registrados")
                return
            
            # Calcular paginación
            total_paginas = (self.total_productos + self.productos_pagina - 1) // self.productos_pagina
            if total_paginas == 0:
                total_paginas = 1
            
            # Ajustar página actual si es necesario
            if self.pagina_actual > total_paginas:
                self.pagina_actual = total_paginas
            
            # Calcular índices para la página actual
            inicio = (self.pagina_actual - 1) * self.productos_pagina
            fin = inicio + self.productos_pagina
            productos_pagina = productos[inicio:fin]
            
            # Llenar tabla (ahora sin columna de estado)
            for producto in productos_pagina:
                self.tree.insert('', 'end', values=(
                    producto[1],  # Nombre
                    producto[2],  # Tipo
                    producto[3],  # Formato
                    f"${producto[4]:.2f}",  # Precio
                ), tags=(f"producto_{producto[0]}",))
            
            # Actualizar controles de paginación
            self.lbl_paginacion.config(text=f"Página {self.pagina_actual}/{total_paginas}")
            
            self.actualizar_estado(f"✅ {self.total_productos} productos totales")
            
        except Exception as e:
            self.actualizar_estado(f"❌ Error al cargar datos: {str(e)}", error=True)
    
    def pagina_anterior(self):
        """Va a la página anterior"""
        if self.pagina_actual > 1:
            self.pagina_actual -= 1
            self.cargar_datos()
    
    def pagina_siguiente(self):
        """Va a la página siguiente"""
        total_paginas = (self.total_productos + self.productos_pagina - 1) // self.productos_pagina
        if total_paginas == 0:
            total_paginas = 1
            
        if self.pagina_actual < total_paginas:
            self.pagina_actual += 1
            self.cargar_datos()
    
    def on_seleccion(self, event):
        """Maneja la selección en la tabla"""
        seleccion = self.tree.selection()
        if not seleccion:
            return
        
        item = seleccion[0]
        valores = self.tree.item(item, 'values')
        tags = self.tree.item(item, 'tags')
        
        # Obtener ID del tag
        if tags:
            try:
                tag_id = tags[0].replace('producto_', '')
                self.diseño.producto_id = int(tag_id)
            except:
                self.diseño.producto_id = None
        
        # Cargar en formulario
        if len(valores) >= 3:
            self.diseño.establecer_valores_formulario({
                'nombre': valores[0],  # Nombre
                'tipo': valores[1],    # Tipo
                'formato': valores[2], # Formato
                'precio': valores[3].replace('$', '') if len(valores) > 3 else ''  # Precio
            })
            
            self.actualizar_estado(f"📝 Editando: {valores[0]}")
    
    def agregar_producto(self):
        """Agrega un nuevo producto"""
        try:
            valores = self.diseño.obtener_valores_formulario()
            nombre = valores['nombre']
            tipo = valores['tipo']
            formato = valores['formato']
            precio_str = valores['precio']
            
            if not all([nombre, tipo, formato, precio_str]):
                self.actualizar_estado("❌ Complete todos los campos", error=True)
                return
            
            try:
                precio = float(precio_str)
                if precio <= 0:
                    self.actualizar_estado("❌ Precio debe ser mayor a 0", error=True)
                    return
            except ValueError:
                self.actualizar_estado("❌ Precio debe ser un número válido", error=True)
                return
            
            # Verificar si ya existe
            if self.logica.verificar_producto_existe(nombre, tipo, formato):
                respuesta = mostrar_mensaje("Producto Existente", 
                                           f"El producto '{nombre}' con tipo '{tipo}' y formato '{formato}' ya existe.\n¿Desea actualizar el precio?", 
                                           "question", self.ventana)
                if respuesta:
                    # Buscar el ID del producto existente
                    productos = self.logica.obtener_todos_productos()
                    for prod in productos:
                        if prod[1] == nombre and prod[2] == tipo and prod[3] == formato:
                            if self.logica.actualizar_producto(prod[0], nombre, tipo, formato, precio):
                                self.actualizar_estado("✅ Precio actualizado exitosamente")
                                mostrar_mensaje("Éxito", "Precio actualizado correctamente", "info", self.ventana)
                                self.limpiar_formulario()
                                self.cargar_datos()
                            else:
                                self.actualizar_estado("❌ Error al actualizar precio", error=True)
                            return
                
                self.actualizar_estado("❌ Producto no agregado", error=True)
                return
            
            # Insertar producto nuevo
            if self.logica.insertar_producto(nombre, tipo, formato, precio):
                self.actualizar_estado("✅ Producto agregado exitosamente")
                mostrar_mensaje("Éxito", "Producto agregado correctamente", "info", self.ventana)
                self.limpiar_formulario()
                self.cargar_datos()
            else:
                self.actualizar_estado("❌ Error al agregar producto", error=True)
                
        except Exception as e:
            self.actualizar_estado(f"❌ Error: {str(e)}", error=True)
            mostrar_mensaje("Error", f"Error al agregar producto: {str(e)}", "error", self.ventana)
    
    def actualizar_producto(self):
        """Actualiza un producto existente"""
        try:
            if not hasattr(self.diseño, 'producto_id') or self.diseño.producto_id is None:
                self.actualizar_estado("❌ Seleccione un producto para editar", error=True)
                return
            
            valores = self.diseño.obtener_valores_formulario()
            nombre = valores['nombre']
            tipo = valores['tipo']
            formato = valores['formato']
            precio_str = valores['precio']
            
            if not all([nombre, tipo, formato, precio_str]):
                self.actualizar_estado("❌ Complete todos los campos", error=True)
                return
            
            try:
                precio = float(precio_str)
                if precio <= 0:
                    self.actualizar_estado("❌ Precio debe ser mayor a 0", error=True)
                    return
            except ValueError:
                self.actualizar_estado("❌ Precio debe ser un número válido", error=True)
                return
            
            # Actualizar producto
            if self.logica.actualizar_producto(self.diseño.producto_id, nombre, tipo, formato, precio):
                self.actualizar_estado("✅ Producto actualizado exitosamente")
                mostrar_mensaje("Éxito", "Producto actualizado correctamente", "info", self.ventana)
                self.limpiar_formulario()
                self.cargar_datos()
            else:
                self.actualizar_estado("❌ Error al actualizar producto", error=True)
                
        except Exception as e:
            self.actualizar_estado(f"❌ Error: {str(e)}", error=True)
            mostrar_mensaje("Error", f"Error al actualizar producto: {str(e)}", "error", self.ventana)
    
    def eliminar_producto(self):
        """Elimina un producto PERMANENTEMENTE de la base de datos"""
        seleccion = self.tree.selection()
        if not seleccion:
            self.actualizar_estado("❌ Seleccione un producto para eliminar", error=True)
            return
        
        item = seleccion[0]
        valores = self.tree.item(item, 'values')
        tags = self.tree.item(item, 'tags')
        
        if tags and len(valores) > 0:
            try:
                producto_id = int(tags[0].replace('producto_', ''))
                nombre = valores[0]
                
                if mostrar_mensaje("Confirmar Eliminación PERMANENTE", 
                                 f"¿Está seguro de ELIMINAR PERMANENTEMENTE el producto:\n{nombre}?\n\n⚠️ Esta acción NO se puede deshacer.", 
                                 "question", self.ventana):
                    if self.logica.eliminar_producto(producto_id):
                        self.actualizar_estado("✅ Producto eliminado permanentemente")
                        mostrar_mensaje("Éxito", "Producto eliminado permanentemente", "info", self.ventana)
                        self.limpiar_formulario()
                        self.cargar_datos()
                    else:
                        self.actualizar_estado("❌ Error al eliminar producto", error=True)
                        
            except Exception as e:
                self.actualizar_estado(f"❌ Error: {str(e)}", error=True)
                mostrar_mensaje("Error", f"Error al eliminar producto: {str(e)}", "error", self.ventana)
    
    def limpiar_formulario(self):
        """Limpia el formulario"""
        try:
            self.diseño.limpiar_formulario()
            
            # Deseleccionar en tabla
            for item in self.tree.selection():
                self.tree.selection_remove(item)
            
            self.actualizar_estado("Formulario limpiado - Listo para usar")
            
        except Exception as e:
            print(f"Error al limpiar formulario: {e}")
    
    def actualizar_estado(self, mensaje, error=False):
        """Actualiza el mensaje de estado"""
        try:
            color = 'red' if error else 'green'
            self.lbl_estado.config(text=mensaje, fg=color)
        except:
            pass
    
    def cerrar_ventana(self):
        """Cierra la ventana de forma segura"""
        try:
            self.ventana.grab_release()
            self.ventana.destroy()
        except:
            pass