#!/usr/bin/env python3
"""
Script de instalación y configuración automatizada para Alegra MCP
"""

import os
import sys
import json
import platform
from pathlib import Path

def print_header(text):
    print("\n" + "="*60)
    print(f"  {text}")
    print("="*60)

def print_step(step, text):
    print(f"\n[PASO {step}] {text}")

def print_success(text):
    print(f"✅ {text}")

def print_error(text):
    print(f"❌ {text}")

def print_warning(text):
    print(f"⚠️  {text}")

def get_config_path():
    """Determina la ruta del archivo de configuración de Claude Desktop"""
    system = platform.system()
    
    if system == "Darwin":  # macOS
        return Path.home() / "Library/Application Support/Claude/claude_desktop_config.json"
    elif system == "Windows":
        return Path(os.getenv("APPDATA")) / "Claude/claude_desktop_config.json"
    elif system == "Linux":
        return Path.home() / ".config/Claude/claude_desktop_config.json"
    else:
        return None

def check_python_version():
    """Verifica la versión de Python"""
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print_success(f"Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print_error(f"Python {version.major}.{version.minor} no es compatible. Se requiere Python 3.8+")
        return False

def install_dependencies():
    """Instala las dependencias del requirements.txt"""
    print_step(1, "Instalando dependencias...")
    
    try:
        import subprocess
        result = subprocess.run(
            [sys.executable, "-m", "pip", "install", "-r", "requirements.txt"],
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            print_success("Dependencias instaladas correctamente")
            return True
        else:
            print_error("Error al instalar dependencias")
            print(result.stderr)
            return False
    except Exception as e:
        print_error(f"Error: {str(e)}")
        return False

def create_env_file():
    """Crea el archivo .env con credenciales del usuario"""
    print_step(2, "Configurando credenciales de Alegra...")
    
    if os.path.exists(".env"):
        print_warning("El archivo .env ya existe")
        overwrite = input("¿Deseas sobrescribirlo? (s/n): ").lower()
        if overwrite != 's':
            print("Manteniendo archivo .env existente")
            return True
    
    print("\nNecesitas tus credenciales de Alegra:")
    print("  1. Ve a https://app.alegra.com")
    print("  2. Configuración -> API - Integraciones")
    print("  3. Copia tu email y token\n")
    
    email = input("Ingresa tu email de Alegra: ").strip()
    token = input("Ingresa tu token API de Alegra: ").strip()
    
    if not email or not token:
        print_error("Email y token son requeridos")
        return False
    
    try:
        with open(".env", "w") as f:
            f.write(f"ALEGRA_EMAIL={email}\n")
            f.write(f"ALEGRA_TOKEN={token}\n")
        
        print_success("Archivo .env creado correctamente")
        return True
    except Exception as e:
        print_error(f"Error al crear .env: {str(e)}")
        return False

def test_connection():
    """Prueba la conexión con Alegra"""
    print_step(3, "Probando conexión con Alegra...")
    
    try:
        import subprocess
        result = subprocess.run(
            [sys.executable, "test_alegra_mcp.py"],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        if "Authentication successful" in result.stdout:
            print_success("Conexión exitosa con Alegra")
            return True
        else:
            print_error("Falló la autenticación con Alegra")
            print(result.stdout)
            return False
    except Exception as e:
        print_error(f"Error al probar conexión: {str(e)}")
        return False

def configure_claude_desktop():
    """Configura Claude Desktop para usar el MCP"""
    print_step(4, "Configurando Claude Desktop...")
    
    config_path = get_config_path()
    
    if config_path is None:
        print_error("Sistema operativo no soportado")
        return False
    
    print(f"\nRuta de configuración: {config_path}")
    
    # Crear directorio si no existe
    config_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Ruta absoluta del servidor
    server_path = Path(__file__).parent.absolute() / "alegra_mcp_server.py"
    
    # Leer credenciales del .env
    email = ""
    token = ""
    
    if os.path.exists(".env"):
        with open(".env", "r") as f:
            for line in f:
                if line.startswith("ALEGRA_EMAIL="):
                    email = line.split("=", 1)[1].strip()
                elif line.startswith("ALEGRA_TOKEN="):
                    token = line.split("=", 1)[1].strip()
    
    # Configuración del MCP
    mcp_config = {
        "mcpServers": {
            "alegra": {
                "command": "python",
                "args": [str(server_path)],
                "env": {
                    "ALEGRA_EMAIL": email,
                    "ALEGRA_TOKEN": token
                }
            }
        }
    }
    
    # Leer configuración existente o crear nueva
    existing_config = {}
    if config_path.exists():
        try:
            with open(config_path, "r") as f:
                existing_config = json.load(f)
        except json.JSONDecodeError:
            print_warning("Archivo de configuración existente tiene formato inválido")
    
    # Actualizar o crear configuración
    if "mcpServers" not in existing_config:
        existing_config["mcpServers"] = {}
    
    existing_config["mcpServers"]["alegra"] = mcp_config["mcpServers"]["alegra"]
    
    # Guardar configuración
    try:
        with open(config_path, "w") as f:
            json.dump(existing_config, f, indent=2)
        
        print_success("Configuración de Claude Desktop actualizada")
        print(f"\n📝 Configuración guardada en: {config_path}")
        return True
    except Exception as e:
        print_error(f"Error al guardar configuración: {str(e)}")
        return False

def main():
    """Función principal de instalación"""
    print_header("🚀 INSTALADOR DE ALEGRA MCP SERVER")
    
    print("\nEste script te ayudará a instalar y configurar el MCP de Alegra.")
    print("El proceso incluye:")
    print("  1. Verificar Python y dependencias")
    print("  2. Configurar credenciales de Alegra")
    print("  3. Probar la conexión")
    print("  4. Configurar Claude Desktop")
    
    input("\nPresiona ENTER para continuar...")
    
    # Verificar Python
    print_header("Verificando Python")
    if not check_python_version():
        return 1
    
    # Instalar dependencias
    print_header("Instalación de Dependencias")
    if not install_dependencies():
        print_error("No se pudieron instalar las dependencias")
        return 1
    
    # Configurar .env
    print_header("Configuración de Credenciales")
    if not create_env_file():
        print_error("No se pudo configurar las credenciales")
        return 1
    
    # Probar conexión
    print_header("Prueba de Conexión")
    if not test_connection():
        print_error("No se pudo conectar con Alegra")
        print("\nVerifica que:")
        print("  - Tu email sea correcto")
        print("  - Tu token API sea válido")
        print("  - Tengas conexión a internet")
        return 1
    
    # Configurar Claude Desktop
    print_header("Configuración de Claude Desktop")
    configure = input("\n¿Deseas configurar Claude Desktop ahora? (s/n): ").lower()
    
    if configure == 's':
        if not configure_claude_desktop():
            print_error("No se pudo configurar Claude Desktop")
            print("\nPuedes configurarlo manualmente siguiendo INSTALACION.md")
        else:
            print_warning("\n⚠️  IMPORTANTE: Reinicia Claude Desktop para aplicar los cambios")
    else:
        print("\nPuedes configurar Claude Desktop más tarde siguiendo INSTALACION.md")
    
    # Resumen final
    print_header("✨ INSTALACIÓN COMPLETADA")
    print("\n✅ El MCP de Alegra está instalado y configurado")
    print("\n📚 Próximos pasos:")
    print("  1. Reinicia Claude Desktop (si lo configuraste)")
    print("  2. Busca el ícono de herramientas 🔧 en Claude")
    print("  3. Prueba con: 'Busca productos en Alegra'")
    print("\n📖 Documentación:")
    print("  - INSTALACION.md: Guía detallada de instalación")
    print("  - QUICK_START.md: Ejemplos rápidos de uso")
    print("  - README_ALEGRA_MCP.md: Documentación técnica completa")
    
    print("\n" + "="*60)
    print("  ¡Disfruta usando Alegra con Claude! 🎉")
    print("="*60 + "\n")
    
    return 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\n⚠️  Instalación cancelada por el usuario")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Error inesperado: {str(e)}")
        sys.exit(1)
