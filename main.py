from data.crear_base_datos import crear_base_datos
from ventanas.ventana_inicio import VentanaInicio

def main():
    # Crear base de datos si no existe
    print("🔄 Inicializando base de datos...")
    if crear_base_datos():
        print("✅ Base de datos inicializada correctamente")
    else:
        print("❌ Error al inicializar base de datos")
        return
    
    # Crear y ejecutar ventana de inicio
    print("🚀 Iniciando aplicación...")
    app = VentanaInicio()
    print("✅ Aplicación iniciada correctamente")
    app.ventana.mainloop()

if __name__ == "__main__":
    main()