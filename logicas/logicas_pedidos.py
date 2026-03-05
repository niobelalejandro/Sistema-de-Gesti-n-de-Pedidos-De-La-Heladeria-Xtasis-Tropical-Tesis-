import sqlite3
import threading
from datetime import datetime, timedelta
from utils.utils_rutas import get_base_datos

class LogicaPedidos:
    """Lógica de pedidos con caché automática de productos y validaciones"""
    
    def __init__(self):
        self.ruta_db = get_base_datos()
        self._cache_productos = {}
        self._cache_tipos = {}
        self._cache_formatos = {}
        self._cache_lock = threading.Lock()
        self._ultima_actualizacion = 0
        self._tiempo_cache = 1  # 1 segundo de caché
    
    def _get_connection(self):
        """Obtiene conexión a la base de datos"""
        return sqlite3.connect(self.ruta_db)
    
    def _actualizar_cache_si_es_necesario(self):
        """Actualiza la caché si ha pasado el tiempo de expiración"""
        import time
        tiempo_actual = time.time()
        
        if tiempo_actual - self._ultima_actualizacion > self._tiempo_cache:
            self._cargar_productos_en_cache()
    
    def _cargar_productos_en_cache(self):
        """Carga todos los productos activos en la caché"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, nombre_producto, tipo_producto, formato, precio 
                FROM config_productos 
                WHERE activo = 1 
                ORDER BY nombre_producto, tipo_producto, formato
            ''')
            productos = cursor.fetchall()
            conn.close()
            
            with self._cache_lock:
                # Limpiar caches
                self._cache_productos = {}
                self._cache_tipos = {}
                self._cache_formatos = {}
                
                # Organizar productos en estructuras de caché
                for producto in productos:
                    id_prod, nombre, tipo, formato, precio = producto
                    
                    # Agrupar por nombre
                    if nombre not in self._cache_productos:
                        self._cache_productos[nombre] = {
                            'id': id_prod,
                            'tipos': set(),
                            'formatos_por_tipo': {}
                        }
                    
                    # Agregar tipo
                    self._cache_productos[nombre]['tipos'].add(tipo)
                    
                    # Agregar formato por tipo
                    if tipo not in self._cache_productos[nombre]['formatos_por_tipo']:
                        self._cache_productos[nombre]['formatos_por_tipo'][tipo] = []
                    
                    self._cache_productos[nombre]['formatos_por_tipo'][tipo].append({
                        'formato': formato,
                        'precio': precio,
                        'id': id_prod
                    })
                
                # Actualizar timestamp
                import time
                self._ultima_actualizacion = time.time()
            
            return True
        except Exception as e:
            print(f"Error cargando productos en caché: {e}")
            return False
    
    # ============================================================================
    # CONSULTAS DE PRODUCTOS CON CACHÉ AUTOMÁTICA
    # ============================================================================
    
    def obtener_productos(self):
        """Obtiene todos los productos activos usando caché"""
        self._actualizar_cache_si_es_necesario()
        
        with self._cache_lock:
            if not self._cache_productos:
                self._cargar_productos_en_cache()
            
            return sorted(list(self._cache_productos.keys()))
    
    def obtener_tipos_por_producto(self, nombre_producto):
        """Obtiene tipos disponibles para un producto específico usando caché"""
        self._actualizar_cache_si_es_necesario()
        
        with self._cache_lock:
            if nombre_producto in self._cache_productos:
                return sorted(list(self._cache_productos[nombre_producto]['tipos']))
            return []
    
    def obtener_formatos_por_producto_tipo(self, nombre_producto, tipo_producto):
        """Obtiene formatos y precios usando caché"""
        self._actualizar_cache_si_es_necesario()
        
        with self._cache_lock:
            if (nombre_producto in self._cache_productos and 
                tipo_producto in self._cache_productos[nombre_producto]['formatos_por_tipo']):
                
                formatos_data = self._cache_productos[nombre_producto]['formatos_por_tipo'][tipo_producto]
                return [(item['formato'], item['precio']) for item in formatos_data]
            
            return []
    
    def obtener_precio(self, nombre_producto, tipo_producto, formato):
        """Obtiene el precio de un producto específico usando caché"""
        self._actualizar_cache_si_es_necesario()
        
        with self._cache_lock:
            if (nombre_producto in self._cache_productos and 
                tipo_producto in self._cache_productos[nombre_producto]['formatos_por_tipo']):
                
                formatos_data = self._cache_productos[nombre_producto]['formatos_por_tipo'][tipo_producto]
                for item in formatos_data:
                    if item['formato'] == formato:
                        return item['precio']
            
            return 0
    
    # ============================================================================
    # VALIDACIONES
    # ============================================================================
    
    def validar_codigo_cliente(self, codigo):
        """Valida que el código sea numérico y de máximo 6 dígitos"""
        if not codigo:
            return True, ""
        
        if not codigo.isdigit():
            return False, "El código debe contener solo números"
        
        if len(codigo) > 6:
            return False, "El código no puede tener más de 6 dígitos"
        
        return True, ""
    
    def validar_cantidad(self, cantidad):
        """Valida que la cantidad sea un número entero positivo"""
        if not cantidad:
            return False, "La cantidad es obligatoria"
        
        try:
            cant = int(cantidad)
            if cant <= 0:
                return False, "La cantidad debe ser mayor a 0"
            return True, ""
        except:
            return False, "La cantidad debe ser un número válido"
    
    def validar_telefono(self, telefono):
        """Valida que el teléfono contenga solo números"""
        if not telefono:
            return True, ""  # Teléfono no es obligatorio
        
        if not telefono.isdigit():
            return False, "El teléfono debe contener solo números"
        
        if len(telefono) < 7:
            return False, "El teléfono debe tener al menos 7 dígitos"
        
        return True, ""
    
    def validar_unidades_transferencia(self, unidades, metodo_pago):
        """Valida las unidades por transferencia según el método de pago"""
        # SOLO validar si es "Mitad Efectivo y Mitad Transferencia"
        if metodo_pago == 'Mitad Efectivo y Mitad Transferencia':
            if not unidades:
                return False, "Debe ingresar las unidades por transferencia (50%)"
            
            try:
                unidades_int = int(unidades)
                if unidades_int <= 0:
                    return False, "Las unidades por transferencia deben ser mayores a 0"
                return True, ""
            except ValueError:
                return False, "Las unidades por transferencia deben ser un número válido"
        
        # Para "Transferencia" y "Efectivo" NO se valida
        return True, ""
    
    def validar_datos_cliente(self, nombre, telefono, tipo_cliente, codigo_cliente):
        """Valida los datos del cliente en la pestaña 1"""
        errores = []
        
        if not nombre:
            errores.append("Por favor, ingrese el nombre del cliente")
        
        if telefono:
            valido, mensaje = self.validar_telefono(telefono)
            if not valido:
                errores.append(mensaje)
        
        if tipo_cliente == "Contrato" and codigo_cliente:
            valido, mensaje = self.validar_codigo_cliente(codigo_cliente)
            if not valido:
                errores.append(mensaje)
        
        return errores
    
    def validar_metodo_pago(self, metodo_pago, unidades_transferencia):
        """Valida el método de pago y unidades por transferencia"""
        errores = []
        
        if not metodo_pago:
            errores.append("Seleccione un método de pago")
        else:
            # SOLO validar unidades si es "Mitad Efectivo y Mitad Transferencia"
            if metodo_pago == 'Mitad Efectivo y Mitad Transferencia':
                valido, mensaje = self.validar_unidades_transferencia(unidades_transferencia, metodo_pago)
                if not valido:
                    errores.append(mensaje)
            # Para "Transferencia" y "Efectivo" NO se valida
        
        return errores
    
    def validar_items_pedido(self, items_pedido):
        """Valida que haya al menos un item en el pedido"""
        errores = []
        
        if not items_pedido:
            errores.append("Debe agregar al menos un producto al pedido")
        
        return errores
    
    # ============================================================================
    # OPERACIONES CON BASE DE DATOS
    # ============================================================================
    
    def guardar_cliente(self, datos_cliente):
        """Guarda un nuevo cliente en la base de datos"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            # Verificar si el cliente ya existe
            cursor.execute('''
                SELECT id FROM clientes 
                WHERE nombre_completo = ? AND telefono = ?
            ''', (datos_cliente['nombre_completo'], datos_cliente.get('telefono', '')))
            
            cliente_existente = cursor.fetchone()
            
            if cliente_existente:
                # Si el cliente ya existe, actualizarlo
                cursor.execute('''
                    UPDATE clientes SET
                        tipo_cliente = ?,
                        numero_contrato = ?,
                        codigo_cliente = ?,
                        direccion = ?
                    WHERE id = ?
                ''', (
                    datos_cliente['tipo_cliente'],
                    datos_cliente['numero_contrato'],
                    datos_cliente['codigo_cliente'],
                    datos_cliente['direccion'],
                    cliente_existente[0]
                ))
                cliente_id = cliente_existente[0]
            else:
                # Si no existe, insertarlo
                cursor.execute('''
                    INSERT INTO clientes (nombre_completo, telefono, tipo_cliente, numero_contrato, codigo_cliente, direccion)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (
                    datos_cliente['nombre_completo'],
                    datos_cliente.get('telefono', ''),
                    datos_cliente['tipo_cliente'],
                    datos_cliente['numero_contrato'],
                    datos_cliente['codigo_cliente'],
                    datos_cliente['direccion']
                ))
                cliente_id = cursor.lastrowid
            
            conn.commit()
            conn.close()
            return cliente_id
        except Exception as e:
            print(f"Error guardar_cliente: {e}")
            return None
    
    def guardar_pedido_completo(self, datos_pedido):
        """Guarda un pedido completo con todos sus items"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            # 1. Guardar cliente
            cliente_id = self.guardar_cliente(datos_pedido['cliente'])
            if not cliente_id:
                return False
            
            # 2. Guardar pedido principal
            cursor.execute('''
                INSERT INTO pedidos (cliente_id, fecha_solicitud, fecha_entrega, metodo_pago, unidades_transferencia, total_pedido, notas)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                cliente_id,
                datos_pedido['fecha_solicitud'],
                datos_pedido['fecha_entrega'],
                datos_pedido['metodo_pago'],
                datos_pedido.get('unidades_transferencia', ''),
                datos_pedido['total_pedido'],
                datos_pedido.get('notas', '')
            ))
            
            pedido_id = cursor.lastrowid
            
            # 3. Guardar items del pedido
            for item in datos_pedido['items']:
                cursor.execute('''
                    INSERT INTO pedido_items (pedido_id, nombre_producto, tipo_producto, formato, cantidad, sabor, precio_unitario, subtotal)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    pedido_id,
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
            return pedido_id  # Devolver el ID del pedido creado
        except Exception as e:
            print(f"Error guardar_pedido_completo: {e}")
            return False
    
    def actualizar_pedido_completo(self, pedido_id, datos_pedido):
        """Actualiza un pedido existente con todos sus items"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            # 1. Obtener cliente_id actual del pedido
            cursor.execute('SELECT cliente_id FROM pedidos WHERE id = ?', (pedido_id,))
            resultado = cursor.fetchone()
            if not resultado:
                conn.close()
                return False
            
            cliente_id = resultado[0]
            
            # 2. Actualizar datos del cliente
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
                datos_pedido['cliente'].get('telefono', ''),
                datos_pedido['cliente']['tipo_cliente'],
                datos_pedido['cliente']['numero_contrato'],
                datos_pedido['cliente']['codigo_cliente'],
                datos_pedido['cliente']['direccion'],
                cliente_id
            ))
            
            # 3. Actualizar datos del pedido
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
                pedido_id
            ))
            
            # 4. Eliminar items antiguos del pedido
            cursor.execute('DELETE FROM pedido_items WHERE pedido_id = ?', (pedido_id,))
            
            # 5. Insertar nuevos items del pedido
            for item in datos_pedido['items']:
                cursor.execute('''
                    INSERT INTO pedido_items (pedido_id, nombre_producto, tipo_producto, formato, cantidad, sabor, precio_unitario, subtotal)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    pedido_id,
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
            print(f"Error actualizar_pedido_completo: {e}")
            return False
    
    def obtener_cliente_por_pedido_id(self, pedido_id):
        """Obtiene el ID del cliente asociado a un pedido"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute('SELECT cliente_id FROM pedidos WHERE id = ?', (pedido_id,))
            resultado = cursor.fetchone()
            conn.close()
            return resultado[0] if resultado else None
        except Exception as e:
            print(f"Error obtener_cliente_por_pedido_id: {e}")
            return None
    
    def obtener_datos_pedido_completo(self, pedido_id):
        """Obtiene todos los datos de un pedido (incluyendo cliente e items)"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            # Obtener datos del pedido y cliente
            cursor.execute('''
                SELECT 
                    p.id,
                    p.cliente_id,
                    c.nombre_completo,
                    c.telefono,
                    c.tipo_cliente,
                    c.numero_contrato,
                    c.codigo_cliente,
                    c.direccion,
                    p.fecha_solicitud,
                    p.fecha_entrega,
                    p.metodo_pago,
                    p.unidades_transferencia,
                    p.total_pedido,
                    p.notas
                FROM pedidos p
                JOIN clientes c ON p.cliente_id = c.id
                WHERE p.id = ?
            ''', (pedido_id,))
            
            pedido_datos = cursor.fetchone()
            
            if not pedido_datos:
                conn.close()
                return None
            
            # Obtener items del pedido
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
            
            # Organizar datos en un diccionario
            datos_completos = {
                'pedido_id': pedido_datos[0],
                'cliente_id': pedido_datos[1],
                'cliente': {
                    'nombre_completo': pedido_datos[2],
                    'telefono': pedido_datos[3],
                    'tipo_cliente': pedido_datos[4],
                    'numero_contrato': pedido_datos[5],
                    'codigo_cliente': pedido_datos[6],
                    'direccion': pedido_datos[7]
                },
                'fecha_solicitud': pedido_datos[8],
                'fecha_entrega': pedido_datos[9],
                'metodo_pago': pedido_datos[10],
                'unidades_transferencia': pedido_datos[11],
                'total_pedido': pedido_datos[12],
                'notas': pedido_datos[13],
                'items': []
            }
            
            # Convertir items a formato de diccionario
            for item in items:
                datos_completos['items'].append({
                    'nombre_producto': item[0],
                    'tipo_producto': item[1],
                    'formato': item[2],
                    'cantidad': item[3],
                    'sabor': item[4],
                    'precio_unitario': item[5],
                    'subtotal': item[6]
                })
            
            return datos_completos
            
        except Exception as e:
            print(f"Error obtener_datos_pedido_completo: {e}")
            return None
    
    def calcular_fecha_entrega(self, fecha_solicitud):
        """Calcula automáticamente la fecha de entrega (3 días después)"""
        try:
            fecha_obj = datetime.strptime(fecha_solicitud, '%Y-%m-%d')
            fecha_entrega = fecha_obj + timedelta(days=3)
            return fecha_entrega.strftime('%Y-%m-%d')
        except:
            return fecha_solicitud
    
    def eliminar_pedido(self, pedido_id):
        """Elimina un pedido y todos sus datos relacionados"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            # Obtener cliente_id antes de eliminar
            cursor.execute('SELECT cliente_id FROM pedidos WHERE id = ?', (pedido_id,))
            resultado = cursor.fetchone()
            
            if not resultado:
                conn.close()
                return False
            
            cliente_id = resultado[0]
            
            # Eliminar items del pedido
            cursor.execute('DELETE FROM pedido_items WHERE pedido_id = ?', (pedido_id,))
            
            # Eliminar el pedido
            cursor.execute('DELETE FROM pedidos WHERE id = ?', (pedido_id,))
            
            # Verificar si el cliente tiene otros pedidos
            cursor.execute('SELECT COUNT(*) FROM pedidos WHERE cliente_id = ?', (cliente_id,))
            count_pedidos = cursor.fetchone()[0]
            
            # Si el cliente no tiene más pedidos, eliminarlo también
            if count_pedidos == 0:
                cursor.execute('DELETE FROM clientes WHERE id = ?', (cliente_id,))
            
            conn.commit()
            conn.close()
            return True
            
        except Exception as e:
            print(f"Error eliminar_pedido: {e}")
            return False
    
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
    
    def obtener_cantidad_pedidos(self):
        """Obtiene la cantidad total de pedidos"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute('SELECT COUNT(*) FROM pedidos')
            resultado = cursor.fetchone()
            conn.close()
            return resultado[0] if resultado else 0
        except Exception as e:
            print(f"Error obtener_cantidad_pedidos: {e}")
            return 0
    
    def obtener_ultimos_pedidos(self, limite=10):
        """Obtiene los últimos pedidos registrados"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT 
                    p.id,
                    c.nombre_completo,
                    p.fecha_solicitud,
                    p.total_pedido,
                    p.metodo_pago
                FROM pedidos p
                JOIN clientes c ON p.cliente_id = c.id
                ORDER BY p.fecha_solicitud DESC, p.id DESC
                LIMIT ?
            ''', (limite,))
            
            pedidos = cursor.fetchall()
            conn.close()
            return pedidos
            
        except Exception as e:
            print(f"Error obtener_ultimos_pedidos: {e}")
            return []
    
    def buscar_pedidos_por_cliente(self, nombre_cliente):
        """Busca pedidos por nombre de cliente"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            nombre_busqueda = f"%{nombre_cliente}%"
            
            cursor.execute('''
                SELECT 
                    p.id,
                    c.nombre_completo,
                    p.fecha_solicitud,
                    p.total_pedido,
                    p.metodo_pago
                FROM pedidos p
                JOIN clientes c ON p.cliente_id = c.id
                WHERE c.nombre_completo LIKE ?
                ORDER BY p.fecha_solicitud DESC
            ''', (nombre_busqueda,))
            
            pedidos = cursor.fetchall()
            conn.close()
            return pedidos
            
        except Exception as e:
            print(f"Error buscar_pedidos_por_cliente: {e}")
            return []
    
    def obtener_pedidos_por_fecha(self, fecha_inicio, fecha_fin):
        """Obtiene pedidos dentro de un rango de fechas"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT 
                    p.id,
                    c.nombre_completo,
                    p.fecha_solicitud,
                    p.total_pedido,
                    p.metodo_pago
                FROM pedidos p
                JOIN clientes c ON p.cliente_id = c.id
                WHERE p.fecha_solicitud BETWEEN ? AND ?
                ORDER BY p.fecha_solicitud DESC
            ''', (fecha_inicio, fecha_fin))
            
            pedidos = cursor.fetchall()
            conn.close()
            return pedidos
            
        except Exception as e:
            print(f"Error obtener_pedidos_por_fecha: {e}")
            return []
    
    def obtener_productos_mas_vendidos(self, limite=10):
        """Obtiene los productos más vendidos"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT 
                    nombre_producto,
                    SUM(cantidad) as total_cantidad,
                    COUNT(*) as veces_vendido
                FROM pedido_items
                GROUP BY nombre_producto
                ORDER BY total_cantidad DESC
                LIMIT ?
            ''', (limite,))
            
            productos = cursor.fetchall()
            conn.close()
            return productos
            
        except Exception as e:
            print(f"Error obtener_productos_mas_vendidos: {e}")
            return []