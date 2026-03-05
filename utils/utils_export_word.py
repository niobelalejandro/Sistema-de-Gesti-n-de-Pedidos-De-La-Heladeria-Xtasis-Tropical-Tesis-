import os
import sys
from pathlib import Path
from datetime import datetime
# Nota: Para usar esta funcionalidad necesitarás instalar python-docx
# pip install python-docx

def obtener_ruta_exportaciones():
    """Obtiene la ruta de la carpeta exportaciones"""
    try:
        if getattr(sys, 'frozen', False):
            base_path = os.path.dirname(sys.executable)
        else:
            base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        
        carpeta_exportaciones = os.path.join(base_path, "EXPORTACIONES")
        if not os.path.exists(carpeta_exportaciones):
            os.makedirs(carpeta_exportaciones, exist_ok=True)
        
        return carpeta_exportaciones
    except Exception as e:
        print(f"Error obteniendo ruta exportaciones: {e}")
        return "EXPORTACIONES"

def exportar_pedido_word(datos_pedido):
    """
    Exporta el pedido a un documento Word organizado
    
    Args:
        datos_pedido: Diccionario con los datos del pedido
    
    Returns:
        str: Ruta del archivo creado o None si hay error
    """
    try:
        # Verificar si python-docx está disponible
        try:
            from docx import Document
            from docx.shared import Inches, Pt
            from docx.enum.text import WD_ALIGN_PARAGRAPH
            from docx.oxml.ns import qn
        except ImportError:
            print("❌ python-docx no está instalado. Instala con: pip install python-docx")
            return None
        
        # Crear documento
        doc = Document()
        
        # ============================================================================
        # CONFIGURACIÓN DE ESTILOS
        # ============================================================================
        style = doc.styles['Normal']
        style.font.name = 'Arial'
        style.font.size = Pt(10)
        
        # ============================================================================
        # ENCABEZADO DEL DOCUMENTO
        # ============================================================================
        # Título principal
        title = doc.add_heading('PEDIDO DE PRODUCTOS', 0)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # Información de fechas
        doc.add_paragraph(f"Fecha de Solicitud: {datos_pedido['fecha_solicitud']}")
        doc.add_paragraph(f"Fecha de Entrega: {datos_pedido['fecha_entrega']}")
        doc.add_paragraph("")  # Espacio
        
        # ============================================================================
        # INFORMACIÓN DEL CLIENTE
        # ============================================================================
        cliente_heading = doc.add_heading('INFORMACIÓN DEL CLIENTE', level=1)
        
        cliente_info = doc.add_paragraph()
        cliente_info.add_run("Nombre: ").bold = True
        cliente_info.add_run(f"{datos_pedido['cliente']['nombre_completo']}\n")
        
        if datos_pedido['cliente'].get('telefono'):
            cliente_info.add_run("Teléfono: ").bold = True
            cliente_info.add_run(f"{datos_pedido['cliente']['telefono']}\n")
        
        cliente_info.add_run("Tipo de Cliente: ").bold = True
        cliente_info.add_run(f"{datos_pedido['cliente']['tipo_cliente']}\n")
        
        if datos_pedido['cliente']['tipo_cliente'] == "Contrato":
            cliente_info.add_run("Número de Contrato: ").bold = True
            cliente_info.add_run(f"{datos_pedido['cliente']['numero_contrato']}\n")
            
            if datos_pedido['cliente'].get('codigo_cliente'):
                cliente_info.add_run("Código de Cliente: ").bold = True
                cliente_info.add_run(f"{datos_pedido['cliente']['codigo_cliente']}\n")
        
        if datos_pedido['cliente'].get('direccion'):
            cliente_info.add_run("Dirección: ").bold = True
            cliente_info.add_run(f"{datos_pedido['cliente']['direccion']}\n")
        
        doc.add_paragraph("")  # Espacio
        
        # ============================================================================
        # MÉTODO DE PAGO
        # ============================================================================
        pago_heading = doc.add_heading('MÉTODO DE PAGO', level=1)
        pago_info = doc.add_paragraph()
        pago_info.add_run("Método: ").bold = True
        pago_info.add_run(f"{datos_pedido['metodo_pago']}\n")
        
        if datos_pedido['metodo_pago'] == 'Mitad Efectivo y Mitad Transferencia':
            pago_info.add_run("Unidades por Transferencia: ").bold = True
            pago_info.add_run(f"{datos_pedido.get('unidades_transferencia', '')}\n")
        
        doc.add_paragraph("")  # Espacio
        
        # ============================================================================
        # TABLA DE ITEMS DEL PEDIDO
        # ============================================================================
        items_heading = doc.add_heading('ITEMS DEL PEDIDO', level=1)
        
        # Crear tabla
        table = doc.add_table(rows=1, cols=6)
        table.style = 'Table Grid'
        
        # Encabezados de la tabla
        hdr_cells = table.rows[0].cells
        headers = ['Producto', 'Tipo', 'Formato', 'Cantidad', 'Sabor', 'Subtotal']
        for i, header in enumerate(headers):
            hdr_cells[i].text = header
            # Hacer encabezados en negrita
            for paragraph in hdr_cells[i].paragraphs:
                for run in paragraph.runs:
                    run.bold = True
        
        # Agregar items a la tabla
        total_pedido = 0
        for item in datos_pedido['items']:
            row_cells = table.add_row().cells
            row_cells[0].text = item['nombre_producto']
            row_cells[1].text = item['tipo_producto']
            row_cells[2].text = item['formato']
            row_cells[3].text = str(item['cantidad'])
            row_cells[4].text = item['sabor'] or 'N/A'
            row_cells[5].text = f"${item['subtotal']:.2f}"
            total_pedido += item['subtotal']
        
        doc.add_paragraph("")  # Espacio
        
        # ============================================================================
        # RESUMEN DE FORMATOS Y TIPOS
        # ============================================================================
        resumen_heading = doc.add_heading('RESUMEN POR FORMATOS Y TIPOS', level=1)
        
        # Contar formatos por tipo
        formato_counts = {}
        for item in datos_pedido['items']:
            key = (item['formato'], item['tipo_producto'])
            if key not in formato_counts:
                formato_counts[key] = 0
            formato_counts[key] += item['cantidad']
        
        # Crear tabla de resumen
        if formato_counts:
            resumen_table = doc.add_table(rows=1, cols=3)
            resumen_table.style = 'Table Grid'
            
            # Encabezados resumen
            hdr_cells = resumen_table.rows[0].cells
            resumen_headers = ['Formato', 'Tipo', 'Cantidad Total']
            for i, header in enumerate(resumen_headers):
                hdr_cells[i].text = header
                for paragraph in hdr_cells[i].paragraphs:
                    for run in paragraph.runs:
                        run.bold = True
            
            # Agregar datos al resumen
            for (formato, tipo), cantidad in sorted(formato_counts.items()):
                row_cells = resumen_table.add_row().cells
                row_cells[0].text = formato
                row_cells[1].text = tipo
                row_cells[2].text = str(cantidad)
        
        doc.add_paragraph("")  # Espacio
        
        # ============================================================================
        # TOTAL DEL PEDIDO
        # ============================================================================
        total_paragraph = doc.add_paragraph()
        total_paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        total_run = total_paragraph.add_run(f"TOTAL DEL PEDIDO: ${total_pedido:.2f}")
        total_run.bold = True
        total_run.font.size = Pt(12)
        
        # ============================================================================
        # NOTAS
        # ============================================================================
        if datos_pedido.get('notas'):
            notas_heading = doc.add_heading('NOTAS/COMENTARIOS', level=1)
            doc.add_paragraph(datos_pedido['notas'])
        
        # ============================================================================
        # GUARDAR DOCUMENTO
        # ============================================================================
        # Generar nombre del archivo
        nombre_cliente = datos_pedido['cliente']['nombre_completo'].replace('/', '_').replace('\\', '_')
        fecha_actual = datetime.now().strftime("%Y%m%d_%H%M%S")
        nombre_archivo = f"Pedido_{nombre_cliente}_{fecha_actual}.docx"
        
        ruta_exportaciones = obtener_ruta_exportaciones()
        ruta_completa = os.path.join(ruta_exportaciones, nombre_archivo)
        
        doc.save(ruta_completa)
        
        print(f"✅ Documento exportado: {ruta_completa}")
        return ruta_completa
        
    except Exception as e:
        print(f"❌ Error al exportar a Word: {e}")
        return None

# Función alternativa si no hay python-docx
def exportar_pedido_txt(datos_pedido):
    """Exporta el pedido a un archivo de texto simple"""
    try:
        ruta_exportaciones = obtener_ruta_exportaciones()
        nombre_cliente = datos_pedido['cliente']['nombre_completo'].replace('/', '_').replace('\\', '_')
        fecha_actual = datetime.now().strftime("%Y%m%d_%H%M%S")
        nombre_archivo = f"Pedido_{nombre_cliente}_{fecha_actual}.txt"
        ruta_completa = os.path.join(ruta_exportaciones, nombre_archivo)
        
        with open(ruta_completa, 'w', encoding='utf-8') as f:
            f.write("=" * 50 + "\n")
            f.write("         PEDIDO DE PRODUCTOS\n")
            f.write("=" * 50 + "\n\n")
            
            # Información del cliente
            f.write("INFORMACIÓN DEL CLIENTE:\n")
            f.write("-" * 30 + "\n")
            f.write(f"Nombre: {datos_pedido['cliente']['nombre_completo']}\n")
            if datos_pedido['cliente'].get('telefono'):
                f.write(f"Teléfono: {datos_pedido['cliente']['telefono']}\n")
            f.write(f"Tipo de Cliente: {datos_pedido['cliente']['tipo_cliente']}\n")
            
            if datos_pedido['cliente']['tipo_cliente'] == "Contrato":
                f.write(f"Número de Contrato: {datos_pedido['cliente']['numero_contrato']}\n")
                if datos_pedido['cliente'].get('codigo_cliente'):
                    f.write(f"Código de Cliente: {datos_pedido['cliente']['codigo_cliente']}\n")
            
            if datos_pedido['cliente'].get('direccion'):
                f.write(f"Dirección: {datos_pedido['cliente']['direccion']}\n")
            
            f.write(f"\nFechas:\n")
            f.write(f"- Solicitud: {datos_pedido['fecha_solicitud']}\n")
            f.write(f"- Entrega: {datos_pedido['fecha_entrega']}\n")
            
            f.write(f"\nMétodo de Pago: {datos_pedido['metodo_pago']}\n")
            if datos_pedido['metodo_pago'] == 'Mitad Efectivo y Mitad Transferencia':
                f.write(f"Unidades Transferencia: {datos_pedido.get('unidades_transferencia', '')}\n")
            
            # Items del pedido
            f.write("\n" + "=" * 50 + "\n")
            f.write("ITEMS DEL PEDIDO:\n")
            f.write("=" * 50 + "\n")
            
            total_pedido = 0
            for i, item in enumerate(datos_pedido['items'], 1):
                f.write(f"\nItem {i}:\n")
                f.write(f"  Producto: {item['nombre_producto']}\n")
                f.write(f"  Tipo: {item['tipo_producto']}\n")
                f.write(f"  Formato: {item['formato']}\n")
                f.write(f"  Cantidad: {item['cantidad']}\n")
                f.write(f"  Sabor: {item['sabor'] or 'N/A'}\n")
                f.write(f"  Subtotal: ${item['subtotal']:.2f}\n")
                total_pedido += item['subtotal']
            
            # Resumen
            f.write("\n" + "=" * 50 + "\n")
            f.write("RESUMEN:\n")
            f.write("=" * 50 + "\n")
            f.write(f"TOTAL DEL PEDIDO: ${total_pedido:.2f}\n")
            
            if datos_pedido.get('notas'):
                f.write(f"\nNOTAS:\n{datos_pedido['notas']}\n")
        
        print(f"✅ Documento TXT exportado: {ruta_completa}")
        return ruta_completa
        
    except Exception as e:
        print(f"❌ Error al exportar a TXT: {e}")
        return None