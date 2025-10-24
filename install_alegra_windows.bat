@echo off
REM ============================================================
REM Script de Instalacion Automatica - Alegra MCP para Windows
REM ============================================================

echo.
echo ============================================================
echo   INSTALADOR ALEGRA MCP - Windows
echo ============================================================
echo.

REM Verificar Python
echo [1/6] Verificando Python...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    py --version >nul 2>&1
    if %errorlevel% neq 0 (
        echo.
        echo ERROR: Python no esta instalado
        echo.
        echo Por favor instala Python desde: https://www.python.org/downloads/
        echo IMPORTANTE: Marca la casilla "Add Python to PATH" durante la instalacion
        echo.
        pause
        exit /b 1
    ) else (
        set PYTHON_CMD=py
        echo OK - Python encontrado (usando 'py')
    )
) else (
    set PYTHON_CMD=python
    echo OK - Python encontrado (usando 'python')
)

REM Verificar que estamos en la carpeta correcta
echo.
echo [2/6] Verificando archivos...
if not exist "alegra_mcp_server.py" (
    echo.
    echo ERROR: No se encuentra alegra_mcp_server.py
    echo.
    echo Asegurate de ejecutar este script desde la carpeta alegra_mcp
    echo.
    pause
    exit /b 1
)
if not exist "requirements.txt" (
    echo ERROR: No se encuentra requirements.txt
    pause
    exit /b 1
)
echo OK - Archivos encontrados

REM Instalar dependencias
echo.
echo [3/6] Instalando dependencias...
%PYTHON_CMD% -m pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo.
    echo ERROR: No se pudieron instalar las dependencias
    pause
    exit /b 1
)
echo OK - Dependencias instaladas

REM Solicitar credenciales
echo.
echo [4/6] Configurando credenciales de Alegra...
echo.
echo Necesitas tus credenciales de Alegra:
echo   1. Ve a https://app.alegra.com
echo   2. Configuracion -^> API - Integraciones
echo   3. Copia tu email y token
echo.

set /p ALEGRA_EMAIL="Ingresa tu email de Alegra: "
set /p ALEGRA_TOKEN="Ingresa tu token API de Alegra: "

if "%ALEGRA_EMAIL%"=="" (
    echo ERROR: El email es requerido
    pause
    exit /b 1
)
if "%ALEGRA_TOKEN%"=="" (
    echo ERROR: El token es requerido
    pause
    exit /b 1
)

REM Crear archivo .env
echo ALEGRA_EMAIL=%ALEGRA_EMAIL%> .env
echo ALEGRA_TOKEN=%ALEGRA_TOKEN%>> .env
echo OK - Archivo .env creado

REM Probar conexion
echo.
echo [5/6] Probando conexion con Alegra...
%PYTHON_CMD% test_alegra_mcp.py
if %errorlevel% neq 0 (
    echo.
    echo ERROR: No se pudo conectar con Alegra
    echo Verifica que tus credenciales sean correctas
    pause
    exit /b 1
)

REM Configurar Claude Desktop
echo.
echo [6/6] Configurando Claude Desktop...

REM Obtener ruta actual
set CURRENT_DIR=%CD%
set SERVER_PATH=%CURRENT_DIR%\alegra_mcp_server.py

REM Escapar backslashes para JSON
set SERVER_PATH_JSON=%SERVER_PATH:\=\\%

REM Crear directorio de configuracion si no existe
if not exist "%APPDATA%\Claude" mkdir "%APPDATA%\Claude"

REM Crear configuracion
echo {> "%APPDATA%\Claude\claude_desktop_config.json"
echo   "mcpServers": {>> "%APPDATA%\Claude\claude_desktop_config.json"
echo     "alegra": {>> "%APPDATA%\Claude\claude_desktop_config.json"
echo       "command": "%PYTHON_CMD%",>> "%APPDATA%\Claude\claude_desktop_config.json"
echo       "args": ["%SERVER_PATH_JSON%"],>> "%APPDATA%\Claude\claude_desktop_config.json"
echo       "env": {>> "%APPDATA%\Claude\claude_desktop_config.json"
echo         "ALEGRA_EMAIL": "%ALEGRA_EMAIL%",>> "%APPDATA%\Claude\claude_desktop_config.json"
echo         "ALEGRA_TOKEN": "%ALEGRA_TOKEN%">> "%APPDATA%\Claude\claude_desktop_config.json"
echo       }>> "%APPDATA%\Claude\claude_desktop_config.json"
echo     }>> "%APPDATA%\Claude\claude_desktop_config.json"
echo   }>> "%APPDATA%\Claude\claude_desktop_config.json"
echo }>> "%APPDATA%\Claude\claude_desktop_config.json"

echo OK - Claude Desktop configurado

REM Resumen final
echo.
echo ============================================================
echo   INSTALACION COMPLETADA EXITOSAMENTE
echo ============================================================
echo.
echo El MCP de Alegra esta instalado y configurado.
echo.
echo IMPORTANTE: Reinicia Claude Desktop para aplicar los cambios
echo.
echo Configuracion guardada en:
echo   %APPDATA%\Claude\claude_desktop_config.json
echo.
echo Servidor MCP ubicado en:
echo   %SERVER_PATH%
echo.
echo Proximos pasos:
echo   1. Cierra completamente Claude Desktop
echo   2. Abre Claude Desktop de nuevo
echo   3. Prueba con: "Busca productos en Alegra"
echo.
echo ============================================================
echo.
pause
