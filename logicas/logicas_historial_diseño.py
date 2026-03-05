import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
from utils.utils_rutas import get_logo

class DiseñoHistorial:
    
    def __init__(self, ventana):
        self.ventana = ventana
        self.imagenes_cache = {}
    
    def centrar_ventana(self, ancho=1400, alto=750):
        self.ventana.update_idletasks()
        ancho_pantalla = self.ventana.winfo_screenwidth()
        alto_pantalla = self.ventana.winfo_screenheight()
        
        x = (ancho_pantalla - ancho) // 2
        y = (alto_pantalla - alto) // 2
        
        self.ventana.geometry(f"{ancho}x{alto}+{x}+{y}")
    
    def crear_interfaz(self):
        main_frame = tk.Frame(self.ventana, bg='#ECF0F1')
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        titulo = tk.Label(main_frame, text="HISTORIAL DE PEDIDOS", 
                         font=("Arial", 16, "bold"), bg='#ECF0F1', fg='#000060')
        titulo.pack(pady=10)
        
        subtitulo = tk.Label(main_frame, text="Visualización y Gestión de Pedidos Anteriores", 
                           font=("Arial", 12), bg='#ECF0F1', fg='#000060')
        subtitulo.pack(pady=(0, 15))
        
        self.agregar_logo_superior(main_frame)
        self.crear_barra_busqueda(main_frame)
        
        table_frame = tk.Frame(main_frame, bg='#ECF0F1', relief='groove', bd=2, padx=10, pady=10)
        table_frame.pack(fill='both', expand=True, pady=10)
        
        self.crear_cabecera_tabla_estilo_pedidos(table_frame)
        self.crear_tabla_pedidos_estilo_pedidos(table_frame)
        self.crear_botones_accion_estilo_pedidos(table_frame)
        
        return {
            'main_frame': main_frame,
            'table_frame': table_frame,
            'tree': self.tree,
            'lbl_paginacion': self.lbl_paginacion,
            'lbl_estado': self.lbl_estado,
            'combo_orden': self.combo_orden,
            'entry_busqueda': self.entry_busqueda,
            'combo_campo_busqueda': self.combo_campo_busqueda
        }
    
    def crear_barra_busqueda(self, parent):
        busqueda_frame = tk.Frame(parent, bg='#ECF0F1')
        busqueda_frame.pack(fill='x', pady=(0, 10), padx=20)
        
        tk.Label(busqueda_frame, text="Buscar:", 
                font=("Arial", 10, "bold"), bg='#ECF0F1', fg='#000060').pack(side='left', padx=(0, 10))
        
        self.entry_busqueda = tk.Entry(busqueda_frame, width=40, font=('Arial', 10))
        self.entry_busqueda.pack(side='left', padx=(0, 10))
        self.entry_busqueda.insert(0, "Escriba para buscar...")
        self.entry_busqueda.config(fg='grey')
        
        def on_entry_click(event):
            if self.entry_busqueda.get() == "Escriba para buscar...":
                self.entry_busqueda.delete(0, tk.END)
                self.entry_busqueda.config(fg='black')
        
        def on_focusout(event):
            if not self.entry_busqueda.get():
                self.entry_busqueda.insert(0, "Escriba para buscar...")
                self.entry_busqueda.config(fg='grey')
        
        self.entry_busqueda.bind('<FocusIn>', on_entry_click)
        self.entry_busqueda.bind('<FocusOut>', on_focusout)
        
        campos_busqueda = ["todos", "cliente", "telefono", "id_pedido", "dias_atraso"]
        labels_busqueda = ["Todos los campos", "Cliente", "Teléfono", "ID Pedido", "Días Atraso"]
        
        tk.Label(busqueda_frame, text="Campo:", 
                font=("Arial", 9), bg='#ECF0F1', fg='#000060').pack(side='left', padx=(20, 5))
        
        self.combo_campo_busqueda = ttk.Combobox(busqueda_frame, values=labels_busqueda,
                                               state="readonly", width=20, font=("Arial", 9))
        self.combo_campo_busqueda.set("Todos los campos")
        self.combo_campo_busqueda.pack(side='left')
    
    def agregar_logo_superior(self, parent):
        try:
            logo_frame = tk.Frame(parent, bg='#ECF0F1')
            logo_frame.pack(pady=(0, 10))
            
            logo_tk = self.redimensionar_logo_pequeno()
            if logo_tk:
                label_logo = tk.Label(logo_frame, image=logo_tk, bg='#ECF0F1')
                label_logo.image = logo_tk
                label_logo.pack()
        except Exception as e:
            pass
    
    def redimensionar_logo_pequeno(self, color_fondo="#ECF0F1"):
        try:
            ruta_logo = get_logo()
            ANCHO_DESEADO = 150
            ALTO_DESEADO = 40
            
            if 'logo_formulario' in self.imagenes_cache:
                return self.imagenes_cache['logo_formulario']
            
            imagen = Image.open(ruta_logo)
            imagen_redimensionada = imagen.resize((ANCHO_DESEADO, ALTO_DESEADO), Image.Resampling.LANCZOS)
            imagen_tk = ImageTk.PhotoImage(imagen_redimensionada)
            
            self.imagenes_cache['logo_formulario'] = imagen_tk
            return imagen_tk
            
        except Exception as e:
            return None
    
    def crear_cabecera_tabla_estilo_pedidos(self, parent):
        header_frame = tk.Frame(parent, bg='#ECF0F1')
        header_frame.pack(fill='x', pady=(0, 10))
        
        tk.Label(header_frame, text="LISTA DE PEDIDOS", 
                font=("Arial", 12, "bold"), bg='#ECF0F1', fg='#000060').pack(side='left')
        
        controles_frame = tk.Frame(header_frame, bg='#ECF0F1')
        controles_frame.pack(side='right')
        
        tk.Label(controles_frame, text="Ordenar por:", 
                font=("Arial", 9), bg='#ECF0F1', fg='#000060').pack(side='left', padx=(0, 5))
        
        opciones_orden = [
            "Más reciente (↓)",
            "Más antiguo (↑)",
            "Mayor monto (↓)",
            "Menor monto (↑)",
            "Cliente (A-Z)",
            "Cliente (Z-A)",
            "Más atrasos (↓)",
            "Menos atrasos (↑)"
        ]
        
        self.combo_orden = ttk.Combobox(controles_frame, values=opciones_orden, 
                                       state="readonly", width=20, font=("Arial", 9))
        self.combo_orden.set("Más reciente (↓)")
        self.combo_orden.pack(side='left', padx=(0, 10))
        
        pagination_frame = tk.Frame(controles_frame, bg='#ECF0F1')
        pagination_frame.pack(side='left')
        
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
    
    def crear_tabla_pedidos_estilo_pedidos(self, parent):
        columns = ('ID', 'Cliente', 'Teléfono', 'Fecha Solicitud', 
                  'Fecha Entrega', 'Días Atraso', 'Método Pago', 'Total')
        
        table_wrapper = tk.Frame(parent, bg='#ECF0F1')
        table_wrapper.pack(fill='both', expand=True)
        
        self.tree = ttk.Treeview(table_wrapper, columns=columns, show='headings', height=15)
        
        anchos = [80, 180, 100, 120, 120, 100, 140, 100]
        for i, col in enumerate(columns):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=anchos[i], anchor='center')
        
        v_scroll = ttk.Scrollbar(table_wrapper, orient='vertical', command=self.tree.yview)
        h_scroll = ttk.Scrollbar(table_wrapper, orient='horizontal', command=self.tree.xview)
        self.tree.configure(yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)
        
        self.tree.grid(row=0, column=0, sticky='nsew')
        v_scroll.grid(row=0, column=1, sticky='ns')
        h_scroll.grid(row=1, column=0, sticky='ew')
        
        table_wrapper.grid_rowconfigure(0, weight=1)
        table_wrapper.grid_columnconfigure(0, weight=1)
    
    def crear_botones_accion_estilo_pedidos(self, parent):
        action_frame = tk.Frame(parent, bg='#ECF0F1')
        action_frame.pack(fill='x', pady=10)
        
        self.btn_editar_pedido = tk.Button(action_frame, text="EDITAR PEDIDO",
                                         font=("Arial", 10, "bold"), relief='flat',
                                         bg='#ECF0F1', fg='#000060', cursor='hand2',
                                         padx=15, pady=6, state='disabled')
        self.btn_editar_pedido.pack(side='left', padx=5, fill='x', expand=True)
        self._configurar_efecto_hover_pedidos(self.btn_editar_pedido)
        
        self.btn_eliminar_pedido = tk.Button(action_frame, text="ELIMINAR PEDIDO",
                                          font=("Arial", 10, "bold"), relief='flat',
                                          bg='#ECF0F1', fg='#000060', cursor='hand2',
                                          padx=15, pady=6, state='disabled')
        self.btn_eliminar_pedido.pack(side='left', padx=5, fill='x', expand=True)
        self._configurar_efecto_hover_pedidos(self.btn_eliminar_pedido)
        
        self.btn_ver_detalles = tk.Button(action_frame, text="VER DETALLES",
                                        font=("Arial", 10, "bold"), relief='flat',
                                        bg='#ECF0F1', fg='#000060', cursor='hand2',
                                        padx=15, pady=6, state='disabled')
        self.btn_ver_detalles.pack(side='left', padx=5, fill='x', expand=True)
        self._configurar_efecto_hover_pedidos(self.btn_ver_detalles)
        
        self.btn_exportar_excel = tk.Button(action_frame, text="EXPORTAR EXCEL",
                                          font=("Arial", 10, "bold"), relief='flat',
                                          bg='#ECF0F1', fg='#000060', cursor='hand2',
                                          padx=15, pady=6)
        self.btn_exportar_excel.pack(side='left', padx=5, fill='x', expand=True)
        self._configurar_efecto_hover_pedidos(self.btn_exportar_excel)
        
        self.btn_actualizar_lista = tk.Button(action_frame, text="ACTUALIZAR LISTA",
                                            font=("Arial", 10, "bold"), relief='flat',
                                            bg='#ECF0F1', fg='#000060', cursor='hand2',
                                            padx=15, pady=6)
        self.btn_actualizar_lista.pack(side='left', padx=5, fill='x', expand=True)
        self._configurar_efecto_hover_pedidos(self.btn_actualizar_lista)
        
        self.lbl_estado = tk.Label(action_frame, text="Cargando estadísticas...", 
                                  font=("Arial", 10), bg='#ECF0F1', fg='#000060')
        self.lbl_estado.pack(side='left', padx=10, fill='x', expand=True)
    
    def _configurar_efecto_hover_pedidos(self, boton):
        def on_enter(e):
            boton.config(bg='#D6DBDF')
        
        def on_leave(e):
            boton.config(bg='#ECF0F1')
        
        boton.bind("<Enter>", on_enter)
        boton.bind("<Leave>", on_leave)