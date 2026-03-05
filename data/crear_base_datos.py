import sqlite3
import os
import sys
from pathlib import Path

def get_base_datos():
    """Obtiene ruta de la base de datos - compatible con PyInstaller"""
    try:
        if getattr(sys, 'frozen', False):
            # Si está empaquetado, usar Documents del usuario
            carpeta_documents = Path.home() / "Documents" / "SistemaGestionPedidos" / "data"
        else:
            # En desarrollo, usar la carpeta data del proyecto
            if getattr(sys, '_MEIPASS', False):
                # Si estamos en modo PyInstaller pero probando
                base_path = getattr(sys, '_MEIPASS')
                carpeta_documents = Path(base_path) / "data"
            else:
                # Desarrollo normal
                base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
                carpeta_documents = Path(base_path) / "data"
        
        carpeta_documents.mkdir(parents=True, exist_ok=True)
        return str(carpeta_documents / "sistema_gestion.db")
        
    except Exception as e:
        print(f"Error obteniendo ruta de base de datos: {e}")
        # Fallback seguro
        return str(Path.home() / "Documents" / "sistema_gestion.db")

def crear_base_datos():
    """Crea la estructura completa de la base de datos"""
    try:
        ruta_db = get_base_datos()
        carpeta_data = os.path.dirname(ruta_db)
        
        print(f"🔄 Creando/Verificando base de datos en: {ruta_db}")
        
        # Asegurar que el directorio existe
        os.makedirs(carpeta_data, exist_ok=True)
        
        conn = sqlite3.connect(ruta_db)
        cursor = conn.cursor()
        
        # Habilitar claves foráneas
        cursor.execute("PRAGMA foreign_keys = ON")
        
        # ============================================================================
        # CREACIÓN DE TABLAS
        # ============================================================================
        
        # Tabla de configuración de productos
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS config_productos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre_producto TEXT NOT NULL,
                tipo_producto TEXT NOT NULL,
                formato TEXT NOT NULL,
                precio REAL NOT NULL,
                activo BOOLEAN DEFAULT 1,
                fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(nombre_producto, tipo_producto, formato)
            )
        ''')
        
        # Tabla de clientes (ACTUALIZADA con teléfono)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS clientes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre_completo TEXT NOT NULL,
                telefono TEXT,
                tipo_cliente TEXT CHECK(tipo_cliente IN ('Contrato', 'Mes a Prueba')),
                numero_contrato TEXT,
                codigo_cliente TEXT CHECK(length(codigo_cliente) <= 6),
                direccion TEXT,
                fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                activo BOOLEAN DEFAULT 1,
                UNIQUE(nombre_completo)
            )
        ''')
        
        # Tabla de pedidos
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS pedidos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                cliente_id INTEGER NOT NULL,
                fecha_solicitud DATE NOT NULL,
                fecha_entrega DATE NOT NULL,
                metodo_pago TEXT CHECK(metodo_pago IN ('Efectivo', 'Transferencia', 'Mitad Efectivo y Mitad Transferencia')),
                unidades_transferencia TEXT,
                total_pedido REAL NOT NULL,
                estado TEXT DEFAULT 'Pendiente',
                notas TEXT,
                fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (cliente_id) REFERENCES clientes (id) ON DELETE CASCADE
            )
        ''')
        
        # Tabla de items del pedido
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS pedido_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                pedido_id INTEGER NOT NULL,
                nombre_producto TEXT NOT NULL,
                tipo_producto TEXT NOT NULL,
                formato TEXT NOT NULL,
                cantidad INTEGER NOT NULL,
                sabor TEXT,
                precio_unitario REAL NOT NULL,
                subtotal REAL NOT NULL,
                FOREIGN KEY (pedido_id) REFERENCES pedidos (id) ON DELETE CASCADE
            )
        ''')
        
        # Tabla para historial de cambios
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS historial_cambios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tabla_afectada TEXT NOT NULL,
                id_registro INTEGER NOT NULL,
                accion TEXT NOT NULL,
                datos_anteriores TEXT,
                datos_nuevos TEXT,
                usuario TEXT,
                fecha_cambio TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # ============================================================================
        # DATOS INICIALES DE PRODUCTOS
        # ============================================================================
        productos_iniciales = [
            # Yogur Cremoso
            ('Yogur', 'Cremoso', '180 ml', 200),
            ('Yogur', 'Cremoso', '350 ml', 350),
            ('Yogur', 'Cremoso', '3L', 2700),
            # Yogur Probiotico
            ('Yogur', 'Probiotico', '180 ml', 220),
            ('Yogur', 'Probiotico', '350 ml', 380),
            ('Yogur', 'Probiotico', '3L', 2900),
            # Helado Simple
            ('Helado', 'Simple', '180 ml', 220),
            ('Helado', 'Simple', '250 ml', 280),
            ('Helado', 'Simple', '500 ml', 450),
            ('Helado', 'Simple', '1L', 850),
            ('Helado', 'Simple', '3L', 2700),
            ('Helado', 'Simple', '4L caja', 3200),
            ('Helado', 'Simple', '4L tina', 3500),
            ('Helado', 'Simple', '10L tina', 9000),
            # Helado Agrego
            ('Helado', 'Agrego', '250 ml', 330),
            ('Helado', 'Agrego', '500 ml', 550),
            ('Helado', 'Agrego', '1L', 950),
            ('Helado', 'Agrego', '3L', 2900),
            ('Helado', 'Agrego', '4L caja', 3400),
            ('Helado', 'Agrego', '4L tina', 3800),
            ('Helado', 'Agrego', '10L tina', 10000)
        ]
        
        cursor.executemany('''
            INSERT OR IGNORE INTO config_productos 
            (nombre_producto, tipo_producto, formato, precio)
            VALUES (?, ?, ?, ?)
        ''', productos_iniciales)
        
        # Crear índices para mejorar rendimiento
        cursor.execute('''CREATE INDEX IF NOT EXISTS idx_clientes_nombre ON clientes(nombre_completo)''')
        cursor.execute('''CREATE INDEX IF NOT EXISTS idx_pedidos_cliente ON pedidos(cliente_id)''')
        cursor.execute('''CREATE INDEX IF NOT EXISTS idx_pedidos_fecha ON pedidos(fecha_solicitud)''')
        cursor.execute('''CREATE INDEX IF NOT EXISTS idx_items_pedido ON pedido_items(pedido_id)''')
        
        conn.commit()
        
        # Verificar que se crearon todas las tablas
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tablas = cursor.fetchall()
        print(f"📊 Tablas creadas: {[tabla[0] for tabla in tablas]}")
        
        conn.close()
        
        print("✅ Base de datos creada exitosamente")
        return True
        
    except sqlite3.Error as e:
        print(f"❌ Error de SQLite: {e}")
        return False
    except Exception as e:
        print(f"❌ Error al crear base de datos: {e}")
        return False

def verificar_integridad_bd():
    """Verifica que la base de datos esté intacta"""
    try:
        ruta_db = get_base_datos()
        if not os.path.exists(ruta_db):
            print(f"⚠️ Base de datos no encontrada en: {ruta_db}")
            return False
            
        conn = sqlite3.connect(ruta_db)
        cursor = conn.cursor()
        
        tablas_esenciales = ['config_productos', 'clientes', 'pedidos', 'pedido_items']
        tablas_faltantes = []
        
        for tabla in tablas_esenciales:
            cursor.execute(f"SELECT name FROM sqlite_master WHERE type='table' AND name=?", (tabla,))
            if not cursor.fetchone():
                tablas_faltantes.append(tabla)
        
        conn.close()
        
        if tablas_faltantes:
            print(f"❌ Tablas faltantes: {tablas_faltantes}")
            return False
        
        print("✅ Base de datos verificada correctamente")
        return True
        
    except Exception as e:
        print(f"❌ Error verificando base de datos: {e}")
        return False

def reset_base_datos():
    """Resetea la base de datos (SOLO PARA DESARROLLO)"""
    try:
        ruta_db = get_base_datos()
        if os.path.exists(ruta_db):
            os.remove(ruta_db)
            print("🗑️ Base de datos eliminada")
            return crear_base_datos()
        return False
    except Exception as e:
        print(f"❌ Error reseteando base de datos: {e}")
        return False

if __name__ == "__main__":
    # Prueba de creación
    if crear_base_datos():
        print("✅ Prueba completada exitosamente")
        verificar_integridad_bd()
    else:
        print("❌ Falló la creación de la base de datos")