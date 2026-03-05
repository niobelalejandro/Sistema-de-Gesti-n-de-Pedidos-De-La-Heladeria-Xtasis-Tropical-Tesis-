import sqlite3
from datetime import datetime, timedelta
from utils.utils_rutas import get_base_datos

class LogicaHistorial:
    
    def __init__(self):
        self.ruta_db = get_base_datos()
    
    def _get_connection(self, timeout=10):
        return sqlite3.connect(self.ruta_db, timeout=timeout)
    
    def obtener_pedidos_ordenados(self, criterio="fecha_desc"):
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            query = '''
                SELECT 
                    p.id,
                    c.nombre_completo as cliente,
                    c.telefono,
                    p.fecha_solicitud,
                    p.fecha_entrega,
                    p.metodo_pago,
                    p.total_pedido,
                    p.unidades_transferencia,
                    p.notas,
                    CASE 
                        WHEN date(p.fecha_entrega) < date('now') THEN 
                            CAST((julianday('now') - julianday(p.fecha_entrega)) AS INTEGER)
                        ELSE 0
                    END as dias_atraso
                FROM pedidos p
                JOIN clientes c ON p.cliente_id = c.id
                WHERE 1=1
            '''
            
            if criterio == "fecha_desc":
                query += " ORDER BY p.fecha_solicitud DESC, p.id DESC"
            elif criterio == "fecha_asc":
                query += " ORDER BY p.fecha_solicitud ASC, p.id ASC"
            elif criterio == "monto_desc":
                query += " ORDER BY p.total_pedido DESC, p.fecha_solicitud DESC"
            elif criterio == "monto_asc":
                query += " ORDER BY p.total_pedido ASC, p.fecha_solicitud ASC"
            elif criterio == "cliente_asc":
                query += " ORDER BY c.nombre_completo ASC, p.fecha_solicitud DESC"
            elif criterio == "cliente_desc":
                query += " ORDER BY c.nombre_completo DESC, p.fecha_solicitud DESC"
            elif criterio == "atraso_desc":
                query += " ORDER BY dias_atraso DESC, p.fecha_solicitud DESC"
            elif criterio == "atraso_asc":
                query += " ORDER BY dias_atraso ASC, p.fecha_solicitud DESC"
            else:
                query += " ORDER BY p.fecha_solicitud DESC, p.id DESC"
            
            cursor.execute(query)
            pedidos = cursor.fetchall()
            conn.close()
            
            return pedidos
            
        except Exception as e:
            print(f"Error obtener_pedidos_ordenados: {e}")
            return []
    
    def buscar_pedidos(self, texto_busqueda, campo="todos"):
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            texto_busqueda = f"%{texto_busqueda}%"
            
            query = '''
                SELECT 
                    p.id,
                    c.nombre_completo as cliente,
                    c.telefono,
                    p.fecha_solicitud,
                    p.fecha_entrega,
                    p.metodo_pago,
                    p.total_pedido,
                    p.unidades_transferencia,
                    p.notas,
                    CASE 
                        WHEN date(p.fecha_entrega) < date('now') THEN 
                            CAST((julianday('now') - julianday(p.fecha_entrega)) AS INTEGER)
                        ELSE 0
                    END as dias_atraso
                FROM pedidos p
                JOIN clientes c ON p.cliente_id = c.id
                WHERE 1=1
            '''
            
            if campo == "todos":
                query += '''
                    AND (
                        c.nombre_completo LIKE ? OR
                        c.telefono LIKE ? OR
                        CAST(p.id AS TEXT) LIKE ? OR
                        p.metodo_pago LIKE ? OR
                        p.notas LIKE ?
                    )
                '''
                params = [texto_busqueda, texto_busqueda, texto_busqueda, 
                         texto_busqueda, texto_busqueda]
                
            elif campo == "cliente":
                query += " AND c.nombre_completo LIKE ?"
                params = [texto_busqueda]
                
            elif campo == "telefono":
                query += " AND c.telefono LIKE ?"
                params = [texto_busqueda]
                
            elif campo == "id_pedido":
                query += " AND CAST(p.id AS TEXT) LIKE ?"
                params = [texto_busqueda]
                
            elif campo == "dias_atraso":
                try:
                    dias = int(texto_busqueda.replace('%', ''))
                    query += " AND CAST((julianday('now') - julianday(p.fecha_entrega)) AS INTEGER) >= ?"
                    params = [dias]
                except:
                    query += " AND 1=0"
                    params = []
            else:
                query += '''
                    AND (
                        c.nombre_completo LIKE ? OR
                        c.telefono LIKE ? OR
                        CAST(p.id AS TEXT) LIKE ? OR
                        p.metodo_pago LIKE ? OR
                        p.notas LIKE ?
                    )
                '''
                params = [texto_busqueda, texto_busqueda, texto_busqueda, 
                         texto_busqueda, texto_busqueda]
            
            query += " ORDER BY p.fecha_solicitud DESC"
            
            cursor.execute(query, params)
            resultados = cursor.fetchall()
            conn.close()
            
            return resultados
            
        except Exception as e:
            print(f"Error buscar_pedidos: {e}")
            return []
    
    def obtener_pedido_por_id(self, pedido_id):
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT 
                    p.id,
                    c.nombre_completo,
                    c.telefono,
                    p.fecha_solicitud,
                    p.fecha_entrega,
                    p.metodo_pago,
                    p.total_pedido,
                    p.unidades_transferencia,
                    p.notas
                FROM pedidos p
                JOIN clientes c ON p.cliente_id = c.id
                WHERE p.id = ?
            ''', (pedido_id,))
            
            pedido = cursor.fetchone()
            conn.close()
            return pedido
            
        except Exception as e:
            print(f"Error obtener_pedido_por_id: {e}")
            return None
    
    def obtener_items_pedido(self, pedido_id):
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT 
                    nombre_producto,
                    tipo_producto,
                    formato,
                    cantidad,
                    sabor,
                    precio_unitario,
                    subtotal
                FROM pedido_items
                WHERE pedido_id = ?
                ORDER BY id
            ''', (pedido_id,))
            
            items = cursor.fetchall()
            conn.close()
            return items
            
        except Exception as e:
            print(f"Error obtener_items_pedido: {e}")
            return []
    
    def eliminar_pedido(self, pedido_id):
        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('DELETE FROM pedido_items WHERE pedido_id = ?', (pedido_id,))
            
            cursor.execute('SELECT cliente_id FROM pedidos WHERE id = ?', (pedido_id,))
            resultado = cursor.fetchone()
            
            cursor.execute('DELETE FROM pedidos WHERE id = ?', (pedido_id,))
            
            if resultado:
                cliente_id = resultado[0]
                cursor.execute('SELECT COUNT(*) FROM pedidos WHERE cliente_id = ?', (cliente_id,))
                count = cursor.fetchone()[0]
                
                if count == 0:
                    cursor.execute('DELETE FROM clientes WHERE id = ?', (cliente_id,))
            
            conn.commit()
            eliminado = cursor.rowcount > 0
            conn.close()
            
            return eliminado
            
        except Exception as e:
            print(f"Error eliminar_pedido: {e}")
            if conn:
                conn.rollback()
                conn.close()
            return False
    
    def obtener_total_montos(self):
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute('SELECT COALESCE(SUM(total_pedido), 0) FROM pedidos')
            resultado = cursor.fetchone()
            conn.close()
            return resultado[0] if resultado else 0
        except Exception as e:
            print(f"Error obtener_total_montos: {e}")
            return 0
    
    def obtener_pedidos_atrasados(self):
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                SELECT COUNT(*) 
                FROM pedidos 
                WHERE date(fecha_entrega) < date('now')
            ''')
            resultado = cursor.fetchone()
            conn.close()
            return resultado[0] if resultado else 0
        except Exception as e:
            print(f"Error obtener_pedidos_atrasados: {e}")
            return 0