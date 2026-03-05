import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
from utils.utils_rutas import get_logo, get_icono

class LogicaPedidosDiseño:
    """Lógica de diseño para la ventana de pedidos"""
    
    def __init__(self):
        self.imagenes_cache = {}
    
    # ============================================================================
    # FUNCIÓN PARA CENTRAR VENTANA
    # ============================================================================
    
    def centrar_ventana(self, ventana, ancho=1100, alto=800):
        """Centra la ventana en cualquier pantalla"""
        ventana.update_idletasks()
        ancho_pantalla = ventana.winfo_screenwidth()
        alto_pantalla = ventana.winfo_screenheight()
        
        x = (ancho_pantalla - ancho) // 2
        y = (alto_pantalla - alto) // 2
        
        ventana.geometry(f"{ancho}x{alto}+{x}+{y}")
    
    # ============================================================================
    # CONFIGURACIÓN DE VENTANA
    # ============================================================================
    
    def configurar_ventana_centrada(self, ventana, ancho=1100, alto=800):
        """Configura ventana centrada en pantalla"""
        self.centrar_ventana(ventana, ancho, alto)
        ventana.resizable(True, True)
        ventana.minsize(900, 600)
    
    def crear_barra_inferior_con_logo(self, ventana_padre, color_barra, color_texto):
        """Crea barra inferior con logo"""
        barra_inferior = tk.Frame(ventana_padre, bg=color_barra, height=40)
        barra_inferior.pack(side='bottom', fill='x')
        barra_inferior.pack_propagate(False)
        
        contenedor_inferior = tk.Frame(barra_inferior, bg=color_barra)
        contenedor_inferior.pack(fill='both', expand=True)
        
        logo_tk = self.redimensionar_logo_pequeno(color_barra)
        if logo_tk:
            label_logo = tk.Label(contenedor_inferior, image=logo_tk, bg=color_barra)
            label_logo.image = logo_tk
            label_logo.pack(side='left', padx=10, pady=5)
        
        tk.Label(contenedor_inferior, 
                text="Sistema desarrollado por Niobel Alejandro - 2024",
                font=("Arial", 9), fg=color_texto, bg=color_barra
        ).pack(side='right', pady=5, padx=20)
        
        return barra_inferior
    
    def crear_area_principal(self, ventana_padre, color_fondo):
        """Crea área principal"""
        area_principal = tk.Frame(ventana_padre, bg=color_fondo)
        area_principal.pack(side='top', fill='both', expand=True, padx=50, pady=(0, 40))
        return area_principal
    
    # ============================================================================
    # COMPONENTES MEJORADOS CON EFECTOS HOVER
    # ============================================================================
    
    def crear_notebook_estilizado(self, parent):
        """Crea notebook con pestañas más grandes"""
        notebook = ttk.Notebook(parent)
        return notebook
    
    def crear_frame_formulario(self, parent, titulo=None):
        """Crea frame para formularios"""
        frame = tk.Frame(parent, bg='#ECF0F1')
        
        if titulo:
            titulo_frame = tk.Label(frame, text=titulo, font=('Arial', 12, 'bold'),
                                  bg='#ECF0F1', fg='#000060')
            titulo_frame.pack(anchor='w', pady=(10, 5))
        
        return frame
    
    def crear_campo_formulario(self, parent, etiqueta, ancho=35, tipo='entry', valores=None, placeholder=None):
        """Crea campo de formulario con tamaño aumentado"""
        frame_campo = tk.Frame(parent, bg='#ECF0F1')
        frame_campo.pack(fill='x', pady=10, padx=15)
        
        # Etiqueta más grande
        lbl = tk.Label(frame_campo, text=etiqueta, font=('Arial', 11, 'bold'), 
                      bg='#ECF0F1', fg='#000060', width=25, anchor='w')
        lbl.pack(side='left')
        
        if tipo == 'entry':
            widget = tk.Entry(frame_campo, width=ancho, font=('Arial', 11))
            widget.pack(side='left', padx=(15, 0))
            
        elif tipo == 'combobox':
            widget = ttk.Combobox(frame_campo, width=ancho-2, values=valores or [], 
                                 state='readonly', font=('Arial', 11))
            widget.pack(side='left', padx=(15, 0))
        
        return widget
    
    def crear_campo_formulario_pequeno(self, parent, etiqueta, ancho=20, tipo='entry', valores=None):
        """Crea campo de formulario pequeño para direccion y notas"""
        frame_campo = tk.Frame(parent, bg='#ECF0F1')
        frame_campo.pack(fill='x', pady=5, padx=15)
        
        lbl = tk.Label(frame_campo, text=etiqueta, font=('Arial', 11, 'bold'), 
                      bg='#ECF0F1', fg='#000060', width=25, anchor='w')
        lbl.pack(side='left')
        
        if tipo == 'entry':
            widget = tk.Entry(frame_campo, width=ancho, font=('Arial', 11))
            widget.pack(side='left', padx=(15, 0))
            
        elif tipo == 'text':
            widget = tk.Text(frame_campo, height=2, width=ancho, font=('Arial', 10))
            widget.pack(side='left', padx=(15, 0))
        
        return widget
    
    def crear_boton_simple(self, parent, texto, comando, icono=None):
        """Crea botón con efecto hover"""
        boton = tk.Button(parent, text=texto, command=comando,
                         font=('Arial', 11), relief='flat', bg='#ECF0F1',
                         cursor='hand2', padx=15, pady=8)
        
        # Efecto hover
        def on_enter(e):
            boton.config(bg='#D6DBDF')
        
        def on_leave(e):
            boton.config(bg='#ECF0F1')
        
        boton.bind("<Enter>", on_enter)
        boton.bind("<Leave>", on_leave)
        
        return boton
    
    def crear_boton_pequeno(self, parent, texto, comando):
        """Crea botón pequeño para items"""
        boton = tk.Button(parent, text=texto, command=comando,
                         font=('Arial', 10), relief='flat', bg='#ECF0F1',
                         cursor='hand2', padx=10, pady=5)
        
        # Efecto hover
        def on_enter(e):
            boton.config(bg='#D6DBDF')
        
        def on_leave(e):
            boton.config(bg='#ECF0F1')
        
        boton.bind("<Enter>", on_enter)
        boton.bind("<Leave>", on_leave)
        
        return boton
    
    def crear_tabla_items_mejorada(self, parent):
        """Crea tabla más grande para items del pedido - AJUSTADA"""
        frame_tabla = tk.Frame(parent, bg='#ECF0F1')
        
        columns = ('Producto', 'Tipo', 'Formato', 'Cantidad', 'Sabor', 'Subtotal')
        tree = ttk.Treeview(frame_tabla, columns=columns, show='headings', height=10)
        
        # ANCHOS AJUSTADOS para que se vean todos los títulos
        anchos = [120, 100, 100, 80, 120, 90]
        for i, col in enumerate(columns):
            tree.heading(col, text=col)
            tree.column(col, width=anchos[i], anchor='center')
        
        v_scroll = ttk.Scrollbar(frame_tabla, orient='vertical', command=tree.yview)
        h_scroll = ttk.Scrollbar(frame_tabla, orient='horizontal', command=tree.xview)
        tree.configure(yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)
        
        tree.grid(row=0, column=0, sticky='nsew')
        v_scroll.grid(row=0, column=1, sticky='ns')
        h_scroll.grid(row=1, column=0, sticky='ew')
        
        frame_tabla.grid_rowconfigure(0, weight=1)
        frame_tabla.grid_columnconfigure(0, weight=1)
        
        return tree, frame_tabla
    
    def crear_layout_formulario_lateral(self, parent):
        """Crea layout lateral para formulario de productos"""
        frame_principal = tk.Frame(parent, bg='#ECF0F1')
        
        frame_formulario = tk.Frame(frame_principal, bg='#ECF0F1')
        frame_formulario.pack(side='left', fill='y', padx=(0, 10))
        
        frame_tabla = tk.Frame(frame_principal, bg='#ECF0F1')
        frame_tabla.pack(side='right', fill='both', expand=True)
        
        return frame_principal, frame_formulario, frame_tabla
    
    def crear_layout_horizontal(self, parent):
        """Crea layout horizontal para campos pequeños"""
        frame_horizontal = tk.Frame(parent, bg='#ECF0F1')
        return frame_horizontal
    
    def crear_etiqueta_total(self, parent, texto, color='#000060'):
        """Crea etiqueta para totales con estilo mejorado"""
        label = tk.Label(parent, text=texto, font=('Arial', 13, 'bold'), 
                        bg='#ECF0F1', fg=color)
        return label
    
    def redimensionar_logo_pequeno(self, color_fondo="#000060"):
        """Redimensiona logo para barra inferior"""
        try:
            ruta_logo = get_logo()
            ANCHO_DESEADO = 120
            ALTO_DESEADO = 30
            
            imagen = Image.open(ruta_logo)
            imagen_redimensionada = imagen.resize((ANCHO_DESEADO, ALTO_DESEADO), Image.Resampling.LANCZOS)
            imagen_tk = ImageTk.PhotoImage(imagen_redimensionada)
            
            self.imagenes_cache['logo_pequeno'] = imagen_tk
            return imagen_tk
            
        except Exception as e:
            print(f"Error al cargar logo: {e}")
            return None
    
    # ============================================================================
    # COMPONENTES ESPECÍFICOS PARA MÉTODO DE PAGO
    # ============================================================================
    
    def crear_frame_metodo_pago_completo(self, parent, tipo='normal'):
        """
        Crea frame completo para método de pago con campo de unidades por transferencia
        Args:
            parent: Frame padre
            tipo: 'normal' para pestaña 2, 'completo' para pestaña 3
        """
        frame_pago = self.crear_frame_formulario(parent, "Método de Pago")
        
        # Método de pago principal
        metodo_frame = tk.Frame(frame_pago, bg='#ECF0F1')
        metodo_frame.pack(fill='x', pady=8, padx=10)
        
        tk.Label(metodo_frame, text="Método de Pago:", font=('Arial', 11, 'bold'), 
                bg='#ECF0F1', fg='#000060').pack(side='left')
        
        combo_metodo = ttk.Combobox(
            metodo_frame, 
            values=['Efectivo', 'Transferencia', 'Mitad Efectivo y Mitad Transferencia'],
            state='readonly',
            width=35 if tipo == 'normal' else 40,
            font=('Arial', 11)
        )
        combo_metodo.pack(side='left', padx=15)
        
        # Frame para unidades de transferencia (INICIALMENTE OCULTO)
        frame_transferencia = tk.Frame(frame_pago, bg='#ECF0F1')
        
        # Crear campo de unidades de transferencia
        lbl_transferencia = tk.Label(frame_transferencia, text="Unidades por Transferencia:", 
                                    font=('Arial', 11, 'bold'), bg='#ECF0F1', fg='#000060')
        lbl_transferencia.pack(side='left', padx=(0, 10))
        
        entry_transferencia = tk.Entry(frame_transferencia, width=20, font=('Arial', 11))
        entry_transferencia.pack(side='left')
        
        return frame_pago, combo_metodo, frame_transferencia, entry_transferencia
    
    def crear_botones_navegacion(self, parent):
        """Crea botones de navegación estandarizados"""
        nav_frame = tk.Frame(parent, bg='#ECF0F1')
        nav_frame.pack(fill='x', padx=20, pady=15)
        
        btn_atras = self.crear_boton_simple(nav_frame, "⬅️ Atrás", None)
        btn_siguiente = self.crear_boton_simple(nav_frame, "➡️ Siguiente", None)
        
        return nav_frame, btn_atras, btn_siguiente
    
    # ============================================================================
    # NUEVOS MÉTODOS ESPECÍFICOS PARA MÉTODO DE PAGO EN PESTAÑA 1
    # ============================================================================
    
    def crear_frame_precios_tabla(self, parent):
        """Crea frame para mostrar precios debajo de la tabla"""
        precios_frame = tk.Frame(parent, bg='#ECF0F1')
        
        # Precio unitario
        lbl_precio = tk.Label(precios_frame, text="Precio Unitario: $0.00", 
                            font=('Arial', 11, 'bold'), bg='#ECF0F1', fg='#000060')
        lbl_precio.pack(anchor='w', pady=2)
        
        # Subtotal del item actual
        lbl_subtotal_item = tk.Label(precios_frame, text="Subtotal Item: $0.00", 
                                   font=('Arial', 11, 'bold'), bg='#ECF0F1', fg='#006400')
        lbl_subtotal_item.pack(anchor='w', pady=2)
        
        # Total del pedido
        lbl_total_pedido = tk.Label(precios_frame, text="Total Pedido: $0.00", 
                                  font=('Arial', 12, 'bold'), bg='#ECF0F1', fg='#FF0000')
        lbl_total_pedido.pack(anchor='w', pady=5)
        
        return precios_frame, lbl_precio, lbl_subtotal_item, lbl_total_pedido