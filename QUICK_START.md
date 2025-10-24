# 🚀 Alegra MCP - Guía de Inicio Rápido

## ¿Qué es esto?

Un **Model Context Protocol (MCP) server** que permite a Claude interactuar con tu cuenta de Alegra de forma natural. Puedes:

✅ Buscar productos por nombre, referencia o categoría  
✅ Consultar inventario con lenguaje natural ("muestra productos con stock bajo")  
✅ Actualizar precios rápidamente  
✅ Ver detalles de stock por bodega  

---

## ⚡ Instalación en 5 minutos

### 1️⃣ Obtén tus credenciales de Alegra

```
1. Ve a https://app.alegra.com
2. Click en "Configuración" (arriba a la derecha)
3. Ve a "API - Integraciones con otros sistemas"
4. Copia tu correo y token API
```

### 2️⃣ Instala las dependencias

```bash
pip install -r requirements.txt
```

### 3️⃣ Configura las variables de entorno

Crea un archivo `.env`:

```bash
ALEGRA_EMAIL=tu-email@example.com
ALEGRA_TOKEN=tu-token-api-aqui
```

O establece variables de entorno:

```bash
export ALEGRA_EMAIL="tu-email@example.com"
export ALEGRA_TOKEN="tu-token-api"
```

### 4️⃣ Prueba que funcione

```bash
python test_alegra_mcp.py
```

Deberías ver algo como:
```
✓ Authentication successful!
✓ Stock check successful
✓ Query successful
```

---

## 🔌 Integración con Claude

### Opción A: Claude Desktop (Recomendado)

1. Encuentra tu archivo `claude_desktop_config.json`:
   - **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
   - **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`
   - **Linux**: `~/.config/Claude/claude_desktop_config.json`

2. Abre el archivo y añade:

```json
{
  "mcpServers": {
    "alegra": {
      "command": "python",
      "args": ["/ruta/absoluta/a/alegra_mcp_server.py"],
      "env": {
        "ALEGRA_EMAIL": "tu-email@example.com",
        "ALEGRA_TOKEN": "tu-token-api"
      }
    }
  }
}
```

3. Reinicia Claude Desktop

4. Ahora puedes decirle a Claude cosas como:
   - "Busca productos con la palabra laptop"
   - "¿Cuánto stock hay del producto 123?"
   - "Muéstrame productos con inventario bajo"
   - "Actualiza el precio del producto 45 a $99.99"

### Opción B: Servidor independiente

**Terminal 1** (inicia el servidor):
```bash
python alegra_mcp_server.py
```

**Terminal 2** (usa con Claude):
```bash
# Conecta Claude a través de stdio
```

---

## 📋 Herramientas disponibles

### 1. `search_products`
Busca productos por nombre, referencia o categoría.

**Ejemplos:**
- "Busca todos los productos con 'laptop' en el nombre"
- "Muéstrame 10 productos de la categoría 5"
- "Encuentra el producto con referencia SKU-12345"

### 2. `check_stock`
Consulta el inventario de un producto específico.

**Ejemplos:**
- "¿Cuántas unidades tengo del producto 123?"
- "Muéstrame el stock del producto 45 en la bodega 2"

### 3. `natural_language_query`
Consultas de inventario en lenguaje natural.

**Ejemplos:**
- "Muéstrame productos con stock por debajo de 10 unidades"
- "¿Qué productos están en la categoría electrónica?"
- "Productos con precio mayor a $100"
- "Items con bajo inventario"

### 4. `update_price`
Actualiza el precio de un producto.

**Ejemplos:**
- "Cambia el precio del producto 123 a $49.99"
- "Actualiza el precio del producto 45 a $99.99 en la lista de precios general"

---

## 💡 Casos de uso comunes

### Caso 1: Actualizar precios rápidamente

```
Tú: "Necesito cambiar 5 productos a nuevos precios"
Claude: "Dame los producto IDs y los nuevos precios"
Tú: "Producto 10 → $29.99, Producto 20 → $39.99, ..."
Claude: [Actualiza todos los precios]
```

### Caso 2: Investigar inventario

```
Tú: "¿Qué productos tengo con stock bajo?"
Claude: [Usa natural_language_query para filtrar]
         "Encontré 12 productos con menos de 5 unidades..."
```

### Caso 3: Buscar producto específico

```
Tú: "Necesito el stock del laptop Dell XPS"
Claude: [Busca el producto por nombre]
         [Revisa el stock]
         "Tienes 15 unidades disponibles en Bodega 1"
```

---

## 🔒 Seguridad

✅ **Seguro:**
- Las credenciales se guardan solo en tu máquina
- Las operaciones de lectura no modifican datos
- HTTPS para todas las conexiones
- El token nunca se expone en logs

⚠️ **Ten cuidado:**
- No compartas tu archivo `.env` o `claude_desktop_config.json`
- Las actualizaciones de precio sí modifican datos - verifica antes
- Audita los cambios regularmente

---

## 🐛 Solución de problemas

### "Authentication failed"
✗ Problem: Tu email o token son incorrectos  
✓ Solución: Verifica en https://app.alegra.com → Settings → API

```bash
# Verifica que las variables estén configuradas
echo $ALEGRA_EMAIL
echo $ALEGRA_TOKEN
```

### "No products found"
✗ Problem: No hay productos en tu cuenta Alegra  
✓ Solución: Crea algunos productos en Alegra primero

### Timeout errors
✗ Problem: Conexión lenta o Alegra API caída  
✓ Solución: Espera unos minutos y reinténtalo

### El servidor MCP no inicia
```bash
# Verifica la sintaxis de Python
python -m py_compile alegra_mcp_server.py

# Verifica que las dependencias están instaladas
pip install -r requirements.txt

# Corre con salida de debug
python alegra_mcp_server.py
```

---

## 📊 Arquitectura

```
┌──────────────────────────────────────────┐
│     Claude Desktop / Web Interface       │
├──────────────────────────────────────────┤
│                                          │
│  "Busca productos con laptop"            │
│                ↓                         │
├──────────────────────────────────────────┤
│         MCP Server (stdio/http)          │
│                                          │
│  search_products()                       │
│  check_stock()                           │
│  natural_language_query()                │
│  update_price()                          │
│                ↓                         │
├──────────────────────────────────────────┤
│    API HTTP + Basic Auth (email:token)   │
│                ↓                         │
│    https://api.alegra.com/api/v1         │
│                                          │
│    GET /items                            │
│    PUT /items/{id}                       │
│    POST /items                           │
└──────────────────────────────────────────┘
```

---

## 📚 Archivos del proyecto

```
alegra_mcp_server.py           # 👈 Servidor principal
requirements.txt               # Dependencias Python
.env.example                   # Variables de configuración
test_alegra_mcp.py             # Script de testing
README_ALEGRA_MCP.md           # Documentación completa
alegra_mcp_evaluation.xml      # Evaluaciones y pruebas
claude_desktop_config_example.json  # Config para Claude Desktop
QUICK_START.md                 # Este archivo
```

---

## 🎯 Próximos pasos

1. ✅ Instala las dependencias (`pip install -r requirements.txt`)
2. ✅ Configura tus credenciales (`.env`)
3. ✅ Prueba con `python test_alegra_mcp.py`
4. ✅ Integra con Claude Desktop
5. ✅ ¡Comienza a usar lenguaje natural para gestionar tu inventario!

---

## 📞 Ayuda

- **Documentación oficial de Alegra**: https://developer.alegra.com
- **Documentación de MCP**: https://modelcontextprotocol.io
- **Problemas comunes**: Ver archivo README_ALEGRA_MCP.md

---

## 📝 Ejemplos de conversaciones

### Ejemplo 1: Actualizar múltiples precios

```
Tú: Necesito cambiar los precios de 3 productos

Claude: Claro, dame los IDs de los productos y los nuevos precios

Tú: 
- Producto 1: $29.99
- Producto 15: $49.99  
- Producto 23: $19.99

Claude: [Usa update_price 3 veces]

✓ Producto 1: Actualizado a $29.99
✓ Producto 15: Actualizado a $49.99
✓ Producto 23: Actualizado a $19.99

Cambios completados exitosamente.
```

### Ejemplo 2: Investigar inventario bajo

```
Tú: ¿Qué productos tengo con stock muy bajo?

Claude: [Usa natural_language_query]

Encontré 8 productos con stock bajo (<5 unidades):

1. Mouse inalámbrico (ID: 12) - 2 unidades
2. Teclado USB (ID: 18) - 4 unidades
3. Cable HDMI (ID: 25) - 1 unidad
...

¿Quieres que actualice precios o revise más detalles?
```

### Ejemplo 3: Buscar producto específico

```
Tú: Busca el laptop Dell y dime cuántas tengo

Claude: [Usa search_products con "Dell"]
        [Usa check_stock con el ID encontrado]

Encontré: Dell XPS 13 (ID: 42)

Stock actual:
- Bodega 1: 8 unidades
- Bodega 2: 5 unidades
- Total: 13 unidades

Precio general: $1,299.99
```

---

¡Ya estás listo para usar Alegra MCP con Claude! 🎉
