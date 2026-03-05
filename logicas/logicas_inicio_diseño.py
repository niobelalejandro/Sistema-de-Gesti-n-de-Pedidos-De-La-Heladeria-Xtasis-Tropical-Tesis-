import tkinter as tk
from PIL import Image, ImageTk
from utils.utils_rutas import get_fondo, get_logo

class LogicaInicioDiseño:
    
    def __init__(self):
        self.imagen_fondo = None
    
    # ============================================================================
    # MÉTODOS BÁSICOS
    # ============================================================================
    
    def crear_barra_superior(self, ventana, color_barra, color_texto):
        barra = tk.Frame(ventana, bg=color_barra, height=60, highlightthickness=0)
        barra.pack(side='top', fill='x')
        tk.Label(barra, text="SISTEMA DE GESTIÓN DE PEDIDOS",
                font=("Arial", 16, "bold"), fg=color_texto, bg=color_barra).pack(expand=True)
        return barra
    
    def crear_barra_inferior(self, ventana, color_barra, color_texto):
        barra = tk.Frame(ventana, bg=color_barra, height=30, highlightthickness=0)
        barra.pack(side='bottom', fill='x')
        tk.Label(barra, text="Sistema desarrollado por Niobel Alejandro - 2024",
                font=("Arial", 9), fg=color_texto, bg=color_barra).pack(side='right', padx=20)
        return barra
    
    def crear_barra_lateral(self, ventana, color_barra, color_texto):
        barra = tk.Frame(ventana, bg=color_barra, width=280, highlightthickness=0)
        barra.pack(side='left', fill='y')
        
        tk.Label(barra, text="MODULOS DEL SISTEMA", font=("Arial", 14, "bold"),
                fg=color_texto, bg=color_barra).pack(pady=(20, 5))
        tk.Label(barra, text="Seleccione un Módulo:", font=("Arial", 10),
                fg=color_texto, bg=color_barra).pack(pady=(0, 20))
        
        return barra
    
    def crear_area_principal(self, ventana, color_fondo):
        area = tk.Frame(ventana, bg=color_fondo, highlightthickness=0)
        area.pack(side='right', fill='both', expand=True)
        return area
    
    def crear_botones_modulos(self, contenedor, botones_info, color_fondo):
        marco = tk.Frame(contenedor, bg=color_fondo, highlightthickness=0)
        marco.pack(fill='both', expand=True, padx=15, pady=(0, 10))
        
        for info in botones_info:
            self._crear_boton(marco, info["texto"], info["comando"], color_fondo)
        
        self._cargar_logo(contenedor, color_fondo)
    
    # ============================================================================
    # IMAGEN DE FONDO
    # ============================================================================
    
    def cargar_imagen_fondo(self, contenedor):
        """Imagen PEGADA directamente al marco 3D"""
        # Crear un Frame con el mismo color que las barras como base
        frame_base = tk.Frame(
            contenedor, 
            bg="#000060",
            highlightthickness=0
        )
        frame_base.pack(expand=True, fill='both', padx=20, pady=20)
        
        try:
            ruta = get_fondo()
            imagen_pil = Image.open(ruta)
            
            # 1. Crear Label directamente con relieve
            label_con_marco = tk.Label(
                frame_base,
                bg="#000060",
                relief="ridge",
                borderwidth=8,
                highlightthickness=0
            )
            label_con_marco.pack(expand=True, fill='both')
            
            # 2. Redimensionar imagen
            label_con_marco.update_idletasks()
            ancho = label_con_marco.winfo_width() - 16
            alto = label_con_marco.winfo_height() - 16
            
            if ancho < 50 or alto < 50:
                ancho, alto = 550, 350
            
            # Redimensionar imagen
            imagen_redimensionada = imagen_pil.resize((ancho, alto), Image.Resampling.LANCZOS)
            self.imagen_fondo = ImageTk.PhotoImage(imagen_redimensionada)
            
            # 3. Crear Label para la imagen
            label_imagen = tk.Label(
                label_con_marco,
                image=self.imagen_fondo,
                bg="#000060",
                highlightthickness=0,
                borderwidth=0
            )
            label_imagen.place(x=0, y=0, width=ancho, height=alto)
            
        except Exception:
            # Si falla, mostrar solo el marco
            label_simple = tk.Label(
                frame_base,
                bg="#000060",
                relief="ridge",
                borderwidth=8,
                highlightthickness=0
            )
            label_simple.pack(expand=True, fill='both')
            
            tk.Label(
                label_simple,
                text="Imagen del Sistema",
                font=("Arial", 16),
                fg="white",
                bg="#000060"
            ).pack(expand=True)
    
    def _cargar_logo(self, contenedor, color_fondo):
        marco = tk.Frame(contenedor, bg=color_fondo, highlightthickness=0)
        marco.pack(side='bottom', fill='x', pady=10)
        
        try:
            ruta = get_logo()
            imagen = Image.open(ruta)
            imagen = imagen.resize((200, 50), Image.Resampling.LANCZOS)
            logo_tk = ImageTk.PhotoImage(imagen)
            
            label = tk.Label(marco, image=logo_tk, bg=color_fondo, highlightthickness=0)
            label.image = logo_tk
            label.pack()
        except:
            pass
    
    # ============================================================================
    # BOTONES SIMPLIFICADOS (SIN PARPADEO)
    # ============================================================================
    
    def _crear_boton(self, parent, texto, comando, color_fondo):
        frame_boton = tk.Frame(parent, bg=color_fondo, highlightthickness=0)
        frame_boton.pack(fill='x', pady=5)
        
        boton = tk.Button(
            frame_boton,
            text=texto,
            command=lambda: comando(),
            width=25,
            height=1,
            font=("Verdana", 10, "bold"),
            bg=color_fondo,
            fg="#FFFFFF",
            relief="raised",
            cursor='hand2',
            borderwidth=2,
            padx=10,
            pady=5,
            highlightthickness=0
        )
        boton.pack()
        
        # Solo efecto hover, sin parpadeo
        self._agregar_hover(boton, color_fondo)
    
    def _agregar_hover(self, boton, color_original):
        def entrar(event):
            boton.config(bg="#1a237e", relief="sunken")
        
        def salir(event):
            boton.config(bg=color_original, relief="raised")
        
        boton.bind("<Enter>", entrar)
        boton.bind("<Leave>", salir)