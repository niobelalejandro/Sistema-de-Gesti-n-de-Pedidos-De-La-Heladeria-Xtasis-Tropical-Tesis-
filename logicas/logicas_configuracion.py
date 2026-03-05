import sqlite3
import os
from utils.utils_rutas import get_base_datos

class LogicaConfiguracion:
    """Lógica de configuración con manejo de bloqueos de base de datos"""
    
    def __init__(self):
        self.ruta_db = get_base_datos()
    
    def _get_connection(self, timeout=10):
        """Obtiene conexión a la base de datos con timeout para evitar bloqueos"""
        return sqlite3.connect(self.ruta_db, timeout=timeout)
    
    def obtener_todos_productos(self):
        """Obtiene todos los productos de la base de datos"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, nombre_producto, tipo_producto, formato, precio 
                FROM config_productos 
                ORDER BY nombre_producto, tipo_producto, formato
            ''')
            productos = cursor.fetchall()
            conn.close()
            return productos
        except Exception as e:
            print(f"Error obtener_todos_productos: {e}")
            return []
    
    def obtener_productos_activos(self):
        """Obtiene todos los productos (todos están activos ahora)"""
        return self.obtener_todos_productos()
    
    def obtener_nombres_productos(self):
        """Obtiene nombres únicos de productos"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute('SELECT DISTINCT nombre_producto FROM config_productos ORDER BY nombre_producto')
            nombres = [row[0] for row in cursor.fetchall()]
            conn.close()
            return nombres
        except Exception as e:
            print(f"Error obtener_nombres_productos: {e}")
            return []
    
    def insertar_producto(self, nombre_producto, tipo_producto, formato, precio):
        """Inserta un nuevo producto en la base de datos"""
        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            # Primero verificar si el producto ya existe
            cursor.execute('''
                SELECT id FROM config_productos 
                WHERE nombre_producto = ? AND tipo_producto = ? AND formato = ?
            ''', (nombre_producto, tipo_producto, formato))
            
            if cursor.fetchone():
                print("Error: El producto ya existe")
                return False
            
            # Insertar producto
            cursor.execute('''
                INSERT INTO config_productos (nombre_producto, tipo_producto, formato, precio)
                VALUES (?, ?, ?, ?)
            ''', (nombre_producto, tipo_producto, formato, precio))
            
            conn.commit()
            return True
            
        except sqlite3.IntegrityError as e:
            print(f"Error de integridad: {e}")
            return False
        except Exception as e:
            print(f"Error insertar_producto: {e}")
            return False
        finally:
            if conn:
                conn.close()
    
    def actualizar_producto(self, producto_id, nombre_producto, tipo_producto, formato, precio):
        """Actualiza un producto existente"""
        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE config_productos 
                SET nombre_producto = ?, tipo_producto = ?, formato = ?, precio = ?
                WHERE id = ?
            ''', (nombre_producto, tipo_producto, formato, precio, producto_id))
            
            conn.commit()
            return cursor.rowcount > 0
            
        except Exception as e:
            print(f"Error actualizar_producto: {e}")
            return False
        finally:
            if conn:
                conn.close()
    
    def eliminar_producto(self, producto_id):
        """Elimina un producto PERMANENTEMENTE de la base de datos"""
        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            # Eliminar permanentemente
            cursor.execute('DELETE FROM config_productos WHERE id = ?', (producto_id,))
            
            conn.commit()
            return cursor.rowcount > 0
            
        except Exception as e:
            print(f"Error eliminar_producto: {e}")
            return False
        finally:
            if conn:
                conn.close()
    
    def verificar_producto_existe(self, nombre_producto, tipo_producto, formato):
        """Verifica si un producto ya existe"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id FROM config_productos 
                WHERE nombre_producto = ? AND tipo_producto = ? AND formato = ?
            ''', (nombre_producto, tipo_producto, formato))
            resultado = cursor.fetchone()
            conn.close()
            return resultado is not None
        except Exception as e:
            print(f"Error verificar_producto_existe: {e}")
            return False
    
    def obtener_tipos_por_producto(self, nombre_producto):
        """Obtiene tipos disponibles para un producto específico"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute('SELECT DISTINCT tipo_producto FROM config_productos WHERE nombre_producto = ?', (nombre_producto,))
            tipos = [row[0] for row in cursor.fetchall()]
            conn.close()
            return tipos
        except Exception as e:
            print(f"Error obtener_tipos_por_producto: {e}")
            return []
    
    def obtener_formatos_por_producto_tipo(self, nombre_producto, tipo_producto):
        """Obtiene formatos y precios para un producto y tipo específicos"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute('SELECT formato, precio FROM config_productos WHERE nombre_producto = ? AND tipo_producto = ?', 
                          (nombre_producto, tipo_producto))
            formatos = cursor.fetchall()
            conn.close()
            return formatos
        except Exception as e:
            print(f"Error obtener_formatos_por_producto_tipo: {e}")
            return []
    
    def obtener_precio(self, nombre_producto, tipo_producto, formato):
        """Obtiene el precio de un producto específico"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute('SELECT precio FROM config_productos WHERE nombre_producto = ? AND tipo_producto = ? AND formato = ?', 
                          (nombre_producto, tipo_producto, formato))
            resultado = cursor.fetchone()
            conn.close()
            return resultado[0] if resultado else 0
        except Exception as e:
            print(f"Error obtener_precio: {e}")
            return 0