import tkinter as tk
from tkinter import ttk
from tkcalendar import DateEntry
from datetime import datetime, timedelta
from utils.utils_rutas import get_icono
from utils.utils_export_word import exportar_pedido_word, exportar_pedido_txt
from utils.messagebox_personalizado import mostrar_mensaje
from logicas.logicas_pedidos_diseño import LogicaPedidosDiseño
from logicas.logicas_pedidos import LogicaPedidos

class VentanaPedidos:
    
    def __init__(self, pedido_id=None):
        """
        Inicializa la ventana de pedidos.
        
        Args:
            pedido_id (int, optional): ID del pedido a editar. Si se proporciona,
                                      se carga en modo edición.
        """
        self.ventana = tk.Toplevel()
        self.ventana.title("Sistema de Gestión de Pedidos - Módulo de Pedidos")
        self.logica_diseño = LogicaPedidosDiseño()
        self.logica_pedidos = LogicaPedidos()
        self.items_pedido = []
        self.precio_actual = 0
        self.pedido_id = pedido_id  # ID del pedido a editar (None para nuevo)
        self.modo_edicion = pedido_id is not None  # True si estamos en modo edición
        self.cliente_id = None  # ID del cliente para modo edición
        
        # Configurar título según modo
        if self.modo_edicion:
            self.ventana.title(f"Sistema de Gestión de Pedidos - Editando Pedido #{pedido_id}")
        
        self._configurar_ventana()
        self._cargar_interfaz_principal()
        self._crear_pestanas()
        
        # Si estamos en modo edición, cargar los datos del pedido
        if self.modo_edicion:
            self.ventana.after(300, self._cargar_pedido_para_editar)
        
    # ============================================================================
    # CONFIGURACIÓN DE VENTANA
    # ============================================================================
    
    def _configurar_ventana(self):
        """Configura ventana centrada en pantalla"""
        self.ventana.iconbitmap(get_icono())
        self.logica_diseño.configurar_ventana_centrada(self.ventana, 1200, 800)
        self.ventana.protocol("WM_DELETE_WINDOW", self.ventana.destroy)
        
    def _cargar_interfaz_principal(self):
        """Carga toda la interfaz gráfica principal"""
        COLOR_BARRAS = "#000060"
        COLOR_TEXTO = "#ECF0F1"
        COLOR_FONDO = "#ECF0F1"
        
        self.ventana.configure(bg=COLOR_FONDO)
        
        # Crear secciones principales
        self._crear_barra_superior(COLOR_BARRAS, COLOR_TEXTO)
        self._crear_barra_inferior(COLOR_BARRAS, COLOR_TEXTO)
        self._crear_barras_laterales(COLOR_BARRAS)
        self._cargar_contenido_principal()
    
    def _crear_barra_superior(self, color_barra, color_texto):
        """Crea barra superior con título"""
        barra_superior = tk.Frame(self.ventana, bg=color_barra, height=60)
        barra_superior.pack(side='top', fill='x')
        barra_superior.pack_propagate(False)
        
        if self.modo_edicion:
            titulo = f"✏️ Editando Pedido #{self.pedido_id}"
        else:
            titulo = "📋 Módulo de Pedidos"
            
        tk.Label(barra_superior, text=titulo,
                font=("Arial", 16, "bold"), fg=color_texto, bg=color_barra).pack(expand=True)
    
    def _crear_barra_inferior(self, color_barra, color_texto):
        """Crea barra inferior con logo"""
        self.barra_inferior = self.logica_diseño.crear_barra_inferior_con_logo(
            self.ventana, color_barra, color_texto
        )
    
    def _crear_barras_laterales(self, color_barra):
        """Crea barras laterales"""
        barra_izq = tk.Frame(self.ventana, bg=color_barra, width=50)
        barra_izq.pack(side='left', fill='y')
        barra_izq.pack_propagate(False)
        
        barra_der = tk.Frame(self.ventana, bg=color_barra, width=50)
        barra_der.pack(side='right', fill='y')
        barra_der.pack_propagate(False)
    
    def _cargar_contenido_principal(self):
        """Carga contenido principal con pestañas"""
        self.area_principal = self.logica_diseño.crear_area_principal(self.ventana, '#ECF0F1')
        
        # Título principal
        if self.modo_edicion:
            titulo_texto = f"Editando Pedido #{self.pedido_id}"
        else:
            titulo_texto = "Introduzca los datos del pedido"
            
        titulo_principal = tk.Label(
            self.area_principal,
            text=titulo_texto,
            font=("Arial", 14, "bold"),
            fg="#000060",
            bg="#ECF0F1",
            pady=10
        )
        titulo_principal.pack(pady=(20, 10))
        
        # Notebook con pestañas
        self.notebook = ttk.Notebook(self.area_principal)
        self.notebook.pack(fill='both', expand=True, padx=20, pady=10)
        
        style = ttk.Style()
        style.configure('TNotebook.Tab', font=('Arial', 12, 'bold'), padding=[15, 8])
    
    def _crear_pestanas(self):
        """Crea todas las pestañas"""
        # Crear pestañas
        self._crear_pestana_datos_cliente()
        self._crear_pestana_pedido_cliente()
        self._crear_pestana_pedido_completo()
        
        # Vincular evento de cambio de pestaña
        self.notebook.bind('<<NotebookTabChanged>>', self._on_cambio_pestana)
    
    # ============================================================================
    # PESTAÑA 1: DATOS DEL CLIENTE (CON MÉTODO DE PAGO)
    # ============================================================================
    
    def _crear_pestana_datos_cliente(self):
        """Pestaña 1: Datos del Cliente con método de pago"""
        frame = tk.Frame(self.notebook, bg='#ECF0F1')
        
        if self.modo_edicion:
            self.notebook.add(frame, text="1. EDITAR DATOS DEL CLIENTE")
        else:
            self.notebook.add(frame, text="1. DATOS DEL CLIENTE")
        
        # Campos principales
        campos_frame = self.logica_diseño.crear_frame_formulario(frame, "Datos del Cliente")
        campos_frame.pack(fill='x', padx=20, pady=15)
        
        # Campo NOMBRE
        self.entry_nombre = self.logica_diseño.crear_campo_formulario(
            campos_frame, "Nombre:", 40, 'entry'
        )
        
        # Campo TELÉFONO
        self.entry_telefono = self.logica_diseño.crear_campo_formulario(
            campos_frame, "Teléfono:", 25, 'entry'
        )
        
        # TIPO DE CLIENTE Y CAMPOS DE CONTRATO
        self._crear_seccion_tipo_cliente(campos_frame)
        
        # MÉTODO DE PAGO CON RADIO BUTTONS Y CAMPO CANT FORM
        self._crear_seccion_metodo_pago(campos_frame)
        
        # LAYOUT HORIZONTAL PARA DIRECCIÓN Y NOTAS
        self._crear_seccion_direccion_notas(campos_frame)
        
        # Fechas
        self._crear_seccion_fechas(frame)
        
        # BOTÓN SIGUIENTE
        self._crear_boton_siguiente_pestana1(frame)
    
    def _crear_seccion_tipo_cliente(self, parent):
        """Crea sección de tipo de cliente con campos de contrato"""
        tipo_contrato_frame = tk.Frame(parent, bg='#ECF0F1')
        tipo_contrato_frame.pack(fill='x', pady=12, padx=10)
        
        # Frame para tipo de cliente (lado izquierdo)
        frame_tipo_cliente = tk.Frame(tipo_contrato_frame, bg='#ECF0F1')
        frame_tipo_cliente.pack(side='left', fill='x', expand=True)
        
        tk.Label(frame_tipo_cliente, text="Tipo de Cliente:", font=('Arial', 11, 'bold'), 
                bg='#ECF0F1', fg='#000060', width=25, anchor='w').pack(side='left')
        
        self.tipo_cliente_var = tk.StringVar(value="Mes a Prueba")
        tk.Radiobutton(frame_tipo_cliente, text="Mes a Prueba", variable=self.tipo_cliente_var,
                      value="Mes a Prueba", bg='#ECF0F1', font=('Arial', 11),
                      command=self._toggle_campos_contrato).pack(side='left', padx=15)
        tk.Radiobutton(frame_tipo_cliente, text="Contrato", variable=self.tipo_cliente_var,
                      value="Contrato", bg='#ECF0F1', font=('Arial', 11),
                      command=self._toggle_campos_contrato).pack(side='left', padx=15)
        
        # Frame para campos de contrato (lado derecho - INICIALMENTE VACÍO)
        self.frame_contrato_derecha = tk.Frame(tipo_contrato_frame, bg='#ECF0F1')
        self.frame_contrato_derecha.pack(side='right', fill='x', expand=True)
        
        # Crear campos de contrato pero no mostrarlos inicialmente
        frame_contrato_campos = tk.Frame(self.frame_contrato_derecha, bg='#ECF0F1')
        
        # Nº Contrato (más pequeño)
        frame_num_contrato = tk.Frame(frame_contrato_campos, bg='#ECF0F1')
        frame_num_contrato.pack(side='left', padx=(0, 10))
        tk.Label(frame_num_contrato, text="Nº Contrato:", font=('Arial', 10, 'bold'), 
                bg='#ECF0F1', fg='#000060').pack(anchor='w')
        self.entry_num_contrato = tk.Entry(frame_num_contrato, width=12, font=('Arial', 10))
        self.entry_num_contrato.pack(pady=(2, 0))
        
        # Código Cliente (más pequeño)
        frame_codigo_cliente = tk.Frame(frame_contrato_campos, bg='#ECF0F1')
        frame_codigo_cliente.pack(side='left', padx=(10, 0))
        tk.Label(frame_codigo_cliente, text="Código Cliente:", font=('Arial', 10, 'bold'), 
                bg='#ECF0F1', fg='#000060').pack(anchor='w')
        self.entry_codigo_cliente = tk.Entry(frame_codigo_cliente, width=10, font=('Arial', 10))
        self.entry_codigo_cliente.pack(pady=(2, 0))
        
        self.frame_contrato_campos = frame_contrato_campos
    
    def _crear_seccion_metodo_pago(self, parent):
        """Crea sección de método de pago con radio buttons y campo Cant Form"""
        metodo_pago_frame = tk.Frame(parent, bg='#ECF0F1')
        metodo_pago_frame.pack(fill='x', pady=12, padx=10)
        
        # Etiqueta "Método de Pago:"
        tk.Label(metodo_pago_frame, text="Método de Pago:", font=('Arial', 11, 'bold'), 
                bg='#ECF0F1', fg='#000060', width=25, anchor='w').pack(side='left')
        
        # Frame para los radio buttons
        radio_frame = tk.Frame(metodo_pago_frame, bg='#ECF0F1')
        radio_frame.pack(side='left', fill='x', expand=True)
        
        # Variable para los radio buttons
        self.metodo_pago_var = tk.StringVar(value="Efectivo")
        
        # Radio button para Efectivo
        rb_efectivo = tk.Radiobutton(radio_frame, text="Efectivo", variable=self.metodo_pago_var,
                                    value="Efectivo", bg='#ECF0F1', font=('Arial', 11))
        rb_efectivo.pack(side='left', padx=(0, 15))
        
        # Radio button para Transferencia
        rb_transferencia = tk.Radiobutton(radio_frame, text="Transferencia", variable=self.metodo_pago_var,
                                         value="Transferencia", bg='#ECF0F1', font=('Arial', 11))
        rb_transferencia.pack(side='left', padx=(0, 15))
        
        # Radio button para Efectivo/Transferencia
        rb_mixto = tk.Radiobutton(radio_frame, text="Efectivo/Transferencia", variable=self.metodo_pago_var,
                                 value="Efectivo/Transferencia", bg='#ECF0F1', font=('Arial', 11))
        rb_mixto.pack(side='left', padx=(0, 10))
        
        # Frame pequeño para el campo Cant Form (OCULTO INICIALMENTE)
        self.frame_cant_form = tk.Frame(radio_frame, bg='#ECF0F1')
        
        # Etiqueta "Cant Form:"
        lbl_cant_form = tk.Label(self.frame_cant_form, text="Cant Form:", 
                                font=('Arial', 11, 'bold'), bg='#ECF0F1', fg='#000060')
        lbl_cant_form.pack(side='left', padx=(0, 5))
        
        # Campo de entrada pequeño
        self.entry_unidades_transferencia = tk.Entry(self.frame_cant_form, width=8, font=('Arial', 11))
        self.entry_unidades_transferencia.pack(side='left')
        
        # Vincular evento para mostrar/ocultar campo Cant Form
        self.metodo_pago_var.trace('w', self._toggle_campo_cant_form)
    
    def _crear_seccion_direccion_notas(self, parent):
        """Crea sección de dirección y notas"""
        frame_horizontal = self.logica_diseño.crear_layout_horizontal(parent)
        frame_horizontal.pack(fill='x', pady=10, padx=10)
        
        # Dirección (rectángulo pequeño)
        frame_direccion = tk.Frame(frame_horizontal, bg='#ECF0F1')
        frame_direccion.pack(side='left', fill='x', expand=True, padx=(0, 10))
        
        tk.Label(frame_direccion, text="Dirección:", font=('Arial', 11, 'bold'), 
                bg='#ECF0F1', fg='#000060').pack(anchor='w')
        self.entry_direccion = tk.Entry(frame_direccion, width=25, font=('Arial', 11))
        self.entry_direccion.pack(fill='x', pady=(5, 0))
        
        # Notas/Recordatorio (rectángulo pequeño al lado)
        frame_notas = tk.Frame(frame_horizontal, bg='#ECF0F1')
        frame_notas.pack(side='right', fill='x', expand=True, padx=(10, 0))
        
        tk.Label(frame_notas, text="Notas/Recordatorio:", font=('Arial', 11, 'bold'), 
                bg='#ECF0F1', fg='#000060').pack(anchor='w')
        self.text_notas = tk.Text(frame_notas, height=2, width=25, font=('Arial', 10))
        self.text_notas.pack(fill='x', pady=(5, 0))
    
    def _crear_seccion_fechas(self, parent):
        """Crea sección de fechas"""
        fechas_frame = self.logica_diseño.crear_frame_formulario(parent, "Fechas")
        fechas_frame.pack(fill='x', padx=20, pady=15)
        
        # Fecha solicitud
        fecha_solicitud_frame = tk.Frame(fechas_frame, bg='#ECF0F1')
        fecha_solicitud_frame.pack(fill='x', pady=8, padx=10)
        
        tk.Label(fecha_solicitud_frame, text="Fecha Solicitud:", font=('Arial', 11, 'bold'), 
                bg='#ECF0F1', fg='#000060', width=25, anchor='w').pack(side='left')
        
        self.cal_fecha_solicitud = DateEntry(
            fecha_solicitud_frame, 
            width=15,
            background='darkblue',
            foreground='white', 
            borderwidth=2,
            date_pattern='yyyy-mm-dd',
            font=('Arial', 11)
        )
        self.cal_fecha_solicitud.pack(side='left', padx=(15, 0))
        self.cal_fecha_solicitud.bind('<<DateEntrySelected>>', self._calcular_fecha_entrega)
        
        # Fecha entrega
        fecha_entrega_frame = tk.Frame(fechas_frame, bg='#ECF0F1')
        fecha_entrega_frame.pack(fill='x', pady=8, padx=10)
        
        tk.Label(fecha_entrega_frame, text="Fecha Entrega:", font=('Arial', 11, 'bold'), 
                bg='#ECF0F1', fg='#000060', width=25, anchor='w').pack(side='left')
        
        self.cal_fecha_entrega = DateEntry(
            fecha_entrega_frame, 
            width=15,
            background='darkblue',
            foreground='white', 
            borderwidth=2,
            date_pattern='yyyy-mm-dd',
            font=('Arial', 11)
        )
        self.cal_fecha_entrega.pack(side='left', padx=(15, 0))
        
        # Calcular fecha inicial automáticamente
        self._calcular_fecha_entrega()
    
    def _crear_boton_siguiente_pestana1(self, parent):
        """Crea botón siguiente para pestaña 1"""
        boton_frame = tk.Frame(parent, bg='#ECF0F1')
        boton_frame.pack(fill='x', padx=20, pady=15)
        
        btn_siguiente = self.logica_diseño.crear_boton_simple(
            boton_frame, "➡️ Siguiente", self._siguiente_pestana_1
        )
        btn_siguiente.pack(side='right')
    
    def _toggle_campos_contrato(self):
        """Muestra/oculta campos de contrato AL LADO de la selección"""
        if self.tipo_cliente_var.get() == "Contrato":
            self.frame_contrato_campos.pack(fill='x', pady=0)
        else:
            self.frame_contrato_campos.pack_forget()
    
    def _toggle_campo_cant_form(self, *args):
        """Muestra/oculta campo Cant Form según selección - SOLO para Efectivo/Transferencia"""
        metodo_seleccionado = self.metodo_pago_var.get()
        
        if metodo_seleccionado == 'Efectivo/Transferencia':
            # Mostrar campo Cant Form al lado del radio button
            self.frame_cant_form.pack(side='left')
            # Enfocar el campo
            self.entry_unidades_transferencia.focus()
        else:
            # Ocultar campo Cant Form para Efectivo y Transferencia
            self.frame_cant_form.pack_forget()
            # Limpiar el campo si estaba lleno
            self.entry_unidades_transferencia.delete(0, tk.END)
    
    def _calcular_fecha_entrega(self, event=None):
        """Calcula automáticamente la fecha de entrega (+3 días)"""
        try:
            fecha_solicitud = self.cal_fecha_solicitud.get_date()
            fecha_entrega = fecha_solicitud + timedelta(days=3)
            self.cal_fecha_entrega.set_date(fecha_entrega)
        except Exception as e:
            print(f"Error calculando fecha: {e}")
    
    # ============================================================================
    # PESTAÑA 2: PEDIDO DEL CLIENTE (SOLO PRODUCTOS Y TABLA)
    # ============================================================================
    
    def _crear_pestana_pedido_cliente(self):
        """Pestaña 2: Pedido del Cliente (solo productos y tabla)"""
        frame = tk.Frame(self.notebook, bg='#ECF0F1')
        
        if self.modo_edicion:
            self.notebook.add(frame, text="2. EDITAR PRODUCTOS")
        else:
            self.notebook.add(frame, text="2. PEDIDO DEL CLIENTE")
        
        # Información del cliente
        self.lbl_info_cliente = tk.Label(
            frame,
            text="Cliente: No especificado",
            font=("Arial", 13, "bold"),
            fg="#000060",
            bg="#ECF0F1"
        )
        self.lbl_info_cliente.pack(pady=15)
        
        # Layout lateral
        frame_principal, frame_formulario, frame_tabla = self.logica_diseño.crear_layout_formulario_lateral(frame)
        frame_principal.pack(fill='both', expand=True, padx=20, pady=10)
        
        # COLUMNA IZQUIERDA: FORMULARIO DE PRODUCTOS
        self._crear_formulario_productos(frame_formulario)
        
        # COLUMNA DERECHA: TABLA DE ITEMS Y PRECIOS
        self._crear_tabla_items(frame_tabla)
        
        # BOTONES DE NAVEGACIÓN
        self._crear_botones_navegacion_pestana2(frame)
    
    def _crear_formulario_productos(self, parent):
        """Crea formulario de productos en columna izquierda"""
        form_frame = self.logica_diseño.crear_frame_formulario(parent, "Agregar Producto")
        form_frame.pack(fill='both', padx=10, pady=10)
        
        # Cargar productos usando la caché automática
        productos = self.logica_pedidos.obtener_productos()
        self.combo_producto = self.logica_diseño.crear_campo_formulario(
            form_frame, "Producto:", 25, 'combobox', productos
        )
        self.combo_producto.bind('<<ComboboxSelected>>', self._actualizar_tipos)
        
        self.combo_tipo = self.logica_diseño.crear_campo_formulario(
            form_frame, "Tipo:", 25, 'combobox', []
        )
        self.combo_tipo.bind('<<ComboboxSelected>>', self._actualizar_formatos)
        
        self.combo_formato = self.logica_diseño.crear_campo_formulario(
            form_frame, "Formato:", 25, 'combobox', []
        )
        self.combo_formato.bind('<<ComboboxSelected>>', self._actualizar_precio)
        
        self.entry_cantidad = self.logica_diseño.crear_campo_formulario(
            form_frame, "Cantidad:", 15, 'entry'
        )
        self.entry_cantidad.bind('<KeyRelease>', self._calcular_subtotal_item)
        
        self.entry_sabor = self.logica_diseño.crear_campo_formulario(
            form_frame, "Sabor:", 25, 'entry'
        )
        
        # BOTONES DE ITEMS
        self._crear_botones_items(form_frame)
    
    def _crear_botones_items(self, parent):
        """Crea botones para manejar items"""
        botones_frame = tk.Frame(parent, bg='#ECF0F1')
        botones_frame.pack(fill='x', pady=15, padx=10)
        
        # Frame para botones en fila
        botones_fila = tk.Frame(botones_frame, bg='#ECF0F1')
        botones_fila.pack(fill='x', pady=5)
        
        btn_agregar = self.logica_diseño.crear_boton_pequeno(botones_fila, "➕ Agregar", self._agregar_item)
        btn_agregar.pack(side='left', padx=(0, 5), fill='x', expand=True)
        
        btn_editar = self.logica_diseño.crear_boton_pequeno(botones_fila, "✏️ Editar", self._editar_item)
        btn_editar.pack(side='left', padx=5, fill='x', expand=True)
        
        btn_eliminar = self.logica_diseño.crear_boton_pequeno(botones_fila, "🗑️ Eliminar", self._eliminar_item)
        btn_eliminar.pack(side='left', padx=(5, 0), fill='x', expand=True)
    
    def _crear_tabla_items(self, parent):
        """Crea tabla de items y precios en columna derecha"""
        # Frame para la tabla
        tabla_frame = self.logica_diseño.crear_frame_formulario(parent, "Items del Pedido")
        tabla_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Crear tabla de items
        self.tree_items, self.frame_tabla_contenedor = self.logica_diseño.crear_tabla_items_mejorada(tabla_frame)
        self.frame_tabla_contenedor.pack(fill='both', expand=True)
        
        # Frame para los precios (DEBAJO DE LA TABLA)
        self.precios_frame, self.lbl_precio, self.lbl_subtotal_item, self.lbl_total_pedido = \
            self.logica_diseño.crear_frame_precios_tabla(tabla_frame)
        self.precios_frame.pack(fill='x', pady=(10, 0), padx=10)
    
    def _crear_botones_navegacion_pestana2(self, parent):
        """Crea botones de navegación para pestaña 2"""
        nav_frame = tk.Frame(parent, bg='#ECF0F1')
        nav_frame.pack(fill='x', padx=20, pady=15)
        
        btn_atras = self.logica_diseño.crear_boton_simple(nav_frame, "⬅️ Atrás", self._atras_pestana_2)
        btn_atras.pack(side='left', padx=10)
        
        btn_siguiente = self.logica_diseño.crear_boton_simple(nav_frame, "➡️ Siguiente", self._siguiente_pestana_2)
        btn_siguiente.pack(side='right', padx=10)
    
    # ============================================================================
    # PESTAÑA 3: PEDIDO COMPLETO (CON INFORMACIÓN AGRUPADA)
    # ============================================================================
    
    def _crear_pestana_pedido_completo(self):
        """Pestaña 3: Pedido Completo con información agrupada"""
        frame = tk.Frame(self.notebook, bg='#ECF0F1')
        
        if self.modo_edicion:
            self.notebook.add(frame, text="3. REVISAR Y ACTUALIZAR")
        else:
            self.notebook.add(frame, text="3. PEDIDO COMPLETO")
        
        # Encabezado con información del cliente
        self._crear_encabezado_pestana3(frame)
        
        # Resumen del pedido con información agrupada
        self._crear_resumen_pedido(frame)
        
        # Botones de acción
        self._crear_botones_accion_pestana3(frame)
    
    def _crear_encabezado_pestana3(self, parent):
        """Crea encabezado para pestaña 3"""
        self.lbl_resumen_cliente = tk.Label(
            parent,
            text="Cliente: No especificado",
            font=("Arial", 13, "bold"),
            fg="#000060",
            bg="#ECF0F1"
        )
        self.lbl_resumen_cliente.pack(pady=15)
        
        self.lbl_resumen_total = tk.Label(
            parent,
            text="Total: $0.00",
            font=("Arial", 13, "bold"),
            fg="#006400",
            bg="#ECF0F1"
        )
        self.lbl_resumen_total.pack(pady=5)
    
    def _crear_resumen_pedido(self, parent):
        """Crea resumen del pedido con información agrupada"""
        resumen_frame = self.logica_diseño.crear_frame_formulario(parent, "Resumen del Pedido")
        resumen_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        self.text_resumen = tk.Text(resumen_frame, height=15, width=80, font=('Arial', 10))
        scrollbar = tk.Scrollbar(resumen_frame, command=self.text_resumen.yview)
        self.text_resumen.configure(yscrollcommand=scrollbar.set)
        
        self.text_resumen.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
    
    def _crear_botones_accion_pestana3(self, parent):
        """Crea botones de acción para pestaña 3"""
        botones_frame = tk.Frame(parent, bg='#ECF0F1')
        botones_frame.pack(fill='x', padx=20, pady=15)
        
        btn_atras = self.logica_diseño.crear_boton_simple(botones_frame, "⬅️ Atrás", self._atras_pestana_3)
        btn_atras.pack(side='left', padx=10)
        
        # Botón según modo
        if self.modo_edicion:
            btn_guardar = self.logica_diseño.crear_boton_simple(botones_frame, "💾 ACTUALIZAR PEDIDO", self._actualizar_pedido)
        else:
            btn_guardar = self.logica_diseño.crear_boton_simple(botones_frame, "💾 Guardar Pedido", self._guardar_pedido)
        btn_guardar.pack(side='left', padx=10)
        
        btn_exportar = self.logica_diseño.crear_boton_simple(botones_frame, "📄 Exportar a Word", self._exportar_pedido)
        btn_exportar.pack(side='left', padx=10)
    
    # ============================================================================
    # MÉTODOS DE VALIDACIÓN Y EVENTOS
    # ============================================================================
    
    def _cargar_pedido_para_editar(self):
        """Carga los datos de un pedido existente para editar"""
        try:
            if not self.pedido_id:
                return
            
            # Necesitamos una conexión directa a la base de datos
            from logicas.logicas_historial import LogicaHistorial
            logica_historial = LogicaHistorial()
            
            # Obtener datos del pedido
            pedido_detalles = logica_historial.obtener_pedido_por_id(self.pedido_id)
            if not pedido_detalles:
                mostrar_mensaje("Error", f"No se pudo cargar el pedido #{self.pedido_id}", "error", self.ventana)
                return
            
            # Obtener items del pedido
            items_pedido = logica_historial.obtener_items_pedido(self.pedido_id)
            
            # Cargar datos del cliente
            self.entry_nombre.delete(0, tk.END)
            self.entry_nombre.insert(0, pedido_detalles[1])  # Nombre
            
            self.entry_telefono.delete(0, tk.END)
            self.entry_telefono.insert(0, pedido_detalles[2])  # Teléfono
            
            # Cargar fechas
            try:
                fecha_solicitud = datetime.strptime(pedido_detalles[3], '%Y-%m-%d')
                self.cal_fecha_solicitud.set_date(fecha_solicitud)
                
                if pedido_detalles[4]:  # Fecha entrega
                    fecha_entrega = datetime.strptime(pedido_detalles[4], '%Y-%m-%d')
                    self.cal_fecha_entrega.set_date(fecha_entrega)
                else:
                    self._calcular_fecha_entrega()
            except:
                pass
            
            # Cargar método de pago
            metodo_pago = pedido_detalles[5]
            if metodo_pago == "Efectivo":
                self.metodo_pago_var.set("Efectivo")
            elif metodo_pago == "Transferencia":
                self.metodo_pago_var.set("Transferencia")
            elif metodo_pago == "Mitad Efectivo y Mitad Transferencia":
                self.metodo_pago_var.set("Efectivo/Transferencia")
                self.entry_unidades_transferencia.delete(0, tk.END)
                if len(pedido_detalles) > 8 and pedido_detalles[8]:
                    self.entry_unidades_transferencia.insert(0, pedido_detalles[8])
            
            # Cargar notas
            if len(pedido_detalles) > 9 and pedido_detalles[9]:
                self.text_notas.delete('1.0', tk.END)
                self.text_notas.insert('1.0', pedido_detalles[9])
            
            # Cargar items del pedido
            self.items_pedido = []
            for item in items_pedido:
                self.items_pedido.append({
                    'nombre_producto': item[0],
                    'tipo_producto': item[1],
                    'formato': item[2],
                    'cantidad': item[3],
                    'sabor': item[4] if item[4] else "",
                    'precio_unitario': item[5],
                    'subtotal': item[6]
                })
            
            # Actualizar tabla de items
            self._actualizar_tabla_items()
            self._calcular_total_pedido()
            
            # Actualizar etiqueta de cliente
            self.lbl_info_cliente.config(text=f"Cliente: {pedido_detalles[1]}")
            
            mostrar_mensaje("Información", f"Pedido #{self.pedido_id} cargado para edición", "info", self.ventana)
            
        except Exception as e:
            print(f"Error al cargar pedido para editar: {e}")
            mostrar_mensaje("Error", f"Error al cargar pedido: {str(e)}", "error", self.ventana)
    
    def _siguiente_pestana_1(self):
        """Valida datos y pasa a la pestaña 2"""
        nombre = self.entry_nombre.get()
        telefono = self.entry_telefono.get()
        tipo_cliente = self.tipo_cliente_var.get()
        codigo_cliente = self.entry_codigo_cliente.get() if tipo_cliente == "Contrato" else ""
        metodo_pago = self.metodo_pago_var.get()
        unidades_transferencia = self.entry_unidades_transferencia.get()
        
        # Validar datos del cliente
        errores_cliente = self.logica_pedidos.validar_datos_cliente(nombre, telefono, tipo_cliente, codigo_cliente)
        
        # Convertir nombres para la validación
        metodo_pago_para_validacion = ""
        if metodo_pago == "Efectivo":
            metodo_pago_para_validacion = "Efectivo"
        elif metodo_pago == "Transferencia":
            metodo_pago_para_validacion = "Transferencia"
        elif metodo_pago == "Efectivo/Transferencia":
            metodo_pago_para_validacion = "Mitad Efectivo y Mitad Transferencia"
        
        # Validar método de pago - SOLO requiere unidades si es Efectivo/Transferencia
        errores_pago = self.logica_pedidos.validar_metodo_pago(metodo_pago_para_validacion, unidades_transferencia)
        
        # Combinar errores
        todos_errores = errores_cliente + errores_pago
        
        if todos_errores:
            mostrar_mensaje("Advertencia", "\n".join(todos_errores), "warning", self.ventana)
            self.entry_nombre.focus()
            return
        
        self.lbl_info_cliente.config(text=f"Cliente: {nombre}")
        self.notebook.select(1)
    
    def _actualizar_tipos(self, event=None):
        """Actualiza tipos de producto según selección - USA CACHÉ AUTOMÁTICO"""
        producto = self.combo_producto.get()
        if producto:
            tipos = self.logica_pedidos.obtener_tipos_por_producto(producto)
            self.combo_tipo['values'] = tipos
            self.combo_tipo.set('')
            self.combo_formato.set('')
            self.combo_formato['values'] = []
            self._actualizar_precio()
    
    def _actualizar_formatos(self, event=None):
        """Actualiza formatos según producto y tipo seleccionados - USA CACHÉ AUTOMÁTICO"""
        producto = self.combo_producto.get()
        tipo = self.combo_tipo.get()
        if producto and tipo:
            formatos = self.logica_pedidos.obtener_formatos_por_producto_tipo(producto, tipo)
            self.combo_formato['values'] = [f[0] for f in formatos]
            self.combo_formato.set('')
            self._actualizar_precio()
    
    def _actualizar_precio(self, event=None):
        """Actualiza precio según selección actual - USA CACHÉ AUTOMÁTICO"""
        producto = self.combo_producto.get()
        tipo = self.combo_tipo.get()
        formato = self.combo_formato.get()
        
        if producto and tipo and formato:
            precio = self.logica_pedidos.obtener_precio(producto, tipo, formato)
            self.precio_actual = precio
            self.lbl_precio.config(text=f"Precio Unitario: ${precio:.2f}")
            self._calcular_subtotal_item()
        else:
            self.precio_actual = 0
            self.lbl_precio.config(text="Precio Unitario: $0.00")
            self._calcular_subtotal_item()
    
    def _calcular_subtotal_item(self, event=None):
        """Calcula subtotal del item actual y actualiza total del pedido"""
        try:
            cantidad = int(self.entry_cantidad.get() or 0)
            subtotal = cantidad * self.precio_actual
            self.lbl_subtotal_item.config(text=f"Subtotal Item: ${subtotal:.2f}")
            self._actualizar_total_pedido_display()
        except:
            self.lbl_subtotal_item.config(text="Subtotal Item: $0.00")
            self._actualizar_total_pedido_display()
    
    def _actualizar_total_pedido_display(self):
        """Actualiza la visualización del total del pedido en tiempo real"""
        total = sum(item['subtotal'] for item in self.items_pedido)
        
        try:
            cantidad_actual = int(self.entry_cantidad.get() or 0)
            subtotal_actual = cantidad_actual * self.precio_actual
            total_preview = total + subtotal_actual
        except:
            total_preview = total
        
        self.lbl_total_pedido.config(text=f"Total Pedido: ${total_preview:.2f}")
    
    def _agregar_item(self):
        """Agrega un nuevo item al pedido con validaciones"""
        if not all([self.combo_producto.get(), self.combo_tipo.get(), 
                   self.combo_formato.get(), self.entry_cantidad.get()]):
            mostrar_mensaje("Advertencia", "Por favor, complete todos los campos del producto", 
                           "warning", self.ventana)
            return
        
        cantidad = self.entry_cantidad.get()
        valido, mensaje = self.logica_pedidos.validar_cantidad(cantidad)
        if not valido:
            mostrar_mensaje("Advertencia", mensaje, "warning", self.ventana)
            self.entry_cantidad.focus()
            return
        
        item = {
            'nombre_producto': self.combo_producto.get(),
            'tipo_producto': self.combo_tipo.get(),
            'formato': self.combo_formato.get(),
            'cantidad': int(cantidad),
            'sabor': self.entry_sabor.get(),
            'precio_unitario': self.precio_actual,
            'subtotal': int(cantidad) * self.precio_actual
        }
        
        self.items_pedido.append(item)
        self._actualizar_tabla_items()
        self._calcular_total_pedido()
        self._limpiar_campos_item()
        mostrar_mensaje("Éxito", "Producto agregado al pedido", "info", self.ventana)
    
    def _actualizar_tabla_items(self):
        """Actualiza la tabla de items con los datos actuales"""
        for item in self.tree_items.get_children():
            self.tree_items.delete(item)
        
        for item in self.items_pedido:
            self.tree_items.insert('', 'end', values=(
                item['nombre_producto'],
                item['tipo_producto'],
                item['formato'],
                item['cantidad'],
                item['sabor'],
                f"${item['subtotal']:.2f}"
            ))
    
    def _calcular_total_pedido(self):
        """Calcula el total del pedido sumando todos los subtotales"""
        total = sum(item['subtotal'] for item in self.items_pedido)
        self.lbl_total_pedido.config(text=f"Total Pedido: ${total:.2f}")
        return total
    
    def _limpiar_campos_item(self):
        """Limpia los campos del formulario de items"""
        self.combo_producto.set('')
        self.combo_tipo.set('')
        self.combo_formato.set('')
        self.entry_cantidad.delete(0, tk.END)
        self.entry_sabor.delete(0, tk.END)
        self.lbl_precio.config(text="Precio Unitario: $0.00")
        self.lbl_subtotal_item.config(text="Subtotal Item: $0.00")
        self.precio_actual = 0
        self._actualizar_total_pedido_display()
    
    def _editar_item(self):
        """Edita el item seleccionado en la tabla"""
        seleccion = self.tree_items.selection()
        if not seleccion:
            mostrar_mensaje("Advertencia", "Por favor, seleccione un item para editar", 
                           "warning", self.ventana)
            return
        
        if len(seleccion) > 1:
            mostrar_mensaje("Advertencia", "Por favor, seleccione solo un item para editar", 
                           "warning", self.ventana)
            return
        
        item_id = seleccion[0]
        valores = self.tree_items.item(item_id, 'values')
        
        self.combo_producto.set(valores[0])
        self._actualizar_tipos()
        self.combo_tipo.set(valores[1])
        self._actualizar_formatos()
        self.combo_formato.set(valores[2])
        self.entry_cantidad.delete(0, tk.END)
        self.entry_cantidad.insert(0, valores[3])
        self.entry_sabor.delete(0, tk.END)
        self.entry_sabor.insert(0, valores[4])
        
        index = self.tree_items.index(item_id)
        del self.items_pedido[index]
        self.tree_items.delete(item_id)
        
        self._calcular_total_pedido()
        mostrar_mensaje("Éxito", "Item listo para editar", "info", self.ventana)
    
    def _eliminar_item(self):
        """Elimina los items seleccionados de la tabla"""
        seleccion = self.tree_items.selection()
        if not seleccion:
            mostrar_mensaje("Advertencia", "Por favor, seleccione items para eliminar", 
                           "warning", self.ventana)
            return
        
        confirmar = mostrar_mensaje("Confirmar", f"¿Está seguro de eliminar {len(seleccion)} item(s)?", 
                                   "question", self.ventana)
        if not confirmar:
            return
        
        for item_id in reversed(seleccion):
            index = self.tree_items.index(item_id)
            del self.items_pedido[index]
            self.tree_items.delete(item_id)
        
        self._calcular_total_pedido()
        mostrar_mensaje("Éxito", f"{len(seleccion)} item(s) eliminado(s)", "info", self.ventana)
    
    def _atras_pestana_2(self):
        """Regresa a la pestaña anterior"""
        self.notebook.select(0)
    
    def _siguiente_pestana_2(self):
        """Valida y pasa a la siguiente pestaña"""
        # Validar items del pedido
        errores_items = self.logica_pedidos.validar_items_pedido(self.items_pedido)
        if errores_items:
            mostrar_mensaje("Advertencia", "\n".join(errores_items), "warning", self.ventana)
            return
        
        self.notebook.select(2)
    
    def _on_cambio_pestana(self, event=None):
        """Maneja el cambio entre pestañas"""
        pestana_actual = self.notebook.index('current')
        
        if pestana_actual == 1:
            self._actualizar_info_cliente_pestana2()
        elif pestana_actual == 2:
            self._generar_resumen_pedido()
    
    def _actualizar_info_cliente_pestana2(self):
        """Actualiza información del cliente en pestaña 2"""
        nombre = self.entry_nombre.get() or "No especificado"
        self.lbl_info_cliente.config(text=f"Cliente: {nombre}")
    
    def _generar_resumen_pedido(self):
        """Genera resumen completo del pedido para la pestaña 3 con información agrupada"""
        nombre_cliente = self.entry_nombre.get() or "No especificado"
        
        self.lbl_resumen_cliente.config(text=f"Cliente: {nombre_cliente}")
        
        total = self._calcular_total_pedido()
        self.lbl_resumen_total.config(text=f"Total: ${total:.2f}")
        
        resumen = "=== RESUMEN DEL PEDIDO ===\n\n"
        resumen += "📋 DATOS DEL CLIENTE:\n"
        resumen += f"  👤 Nombre: {nombre_cliente}\n"
        
        telefono = self.entry_telefono.get()
        if telefono:
            resumen += f"  📞 Teléfono: {telefono}\n"
        
        resumen += f"  🏷️  Tipo de Cliente: {self.tipo_cliente_var.get()}\n"
        
        if self.tipo_cliente_var.get() == "Contrato":
            resumen += f"  📄 Nº Contrato: {self.entry_num_contrato.get()}\n"
            resumen += f"  🔢 Código Cliente: {self.entry_codigo_cliente.get()}\n"
        
        resumen += f"  🏠 Dirección: {self.entry_direccion.get()}\n"
        
        resumen += f"\n📅 FECHAS:\n"
        resumen += f"  📅 Solicitud: {self.cal_fecha_solicitud.get()}\n"
        resumen += f"  🚚 Entrega: {self.cal_fecha_entrega.get()}\n"
        
        resumen += f"\n💰 MÉTODO DE PAGO:\n"
        metodo_pago = self.metodo_pago_var.get()
        resumen += f"  💵 Método: {metodo_pago}\n"
        
        # Mostrar Cant Form solo si es Efectivo/Transferencia
        if metodo_pago == 'Efectivo/Transferencia':
            unidades = self.entry_unidades_transferencia.get()
            if unidades:
                resumen += f"  🔢 Cant Form: {unidades}\n"
        
        resumen += f"\n🛒 PRODUCTOS DEL PEDIDO:\n"
        
        # Agrupar items por producto, tipo y formato
        items_agrupados = {}
        for item in self.items_pedido:
            clave = (item['nombre_producto'], item['tipo_producto'], item['formato'], item['sabor'])
            if clave not in items_agrupados:
                items_agrupados[clave] = {
                    'cantidad': 0,
                    'subtotal': 0,
                    'precio_unitario': item['precio_unitario']
                }
            items_agrupados[clave]['cantidad'] += item['cantidad']
            items_agrupados[clave]['subtotal'] += item['subtotal']
        
        # Mostrar items agrupados
        for i, ((producto, tipo, formato, sabor), datos) in enumerate(items_agrupados.items(), 1):
            resumen += f"\n  📦 Producto {i}:\n"
            resumen += f"     📋 Producto: {producto}\n"
            resumen += f"     🏷️  Tipo: {tipo}\n"
            resumen += f"     📐 Formato: {formato}\n"
            resumen += f"     🔢 Cantidad: {datos['cantidad']}\n"
            if sabor:
                resumen += f"     🍦 Sabor: {sabor}\n"
            resumen += f"     💰 Precio Unitario: ${datos['precio_unitario']:.2f}\n"
            resumen += f"     💵 Subtotal: ${datos['subtotal']:.2f}\n"
        
        resumen += f"\n💵 RESUMEN FINANCIERO:\n"
        resumen += f"  📊 Total Productos: {len(self.items_pedido)} items\n"
        resumen += f"  🔢 Cantidad Total: {sum(item['cantidad'] for item in self.items_pedido)} unidades\n"
        resumen += f"  💰 TOTAL DEL PEDIDO: ${total:.2f}\n"
        
        notas = self.text_notas.get('1.0', 'end-1c')
        if notas.strip():
            resumen += f"\n📝 NOTAS/Recordatorio:\n{notas}\n"
        
        self.text_resumen.delete('1.0', tk.END)
        self.text_resumen.insert('1.0', resumen)
    
    def _atras_pestana_3(self):
        """Regresa a la pestaña anterior"""
        self.notebook.select(1)
    
    def _guardar_pedido(self):
        """Guarda el pedido completo en la base de datos"""
        nombre = self.entry_nombre.get()
        if not nombre:
            mostrar_mensaje("Advertencia", "Por favor, ingrese el nombre del cliente", 
                           "warning", self.ventana)
            return
        
        errores_items = self.logica_pedidos.validar_items_pedido(self.items_pedido)
        if errores_items:
            mostrar_mensaje("Advertencia", "\n".join(errores_items), "warning", self.ventana)
            return
        
        metodo_pago = self.metodo_pago_var.get()
        unidades_transferencia = self.entry_unidades_transferencia.get()
        
        # Convertir nombres para la base de datos
        metodo_pago_para_db = ""
        if metodo_pago == "Efectivo":
            metodo_pago_para_db = "Efectivo"
        elif metodo_pago == "Transferencia":
            metodo_pago_para_db = "Transferencia"
        elif metodo_pago == "Efectivo/Transferencia":
            metodo_pago_para_db = "Mitad Efectivo y Mitad Transferencia"
        
        errores_pago = self.logica_pedidos.validar_metodo_pago(metodo_pago_para_db, unidades_transferencia)
        if errores_pago:
            mostrar_mensaje("Advertencia", "\n".join(errores_pago), "warning", self.ventana)
            return
        
        datos_pedido = {
            'cliente': {
                'nombre_completo': nombre,
                'telefono': self.entry_telefono.get(),
                'tipo_cliente': self.tipo_cliente_var.get(),
                'numero_contrato': self.entry_num_contrato.get() if self.tipo_cliente_var.get() == "Contrato" else '',
                'codigo_cliente': int(self.entry_codigo_cliente.get()) if self.entry_codigo_cliente.get().isdigit() else None,
                'direccion': self.entry_direccion.get()
            },
            'fecha_solicitud': self.cal_fecha_solicitud.get(),
            'fecha_entrega': self.cal_fecha_entrega.get(),
            'metodo_pago': metodo_pago_para_db,
            'unidades_transferencia': unidades_transferencia if metodo_pago == 'Efectivo/Transferencia' else '',
            'total_pedido': self._calcular_total_pedido(),
            'notas': self.text_notas.get('1.0', 'end-1c'),
            'items': self.items_pedido
        }
        
        if self.logica_pedidos.guardar_pedido_completo(datos_pedido):
            mostrar_mensaje("Éxito", "Pedido guardado correctamente en la base de datos", 
                           "info", self.ventana)
            self._limpiar_formulario()
        else:
            mostrar_mensaje("Error", "No se pudo guardar el pedido", 
                           "error", self.ventana)
    
    def _actualizar_pedido(self):
        """Actualiza un pedido existente en la base de datos"""
        if not self.pedido_id:
            mostrar_mensaje("Error", "No hay un pedido seleccionado para actualizar", "error", self.ventana)
            return
        
        nombre = self.entry_nombre.get()
        if not nombre:
            mostrar_mensaje("Advertencia", "Por favor, ingrese el nombre del cliente", 
                           "warning", self.ventana)
            return
        
        errores_items = self.logica_pedidos.validar_items_pedido(self.items_pedido)
        if errores_items:
            mostrar_mensaje("Advertencia", "\n".join(errores_items), "warning", self.ventana)
            return
        
        metodo_pago = self.metodo_pago_var.get()
        unidades_transferencia = self.entry_unidades_transferencia.get()
        
        # Convertir nombres para la base de datos
        metodo_pago_para_db = ""
        if metodo_pago == "Efectivo":
            metodo_pago_para_db = "Efectivo"
        elif metodo_pago == "Transferencia":
            metodo_pago_para_db = "Transferencia"
        elif metodo_pago == "Efectivo/Transferencia":
            metodo_pago_para_db = "Mitad Efectivo y Mitad Transferencia"
        
        errores_pago = self.logica_pedidos.validar_metodo_pago(metodo_pago_para_db, unidades_transferencia)
        if errores_pago:
            mostrar_mensaje("Advertencia", "\n".join(errores_pago), "warning", self.ventana)
            return
        
        # Preparar datos para actualización
        datos_pedido = {
            'pedido_id': self.pedido_id,
            'cliente': {
                'nombre_completo': nombre,
                'telefono': self.entry_telefono.get(),
                'tipo_cliente': self.tipo_cliente_var.get(),
                'numero_contrato': self.entry_num_contrato.get() if self.tipo_cliente_var.get() == "Contrato" else '',
                'codigo_cliente': int(self.entry_codigo_cliente.get()) if self.entry_codigo_cliente.get().isdigit() else None,
                'direccion': self.entry_direccion.get()
            },
            'fecha_solicitud': self.cal_fecha_solicitud.get(),
            'fecha_entrega': self.cal_fecha_entrega.get(),
            'metodo_pago': metodo_pago_para_db,
            'unidades_transferencia': unidades_transferencia if metodo_pago == 'Efectivo/Transferencia' else '',
            'total_pedido': self._calcular_total_pedido(),
            'notas': self.text_notas.get('1.0', 'end-1c'),
            'items': self.items_pedido
        }
        
        # Actualizar en la base de datos
        if self._actualizar_pedido_en_db(datos_pedido):
            mostrar_mensaje("Éxito", f"Pedido #{self.pedido_id} actualizado correctamente", 
                           "info", self.ventana)
            # Cerrar ventana después de actualizar
            self.ventana.destroy()
        else:
            mostrar_mensaje("Error", "No se pudo actualizar el pedido", 
                           "error", self.ventana)
    
    def _actualizar_pedido_en_db(self, datos_pedido):
        """Actualiza un pedido existente en la base de datos"""
        try:
            # Primero necesitamos obtener el cliente_id actual
            from logicas.logicas_historial import LogicaHistorial
            logica_historial = LogicaHistorial()
            
            conn = logica_historial._get_connection()
            cursor = conn.cursor()
            
            # Obtener cliente_id actual
            cursor.execute('SELECT cliente_id FROM pedidos WHERE id = ?', (self.pedido_id,))
            resultado = cursor.fetchone()
            if not resultado:
                conn.close()
                return False
            
            cliente_id_actual = resultado[0]
            
            # Actualizar datos del cliente
            cursor.execute('''
                UPDATE clientes SET
                    nombre_completo = ?,
                    telefono = ?,
                    tipo_cliente = ?,
                    numero_contrato = ?,
                    codigo_cliente = ?,
                    direccion = ?
                WHERE id = ?
            ''', (
                datos_pedido['cliente']['nombre_completo'],
                datos_pedido['cliente']['telefono'],
                datos_pedido['cliente']['tipo_cliente'],
                datos_pedido['cliente']['numero_contrato'],
                datos_pedido['cliente']['codigo_cliente'],
                datos_pedido['cliente']['direccion'],
                cliente_id_actual
            ))
            
            # Actualizar datos del pedido
            cursor.execute('''
                UPDATE pedidos SET
                    fecha_solicitud = ?,
                    fecha_entrega = ?,
                    metodo_pago = ?,
                    unidades_transferencia = ?,
                    total_pedido = ?,
                    notas = ?
                WHERE id = ?
            ''', (
                datos_pedido['fecha_solicitud'],
                datos_pedido['fecha_entrega'],
                datos_pedido['metodo_pago'],
                datos_pedido.get('unidades_transferencia', ''),
                datos_pedido['total_pedido'],
                datos_pedido.get('notas', ''),
                self.pedido_id
            ))
            
            # Eliminar items antiguos del pedido
            cursor.execute('DELETE FROM pedido_items WHERE pedido_id = ?', (self.pedido_id,))
            
            # Insertar nuevos items del pedido
            for item in datos_pedido['items']:
                cursor.execute('''
                    INSERT INTO pedido_items (pedido_id, nombre_producto, tipo_producto, formato, cantidad, sabor, precio_unitario, subtotal)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    self.pedido_id,
                    item['nombre_producto'],
                    item['tipo_producto'],
                    item['formato'],
                    item['cantidad'],
                    item['sabor'],
                    item['precio_unitario'],
                    item['subtotal']
                ))
            
            conn.commit()
            conn.close()
            return True
            
        except Exception as e:
            print(f"Error al actualizar pedido: {e}")
            return False
    
    def _limpiar_formulario(self):
        """Limpia todo el formulario y reinicia la interfaz"""
        self.entry_nombre.delete(0, tk.END)
        self.entry_telefono.delete(0, tk.END)
        self.tipo_cliente_var.set("Mes a Prueba")
        self._toggle_campos_contrato()
        self.entry_num_contrato.delete(0, tk.END)
        self.entry_codigo_cliente.delete(0, tk.END)
        self.entry_direccion.delete(0, tk.END)
        
        hoy = datetime.now().date()
        self.cal_fecha_solicitud.set_date(hoy)
        self._calcular_fecha_entrega()
        
        self.text_notas.delete('1.0', tk.END)
        
        self.items_pedido = []
        self._actualizar_tabla_items()
        self._calcular_total_pedido()
        self.metodo_pago_var.set('Efectivo')
        self._toggle_campo_cant_form()
        self.entry_unidades_transferencia.delete(0, tk.END)
        
        self.notebook.select(0)
    
    def _exportar_pedido(self):
        """Exporta el pedido a Word usando la funcionalidad de utils"""
        nombre = self.entry_nombre.get()
        if not nombre:
            mostrar_mensaje("Advertencia", "Por favor, ingrese el nombre del cliente", 
                           "warning", self.ventana)
            return
        
        errores_items = self.logica_pedidos.validar_items_pedido(self.items_pedido)
        if errores_items:
            mostrar_mensaje("Advertencia", "\n".join(errores_items), "warning", self.ventana)
            return
        
        # Convertir nombres para exportación
        metodo_pago_para_export = ""
        if self.metodo_pago_var.get() == "Efectivo":
            metodo_pago_para_export = "Efectivo"
        elif self.metodo_pago_var.get() == "Transferencia":
            metodo_pago_para_export = "Transferencia"
        elif self.metodo_pago_var.get() == "Efectivo/Transferencia":
            metodo_pago_para_export = "Mitad Efectivo y Mitad Transferencia"
        
        datos_exportacion = {
            'cliente': {
                'nombre_completo': nombre,
                'telefono': self.entry_telefono.get(),
                'tipo_cliente': self.tipo_cliente_var.get(),
                'numero_contrato': self.entry_num_contrato.get() if self.tipo_cliente_var.get() == "Contrato" else '',
                'codigo_cliente': self.entry_codigo_cliente.get(),
                'direccion': self.entry_direccion.get()
            },
            'fecha_solicitud': self.cal_fecha_solicitud.get(),
            'fecha_entrega': self.cal_fecha_entrega.get(),
            'metodo_pago': metodo_pago_para_export,
            'unidades_transferencia': self.entry_unidades_transferencia.get() if self.metodo_pago_var.get() == 'Efectivo/Transferencia' else '',
            'total_pedido': self._calcular_total_pedido(),
            'notas': self.text_notas.get('1.0', 'end-1c'),
            'items': self.items_pedido
        }
        
        ruta_archivo = exportar_pedido_word(datos_exportacion)
        
        if ruta_archivo:
            mostrar_mensaje("Éxito", f"Pedido exportado correctamente a:\n{ruta_archivo}", 
                           "info", self.ventana)
        else:
            # Si no se pudo exportar a Word, intentar con TXT
            ruta_txt = exportar_pedido_txt(datos_exportacion)
            if ruta_txt:
                mostrar_mensaje("Éxito", f"Pedido exportado a texto en:\n{ruta_txt}", 
                               "info", self.ventana)
            else:
                mostrar_mensaje("Error", "No se pudo exportar el pedido", 
                               "error", self.ventana)