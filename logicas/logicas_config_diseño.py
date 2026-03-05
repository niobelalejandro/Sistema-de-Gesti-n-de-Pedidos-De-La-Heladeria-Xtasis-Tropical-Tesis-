import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
from utils.utils_rutas import get_logo

class DiseñoConfiguracion:
    """Clase para el diseño de la ventana de configuración - Botones estilo pedidos"""
    
    def __init__(self, ventana):
        self.ventana = ventana
        self.producto_id = None
        self.imagenes_cache = {}
    
    def centrar_ventana(self, ancho=1000, alto=650):
        """Centra la ventana en la pantalla"""
        self.ventana.update_idletasks()
        ancho_pantalla = self.ventana.winfo_screenwidth()
        alto_pantalla = self.ventana.winfo_screenheight()
        
        x = (ancho_pantalla - ancho) // 2
        y = (alto_pantalla - alto) // 2
        
        self.ventana.geometry(f"{ancho}x{alto}+{x}+{y}")
    
    def crear_interfaz(self):
        """Crea la interfaz de la ventana con botones estilo pedidos"""
        # Frame principal
        main_frame = tk.Frame(self.ventana, bg='#ECF0F1')
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Título principal
        titulo = tk.Label(main_frame, text="⚙️ CONFIGURACIÓN DE PRODUCTOS", 
                         font=("Arial", 16, "bold"), bg='#ECF0F1', fg='#000060')
        titulo.pack(pady=10)
        
        # Subtítulo
        subtitulo = tk.Label(main_frame, text="Gestión de Productos y Precios", 
                           font=("Arial", 12), bg='#ECF0F1', fg='#000060')
        subtitulo.pack(pady=(0, 15))
        
        # Frame para contenido dividido
        content_frame = tk.Frame(main_frame, bg='#ECF0F1')
        content_frame.pack(fill='both', expand=True)
        
        # ================= FORMULARIO IZQUIERDO =================
        form_container = tk.Frame(content_frame, bg='#ECF0F1')
        form_container.pack(side='left', fill='y', padx=(0, 10))
        
        form_frame = tk.Frame(form_container, bg='#ECF0F1', relief='groove', bd=2, padx=10, pady=10)
        form_frame.pack(fill='both', expand=True)
        
        tk.Label(form_frame, text="AGREGAR/EDITAR PRODUCTO", 
                font=("Arial", 12, "bold"), bg='#ECF0F1', fg='#000060').pack(pady=(0, 15))
        
        # Campos del formulario
        self.crear_campos_formulario_estilo_pedidos(form_frame)
        
        # Botones del formulario (ESTILO PEDIDOS - fondo gris claro)
        self.crear_botones_estilo_pedidos(form_frame)
        
        # Mensaje de estado
        self.lbl_estado = tk.Label(form_frame, text="Listo para usar", font=("Arial", 9), 
                                  bg='#ECF0F1', fg='green')
        self.lbl_estado.pack(pady=10)
        
        # ================= LOGO EN LA PARTE INFERIOR DEL FORMULARIO =================
        self.agregar_logo_al_formulario(form_frame)
        
        # ================= TABLA DERECHA =================
        table_container = tk.Frame(content_frame, bg='#ECF0F1')
        table_container.pack(side='right', fill='both', expand=True)
        
        table_frame = tk.Frame(table_container, bg='#ECF0F1', relief='groove', bd=2, padx=10, pady=10)
        table_frame.pack(fill='both', expand=True)
        
        # Cabecera de tabla
        self.crear_cabecera_tabla_estilo_pedidos(table_frame)
        
        # Crear tabla
        self.crear_tabla_productos_estilo_pedidos(table_frame)
        
        # Botones de acción para la tabla (ESTILO PEDIDOS - fondo gris claro)
        self.crear_botones_tabla_estilo_pedidos(table_frame)
        
        return {
            'main_frame': main_frame,
            'form_frame': form_frame,
            'table_frame': table_frame,
            'tree': self.tree,
            'lbl_paginacion': self.lbl_paginacion,
            'lbl_estado': self.lbl_estado
        }
    
    def agregar_logo_al_formulario(self, parent):
        """Agrega el logo en la parte inferior del formulario"""
        try:
            # Frame para el logo
            logo_frame = tk.Frame(parent, bg='#ECF0F1')
            logo_frame.pack(side='bottom', fill='x', pady=(20, 0))
            
            # Redimensionar y cargar el logo
            logo_tk = self.redimensionar_logo_pequeno()
            if logo_tk:
                label_logo = tk.Label(logo_frame, image=logo_tk, bg='#ECF0F1')
                label_logo.image = logo_tk  # Mantener referencia
                label_logo.pack(pady=10)
                
                # Texto de copyright
                tk.Label(logo_frame, 
                        text="Sistema desarrollado por Niobel Alejandro - 2024",
                        font=("Arial", 8), fg='#666666', bg='#ECF0F1'
                ).pack(pady=(0, 5))
        except Exception as e:
            print(f"Error al cargar logo en configuración: {e}")
    
    def redimensionar_logo_pequeno(self, color_fondo="#ECF0F1"):
        """Redimensiona logo para el formulario"""
        try:
            ruta_logo = get_logo()
            ANCHO_DESEADO = 150  # Tamaño adecuado para el formulario
            ALTO_DESEADO = 40
            
            # Verificar si ya está en caché
            if 'logo_formulario' in self.imagenes_cache:
                return self.imagenes_cache['logo_formulario']
            
            imagen = Image.open(ruta_logo)
            imagen_redimensionada = imagen.resize((ANCHO_DESEADO, ALTO_DESEADO), Image.Resampling.LANCZOS)
            imagen_tk = ImageTk.PhotoImage(imagen_redimensionada)
            
            # Guardar en caché
            self.imagenes_cache['logo_formulario'] = imagen_tk
            return imagen_tk
            
        except Exception as e:
            print(f"Error al cargar logo: {e}")
            return None
    
    def crear_campos_formulario_estilo_pedidos(self, parent):
        """Crea los campos del formulario"""
        campos = [
            ("Nombre Producto:", "entry_nombre", 35),
            ("Tipo Producto:", "entry_tipo", 35),
            ("Formato:", "entry_formato", 35),
            ("Precio ($):", "entry_precio", 20)
        ]
        
        for texto, nombre, ancho in campos:
            frame_campo = tk.Frame(parent, bg='#ECF0F1')
            frame_campo.pack(fill='x', pady=10, padx=15)
            
            lbl = tk.Label(frame_campo, text=texto, font=('Arial', 11, 'bold'), 
                          bg='#ECF0F1', fg='#000060', width=20, anchor='w')
            lbl.pack(side='left')
            
            entry = tk.Entry(frame_campo, width=ancho, font=('Arial', 11))
            entry.pack(side='left', padx=(15, 0))
            setattr(self, nombre, entry)
    
    def crear_botones_estilo_pedidos(self, parent):
        """Crea botones con efecto hover estilo pedidos (fondo gris claro)"""
        botones_frame = tk.Frame(parent, bg='#ECF0F1')
        botones_frame.pack(fill='x', pady=15, padx=10)
        
        # Botón AGREGAR (ESTILO PEDIDOS - fondo gris claro)
        self.btn_agregar = tk.Button(botones_frame, text="➕ AGREGAR PRODUCTO",
                                   font=('Arial', 11), relief='flat', bg='#ECF0F1', fg='#000060',
                                   cursor='hand2', padx=15, pady=8)
        self.btn_agregar.pack(fill='x', pady=3)
        self._configurar_efecto_hover_pedidos(self.btn_agregar)
        
        # Botón ACTUALIZAR (ESTILO PEDIDOS - fondo gris claro)
        self.btn_actualizar = tk.Button(botones_frame, text="✏️ ACTUALIZAR PRODUCTO",
                                      font=('Arial', 11), relief='flat', bg='#ECF0F1', fg='#000060',
                                      cursor='hand2', padx=15, pady=8)
        self.btn_actualizar.pack(fill='x', pady=3)
        self._configurar_efecto_hover_pedidos(self.btn_actualizar)
        
        # Botón LIMPIAR (ESTILO PEDIDOS - fondo gris claro)
        self.btn_limpiar = tk.Button(botones_frame, text="🔄 LIMPIAR FORMULARIO",
                                   font=('Arial', 11), relief='flat', bg='#ECF0F1', fg='#000060',
                                   cursor='hand2', padx=15, pady=8)
        self.btn_limpiar.pack(fill='x', pady=3)
        self._configurar_efecto_hover_pedidos(self.btn_limpiar)
    
    def crear_cabecera_tabla_estilo_pedidos(self, parent):
        """Crea la cabecera de la tabla"""
        header_frame = tk.Frame(parent, bg='#ECF0F1')
        header_frame.pack(fill='x', pady=(0, 10))
        
        tk.Label(header_frame, text="📋 LISTA DE PRODUCTOS", 
                font=("Arial", 12, "bold"), bg='#ECF0F1', fg='#000060').pack(side='left')
        
        # Controles de paginación (ESTILO PEDIDOS - fondo gris claro)
        pagination_frame = tk.Frame(header_frame, bg='#ECF0F1')
        pagination_frame.pack(side='right')
        
        self.lbl_paginacion = tk.Label(pagination_frame, text="Página 1", 
                                      font=("Arial", 9), bg='#ECF0F1', fg='#000060')
        self.lbl_paginacion.pack(side='left', padx=5)
        
        self.btn_anterior = tk.Button(pagination_frame, text="◀ Anterior",
                                    font=("Arial", 9), relief='flat', bg='#ECF0F1', fg='#000060',
                                    cursor='hand2', padx=10, pady=3)
        self.btn_anterior.pack(side='left', padx=2)
        self._configurar_efecto_hover_pedidos(self.btn_anterior)
        
        self.btn_siguiente = tk.Button(pagination_frame, text="Siguiente ▶",
                                     font=("Arial", 9), relief='flat', bg='#ECF0F1', fg='#000060',
                                     cursor='hand2', padx=10, pady=3)
        self.btn_siguiente.pack(side='left', padx=2)
        self._configurar_efecto_hover_pedidos(self.btn_siguiente)
    
    def crear_tabla_productos_estilo_pedidos(self, parent):
        """Crea la tabla de productos"""
        columns = ('Nombre', 'Tipo', 'Formato', 'Precio')
        
        # Frame para tabla y scrollbars
        table_wrapper = tk.Frame(parent, bg='#ECF0F1')
        table_wrapper.pack(fill='both', expand=True)
        
        self.tree = ttk.Treeview(table_wrapper, columns=columns, show='headings', height=12)
        
        # Configurar columnas
        anchos = [180, 150, 120, 100]
        for i, col in enumerate(columns):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=anchos[i], anchor='center')
        
        # Scrollbars
        v_scroll = ttk.Scrollbar(table_wrapper, orient='vertical', command=self.tree.yview)
        h_scroll = ttk.Scrollbar(table_wrapper, orient='horizontal', command=self.tree.xview)
        self.tree.configure(yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)
        
        # Grid layout
        self.tree.grid(row=0, column=0, sticky='nsew')
        v_scroll.grid(row=0, column=1, sticky='ns')
        h_scroll.grid(row=1, column=0, sticky='ew')
        
        table_wrapper.grid_rowconfigure(0, weight=1)
        table_wrapper.grid_columnconfigure(0, weight=1)
    
    def crear_botones_tabla_estilo_pedidos(self, parent):
        """Crea los botones de acción para la tabla (ESTILO PEDIDOS - fondo gris claro)"""
        action_frame = tk.Frame(parent, bg='#ECF0F1')
        action_frame.pack(fill='x', pady=10)
        
        # Botón ELIMINAR (ESTILO PEDIDOS - fondo gris claro)
        self.btn_eliminar = tk.Button(action_frame, text="🗑️ ELIMINAR PRODUCTO",
                                    font=("Arial", 10, "bold"), relief='flat', 
                                    bg='#ECF0F1', fg='#000060', cursor='hand2',
                                    padx=15, pady=6)
        self.btn_eliminar.pack(side='left', padx=5, fill='x', expand=True)
        self._configurar_efecto_hover_pedidos(self.btn_eliminar)
        
        # Botón REACTIVAR (lo ocultaremos en ventana_configuracion.py)
        self.btn_reactivar = tk.Button(action_frame, text="✅ REACTIVAR PRODUCTO",
                                     font=("Arial", 10, "bold"), relief='flat',
                                     bg='#ECF0F1', fg='#000060', cursor='hand2',
                                     padx=15, pady=6)
        self.btn_reactivar.pack(side='left', padx=5, fill='x', expand=True)
        self._configurar_efecto_hover_pedidos(self.btn_reactivar)
        
        # Botón ACTUALIZAR LISTA (ESTILO PEDIDOS - fondo gris claro)
        self.btn_actualizar_lista = tk.Button(action_frame, text="🔄 ACTUALIZAR LISTA",
                                            font=("Arial", 10, "bold"), relief='flat',
                                            bg='#ECF0F1', fg='#000060', cursor='hand2',
                                            padx=15, pady=6)
        self.btn_actualizar_lista.pack(side='left', padx=5, fill='x', expand=True)
        self._configurar_efecto_hover_pedidos(self.btn_actualizar_lista)
    
    def _configurar_efecto_hover_pedidos(self, boton):
        """Configura efecto hover para botones (ESTILO PEDIDOS - igual que ventana pedidos)"""
        def on_enter(e):
            boton.config(bg='#D6DBDF')  # Gris más oscuro al hover
        
        def on_leave(e):
            boton.config(bg='#ECF0F1')  # Gris claro normal
        
        boton.bind("<Enter>", on_enter)
        boton.bind("<Leave>", on_leave)
    
    def obtener_valores_formulario(self):
        """Obtiene los valores del formulario"""
        return {
            'nombre': self.entry_nombre.get().strip(),
            'tipo': self.entry_tipo.get().strip(),
            'formato': self.entry_formato.get().strip(),
            'precio': self.entry_precio.get().strip()
        }
    
    def establecer_valores_formulario(self, valores):
        """Establece valores en el formulario"""
        self.entry_nombre.delete(0, tk.END)
        self.entry_nombre.insert(0, valores.get('nombre', ''))
        
        self.entry_tipo.delete(0, tk.END)
        self.entry_tipo.insert(0, valores.get('tipo', ''))
        
        self.entry_formato.delete(0, tk.END)
        self.entry_formato.insert(0, valores.get('formato', ''))
        
        self.entry_precio.delete(0, tk.END)
        self.entry_precio.insert(0, valores.get('precio', ''))
    
    def limpiar_formulario(self):
        """Limpia el formulario"""
        self.entry_nombre.delete(0, tk.END)
        self.entry_tipo.delete(0, tk.END)
        self.entry_formato.delete(0, tk.END)
        self.entry_precio.delete(0, tk.END)
        self.producto_id = None