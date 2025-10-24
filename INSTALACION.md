# 🚀 Guía de Instalación - Alegra MCP Server

## 📝 Prerrequisitos

- Python 3.8 o superior
- Cuenta activa en Alegra
- Claude Desktop instalado (para la integración)

---

## 🔐 PASO 1: Obtener Credenciales de Alegra

1. Ve a: https://app.alegra.com
2. Inicia sesión
3. Clic en **"Configuración"** (arriba a la derecha)
4. Ve a **"API - Integraciones con otros sistemas"**
5. Copia:
   - ✅ Tu email de Alegra
   - ✅ Tu token API

---

## 💻 PASO 2: Instalar Dependencias

Abre una terminal en la carpeta del proyecto y ejecuta:

```bash
pip install -r requirements.txt
```

Esto instalará:
- mcp==1.0.8
- pydantic==2.5.0
- httpx==0.25.1
- python-dotenv==1.0.0

---

## 🔧 PASO 3: Configurar Credenciales

### Opción A: Archivo .env (Recomendado para desarrollo)

1. Crea un archivo llamado `.env` en la carpeta del proyecto
2. Agrega tus credenciales:

```bash
ALEGRA_EMAIL=tu-email@alegra.com
ALEGRA_TOKEN=tu-token-api-real
```

### Opción B: Variables de entorno del sistema

**En Windows (PowerShell):**
```powershell
$env:ALEGRA_EMAIL="tu-email@alegra.com"
$env:ALEGRA_TOKEN="tu-token-api"
```

**En macOS/Linux:**
```bash
export ALEGRA_EMAIL="tu-email@alegra.com"
export ALEGRA_TOKEN="tu-token-api"
```

---

## ✅ PASO 4: Probar la Instalación

Ejecuta el script de prueba:

```bash
python test_alegra_mcp.py
```

**Resultado esperado:**
```
✔ Authentication successful!
✔ Stock check successful
✔ Query successful
✔ All basic operations are working
```

**Si hay errores:**
- ❌ "Authentication failed" → Verifica email y token
- ❌ "Module not found" → Ejecuta `pip install -r requirements.txt`
- ❌ "Connection error" → Verifica tu conexión a internet

---

## 🔗 PASO 5: Integrar con Claude Desktop

### 5.1 Encuentra el archivo de configuración

**macOS:**
```
~/Library/Application Support/Claude/claude_desktop_config.json
```

**Windows:**
```
%APPDATA%\Claude\claude_desktop_config.json
```

**Linux:**
```
~/.config/Claude/claude_desktop_config.json
```

### 5.2 Edita la configuración

Abre el archivo `claude_desktop_config.json` y agrega:

```json
{
  "mcpServers": {
    "alegra": {
      "command": "python",
      "args": ["/RUTA/COMPLETA/A/alegra_mcp_server.py"],
      "env": {
        "ALEGRA_EMAIL": "tu-email@alegra.com",
        "ALEGRA_TOKEN": "tu-token-api-real"
      }
    }
  }
}
```

**⚠️ IMPORTANTE:** 
- Reemplaza `/RUTA/COMPLETA/A/` con la ruta absoluta donde guardaste el archivo
- En Windows usa barras invertidas dobles: `C:\\Users\\TuNombre\\alegra_mcp\\alegra_mcp_server.py`
- En macOS/Linux: `/Users/tunombre/alegra_mcp/alegra_mcp_server.py`

### 5.3 Reinicia Claude Desktop

1. Cierra completamente Claude Desktop
2. Abre nuevamente
3. Busca el ícono de herramientas 🔧 en la interfaz

---

## 🎯 PASO 6: ¡Úsalo!

Ahora puedes preguntarle a Claude cosas como:

**Buscar productos:**
- "Busca productos con la palabra 'laptop' en Alegra"
- "Muéstrame los primeros 10 productos de la categoría 5"

**Consultar inventario:**
- "¿Cuánto stock tengo del producto 123?"
- "Muéstrame productos con stock bajo"

**Actualizar precios:**
- "Actualiza el precio del producto 45 a $99.99"
- "Cambia el precio del producto 123 a $49.99"

**Consultas naturales:**
- "Muéstrame productos con menos de 5 unidades en stock"
- "¿Qué productos están en la categoría de electrónica?"

---

## 🔍 Verificar que funciona

En Claude Desktop, deberías ver:
1. Un ícono de herramientas 🔧 cuando escribes
2. Claude puede usar las herramientas de Alegra automáticamente
3. Las respuestas incluyen datos reales de tu cuenta

---

## 🆘 Solución de Problemas

### "No puedo encontrar claude_desktop_config.json"

**macOS:**
```bash
mkdir -p ~/Library/Application\ Support/Claude
touch ~/Library/Application\ Support/Claude/claude_desktop_config.json
```

**Windows:**
```powershell
New-Item -Path "$env:APPDATA\Claude" -ItemType Directory -Force
New-Item -Path "$env:APPDATA\Claude\claude_desktop_config.json" -ItemType File
```

### "Las herramientas no aparecen en Claude"

1. Verifica que la ruta al script sea absoluta y correcta
2. Reinicia Claude Desktop completamente
3. Revisa que las credenciales estén correctas en la config
4. Verifica que Python esté en el PATH del sistema

### "Authentication failed"

1. Ve a Alegra y verifica tus credenciales
2. Asegúrate de copiar el token completo
3. No agregues espacios ni comillas extras
4. Prueba primero con `python test_alegra_mcp.py`

### "Module not found"

```bash
# Reinstala las dependencias
pip install --upgrade -r requirements.txt
```

---

## 📚 Recursos Adicionales

- **Documentación de Alegra API:** https://developer.alegra.com
- **Documentación de MCP:** https://modelcontextprotocol.io
- **Quick Start:** Lee `QUICK_START.md` para ejemplos rápidos
- **Documentación técnica:** Lee `README_ALEGRA_MCP.md`

---

## 🔒 Seguridad

✅ **Buenas prácticas:**
- No compartas tu archivo `.env`
- No subas credenciales a repositorios públicos
- Mantén tu token API privado
- Audita los cambios de precio regularmente

⚠️ **Nota:** Las operaciones de lectura son seguras, pero los cambios de precio sí modifican datos en Alegra.

---

## ✨ ¡Listo!

Ya tienes el MCP de Alegra instalado y funcionando. Ahora puedes gestionar tu inventario usando lenguaje natural con Claude.

**Próximos pasos sugeridos:**
1. Prueba buscar algunos productos
2. Consulta el stock de productos específicos
3. Experimenta con consultas en lenguaje natural
4. Lee la documentación completa en README_ALEGRA_MCP.md

¡Disfruta usando Alegra con Claude! 🎉
