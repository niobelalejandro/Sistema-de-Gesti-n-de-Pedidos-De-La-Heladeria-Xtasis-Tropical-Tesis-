import sqlite3
from utils.utils_rutas import get_base_datos

class LogicaClientes:
    """Lógica para la consulta de clientes"""
    
    def __init__(self):
        self.ruta_db = get_base_datos()
    
    def _get_connection(self, timeout=10):
        """Obtiene conexión a la base de datos con timeout para evitar bloqueos"""
        return sqlite3.connect(self.ruta_db, timeout=timeout)
    
    def obtener_clientes_ordenados(self, criterio="pedidos_desc"):
        """Obtiene todos los clientes con estadísticas y ordenados según criterio"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            # Obtener clientes con estadísticas de pedidos
            query = '''
                SELECT 
                    c.id,
                    c.nombre_completo as nombre,
                    c.tipo_cliente,
                    c.numero_contrato,
                    c.telefono,
                    c.codigo_cliente as codigo,
                    MAX(p.fecha_solicitud) as ultima_solicitud,
                    MAX(p.fecha_entrega) as ultima_entrega,
                    COALESCE(SUM(p.total_pedido), 0) as total_gastado,
                    COALESCE(COUNT(p.id), 0) as cantidad_pedidos
                FROM clientes c
                LEFT JOIN pedidos p ON c.id = p.cliente_id
                GROUP BY c.id
            '''
            
            # Agregar ordenamiento según criterio
            if criterio == "pedidos_desc":
                query += " ORDER BY cantidad_pedidos DESC, total_gastado DESC"
            elif criterio == "pedidos_asc":
                query += " ORDER BY cantidad_pedidos ASC, total_gastado ASC"
            elif criterio == "monto_desc":
                query += " ORDER BY total_gastado DESC, cantidad_pedidos DESC"
            elif criterio == "monto_asc":
                query += " ORDER BY total_gastado ASC, cantidad_pedidos ASC"
            elif criterio == "nombre_asc":
                query += " ORDER BY c.nombre_completo ASC"
            elif criterio == "nombre_desc":
                query += " ORDER BY c.nombre_completo DESC"
            elif criterio == "fecha_desc":
                query += " ORDER BY MAX(p.fecha_solicitud) DESC NULLS LAST, c.id DESC"
            elif criterio == "fecha_asc":
                query += " ORDER BY MAX(p.fecha_solicitud) ASC NULLS LAST, c.id ASC"
            else:
                query += " ORDER BY cantidad_pedidos DESC, total_gastado DESC"
            
            cursor.execute(query)
            clientes = cursor.fetchall()
            conn.close()
            
            return clientes
            
        except Exception as e:
            print(f"Error obtener_clientes_ordenados: {e}")
            return []
    
    def buscar_clientes(self, texto_busqueda, campo="todos"):
        """Busca clientes por coincidencia en diferentes campos"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            texto_busqueda = f"%{texto_busqueda}%"
            
            # Construir consulta según el campo seleccionado
            if campo == "todos":
                query = '''
                    SELECT 
                        c.id,
                        c.nombre_completo as nombre,
                        c.tipo_cliente,
                        c.numero_contrato,
                        c.telefono,
                        c.codigo_cliente as codigo,
                        MAX(p.fecha_solicitud) as ultima_solicitud,
                        MAX(p.fecha_entrega) as ultima_entrega,
                        COALESCE(SUM(p.total_pedido), 0) as total_gastado,
                        COALESCE(COUNT(p.id), 0) as cantidad_pedidos
                    FROM clientes c
                    LEFT JOIN pedidos p ON c.id = p.cliente_id
                    WHERE 
                        c.nombre_completo LIKE ? OR
                        c.telefono LIKE ? OR
                        c.codigo_cliente LIKE ? OR
                        c.tipo_cliente LIKE ? OR
                        c.numero_contrato LIKE ?
                    GROUP BY c.id
                    ORDER BY c.nombre_completo ASC
                '''
                params = [texto_busqueda, texto_busqueda, texto_busqueda, 
                         texto_busqueda, texto_busqueda]
                
            elif campo == "nombre":
                query = '''
                    SELECT 
                        c.id,
                        c.nombre_completo as nombre,
                        c.tipo_cliente,
                        c.numero_contrato,
                        c.telefono,
                        c.codigo_cliente as codigo,
                        MAX(p.fecha_solicitud) as ultima_solicitud,
                        MAX(p.fecha_entrega) as ultima_entrega,
                        COALESCE(SUM(p.total_pedido), 0) as total_gastado,
                        COALESCE(COUNT(p.id), 0) as cantidad_pedidos
                    FROM clientes c
                    LEFT JOIN pedidos p ON c.id = p.cliente_id
                    WHERE c.nombre_completo LIKE ?
                    GROUP BY c.id
                    ORDER BY c.nombre_completo ASC
                '''
                params = [texto_busqueda]
                
            elif campo == "telefono":
                query = '''
                    SELECT 
                        c.id,
                        c.nombre_completo as nombre,
                        c.tipo_cliente,
                        c.numero_contrato,
                        c.telefono,
                        c.codigo_cliente as codigo,
                        MAX(p.fecha_solicitud) as ultima_solicitud,
                        MAX(p.fecha_entrega) as ultima_entrega,
                        COALESCE(SUM(p.total_pedido), 0) as total_gastado,
                        COALESCE(COUNT(p.id), 0) as cantidad_pedidos
                    FROM clientes c
                    LEFT JOIN pedidos p ON c.id = p.cliente_id
                    WHERE c.telefono LIKE ?
                    GROUP BY c.id
                    ORDER BY c.nombre_completo ASC
                '''
                params = [texto_busqueda]
                
            elif campo == "codigo":
                query = '''
                    SELECT 
                        c.id,
                        c.nombre_completo as nombre,
                        c.tipo_cliente,
                        c.numero_contrato,
                        c.telefono,
                        c.codigo_cliente as codigo,
                        MAX(p.fecha_solicitud) as ultima_solicitud,
                        MAX(p.fecha_entrega) as ultima_entrega,
                        COALESCE(SUM(p.total_pedido), 0) as total_gastado,
                        COALESCE(COUNT(p.id), 0) as cantidad_pedidos
                    FROM clientes c
                    LEFT JOIN pedidos p ON c.id = p.cliente_id
                    WHERE c.codigo_cliente LIKE ?
                    GROUP BY c.id
                    ORDER BY c.nombre_completo ASC
                '''
                params = [texto_busqueda]
                
            elif campo == "tipo_cliente":
                query = '''
                    SELECT 
                        c.id,
                        c.nombre_completo as nombre,
                        c.tipo_cliente,
                        c.numero_contrato,
                        c.telefono,
                        c.codigo_cliente as codigo,
                        MAX(p.fecha_solicitud) as ultima_solicitud,
                        MAX(p.fecha_entrega) as ultima_entrega,
                        COALESCE(SUM(p.total_pedido), 0) as total_gastado,
                        COALESCE(COUNT(p.id), 0) as cantidad_pedidos
                    FROM clientes c
                    LEFT JOIN pedidos p ON c.id = p.cliente_id
                    WHERE c.tipo_cliente LIKE ?
                    GROUP BY c.id
                    ORDER BY c.nombre_completo ASC
                '''
                params = [texto_busqueda]
            
            cursor.execute(query, params)
            resultados = cursor.fetchall()
            conn.close()
            
            return resultados
            
        except Exception as e:
            print(f"Error buscar_clientes: {e}")
            return []
    
    def obtener_cliente_por_id(self, cliente_id):
        """Obtiene un cliente específico por su ID"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT id, nombre_completo, tipo_cliente, numero_contrato, telefono, codigo_cliente
                FROM clientes 
                WHERE id = ?
            ''', (cliente_id,))
            
            cliente = cursor.fetchone()
            conn.close()
            return cliente
            
        except Exception as e:
            print(f"Error obtener_cliente_por_id: {e}")
            return None
    
    def obtener_id_por_nombre(self, nombre_cliente):
        """Obtiene el ID de un cliente por su nombre"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('SELECT id FROM clientes WHERE nombre_completo = ?', (nombre_cliente,))
            resultado = cursor.fetchone()
            conn.close()
            
            return resultado[0] if resultado else None
            
        except Exception as e:
            print(f"Error obtener_id_por_nombre: {e}")
            return None
    
    def eliminar_cliente(self, cliente_id):
        """Elimina un cliente y todos sus pedidos asociados"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            # Obtener información del cliente antes de eliminarlo (para mensajes)
            cursor.execute('SELECT nombre_completo FROM clientes WHERE id = ?', (cliente_id,))
            cliente = cursor.fetchone()
            
            if not cliente:
                conn.close()
                return False
            
            nombre_cliente = cliente[0]
            
            # Iniciar transacción
            cursor.execute("BEGIN TRANSACTION")
            
            try:
                # 1. Eliminar todos los pedidos del cliente
                cursor.execute("DELETE FROM pedidos WHERE cliente_id = ?", (cliente_id,))
                
                # 2. Eliminar el cliente
                cursor.execute("DELETE FROM clientes WHERE id = ?", (cliente_id,))
                
                # 3. Confirmar transacción
                conn.commit()
                conn.close()
                
                print(f"Cliente eliminado: {nombre_cliente} (ID: {cliente_id})")
                return True
                
            except Exception as e:
                # Revertir en caso de error
                conn.rollback()
                conn.close()
                print(f"Error en transacción al eliminar cliente {cliente_id}: {e}")
                return False
                
        except Exception as e:
            print(f"Error eliminar_cliente: {e}")
            return False
    
    def verificar_pedidos_activos(self, cliente_id):
        """Verifica si un cliente tiene pedidos activos"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT COUNT(*) 
                FROM pedidos 
                WHERE cliente_id = ? AND estado NOT IN ('entregado', 'cancelado')
            ''', (cliente_id,))
            
            resultado = cursor.fetchone()
            conn.close()
            
            return resultado[0] if resultado else 0
            
        except Exception as e:
            print(f"Error verificar_pedidos_activos: {e}")
            return 0
    
    def obtener_total_pedidos_cliente(self, cliente_id):
        """Obtiene el total de pedidos de un cliente específico"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('SELECT COUNT(*) FROM pedidos WHERE cliente_id = ?', (cliente_id,))
            resultado = cursor.fetchone()
            conn.close()
            
            return resultado[0] if resultado else 0
            
        except Exception as e:
            print(f"Error obtener_total_pedidos_cliente: {e}")
            return 0
    
    def obtener_total_pedidos(self):
        """Obtiene el total de pedidos registrados"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute('SELECT COUNT(*) FROM pedidos')
            resultado = cursor.fetchone()
            conn.close()
            return resultado[0] if resultado else 0
        except Exception as e:
            print(f"Error obtener_total_pedidos: {e}")
            return 0
    
    def obtener_total_montos(self):
        """Obtiene el total de montos de todos los pedidos"""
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
    
    def obtener_total_clientes(self):
        """Obtiene el total de clientes registrados"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute('SELECT COUNT(*) FROM clientes')
            resultado = cursor.fetchone()
            conn.close()
            return resultado[0] if resultado else 0
        except Exception as e:
            print(f"Error obtener_total_clientes: {e}")
            return 0
    
    def obtener_estadisticas_generales(self):
        """Obtiene estadísticas generales del sistema"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            estadisticas = {}
            
            # Total clientes
            cursor.execute('SELECT COUNT(*) FROM clientes')
            estadisticas['total_clientes'] = cursor.fetchone()[0] or 0
            
            # Total pedidos
            cursor.execute('SELECT COUNT(*) FROM pedidos')
            estadisticas['total_pedidos'] = cursor.fetchone()[0] or 0
            
            # Total monto
            cursor.execute('SELECT COALESCE(SUM(total_pedido), 0) FROM pedidos')
            estadisticas['total_monto'] = cursor.fetchone()[0] or 0.0
            
            # Cliente con más pedidos
            cursor.execute('''
                SELECT c.nombre_completo, COUNT(p.id) as total_pedidos
                FROM clientes c
                LEFT JOIN pedidos p ON c.id = p.cliente_id
                GROUP BY c.id
                ORDER BY total_pedidos DESC
                LIMIT 1
            ''')
            resultado = cursor.fetchone()
            if resultado:
                estadisticas['cliente_top'] = {
                    'nombre': resultado[0],
                    'pedidos': resultado[1] or 0
                }
            
            conn.close()
            return estadisticas
            
        except Exception as e:
            print(f"Error obtener_estadisticas_generales: {e}")
            return {}