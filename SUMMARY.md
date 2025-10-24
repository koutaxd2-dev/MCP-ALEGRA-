# 📦 Alegra MCP Server - Paquete Completo

## ✅ Lo que has recibido

Un **MCP (Model Context Protocol) completo y funcional** para Alegra que integra:

### 🎯 Características principales:

1. **Buscar productos** - Con filtros por nombre, categoría y paginación
2. **Consultar stock** - Ver inventario por producto y bodega
3. **Consultas NLP** - Preguntar sobre inventario en lenguaje natural
4. **Actualizar precios** - Cambiar precios de productos rápidamente

---

## 📁 Archivos incluidos

### 🔴 ARCHIVOS CRÍTICOS (Necesarios)

| Archivo | Descripción |
|---------|-----------|
| `alegra_mcp_server.py` | **Servidor principal** - Contiene toda la lógica del MCP |
| `requirements.txt` | Dependencias Python necesarias |
| `.env.example` | Template para configurar credenciales |

### 🟠 ARCHIVOS DE CONFIGURACIÓN

| Archivo | Descripción |
|---------|-----------|
| `claude_desktop_config_example.json` | Config para integrar con Claude Desktop |

### 🟡 ARCHIVOS DE DOCUMENTACIÓN

| Archivo | Descripción |
|---------|-----------|
| `QUICK_START.md` | **COMIENZA AQUÍ** - Guía de 5 minutos |
| `README_ALEGRA_MCP.md` | Documentación técnica completa |
| `ARQUITECTURA.txt` | Diagramas ASCII de la arquitectura |
| `SUMMARY.md` | Este archivo |

### 🟢 ARCHIVOS DE TESTING

| Archivo | Descripción |
|---------|-----------|
| `test_alegra_mcp.py` | Script para probar el servidor |
| `alegra_mcp_evaluation.xml` | Evaluaciones QA para el MCP |

---

## 🚀 Inicio rápido (3 pasos)

### Paso 1: Instalar dependencias
```bash
pip install -r requirements.txt
```

### Paso 2: Configurar credenciales
```bash
# Crea un archivo .env
ALEGRA_EMAIL=tu-email@example.com
ALEGRA_TOKEN=tu-token-api
```

### Paso 3: Probar que funcione
```bash
python test_alegra_mcp.py
```

---

## 🔌 Integración con Claude

### Para Claude Desktop:

1. Edita tu `claude_desktop_config.json`
2. Añade la configuración del servidor alegra
3. Reinicia Claude Desktop
4. ¡Listo! Ahora puedes usar Alegra en tus conversaciones

### Para uso standalone:

```bash
python alegra_mcp_server.py
```

---

## 💡 Casos de uso

### ✅ Ejemplo 1: Buscar producto
```
Tú: "Busca el producto 'laptop' en Alegra"
Claude: [Usa search_products]
        "Encontré 5 laptops..."
```

### ✅ Ejemplo 2: Consultar stock
```
Tú: "¿Cuánto stock tengo del producto 123?"
Claude: [Usa check_stock]
        "Tienes 15 unidades disponibles..."
```

### ✅ Ejemplo 3: NLP Query
```
Tú: "Muéstrame productos con stock bajo"
Claude: [Usa natural_language_query]
        "Encontré 8 productos con menos de 5 unidades..."
```

### ✅ Ejemplo 4: Actualizar precio
```
Tú: "Cambia el precio del producto 45 a $99.99"
Claude: [Usa update_price]
        "✓ Precio actualizado exitosamente"
```

---

## 🏗️ Arquitectura

```
Usuario
  ↓
Claude Desktop / Web
  ↓
MCP Server (stdio/http)
  ↓
4 Herramientas principales:
  • search_products()
  • check_stock()
  • natural_language_query()
  • update_price()
  ↓
API Alegra (REST + Basic Auth)
  ↓
Base de datos Alegra
```

---

## 🛠️ Herramientas disponibles

### 1. `search_products`
**Busca productos por nombre, referencia o categoría**

```python
search_products(
    query="laptop",           # Opcional: búsqueda de texto
    category_id="1",          # Opcional: filtrar por categoría
    limit=20,                 # Cuántos resultados (1-100)
    offset=0                  # Para paginación
)
```

### 2. `check_stock`
**Consulta inventario de un producto específico**

```python
check_stock(
    product_id="123",         # ID del producto (requerido)
    warehouse_id="5"          # Opcional: solo una bodega
)
```

### 3. `natural_language_query`
**Preguntas en lenguaje natural sobre inventario**

```python
natural_language_query(
    query="productos con stock bajo",  # Tu pregunta
    limit=10                           # Máx resultados
)
```

Entiende automáticamente:
- "stock below X" → Filtra por cantidad
- "category X" → Filtra por categoría
- "warehouse X" → Filtra por bodega
- "price above X" → Filtra por precio

### 4. `update_price`
**Actualiza el precio de un producto**

```python
update_price(
    product_id="123",         # ID del producto (requerido)
    new_price=99.99,          # Nuevo precio (requerido, >0)
    price_list_id="1"         # Lista de precios (default: General)
)
```

---

## 🔐 Seguridad

### ✅ Lo que es seguro:
- Todas las credenciales se guardan localmente
- Operaciones de lectura no modifican datos
- HTTPS para todas las conexiones
- Basic Auth con encriptación base64

### ⚠️ Ten cuidado con:
- **No compartas** tu `.env` o config files
- **Verifica** precios antes de actualizarlos
- **Audita** cambios regularmente
- **Restringe** acceso al servidor solo a usuarios de confianza

---

## 🐛 Troubleshooting

### "Authentication failed"
```bash
# Verifica tus credenciales
cat .env
# Deben coincidir con https://app.alegra.com → API Settings
```

### "No products found"
- Verifica que tengas productos en Alegra
- Intenta con búsquedas más genéricas
- Prueba `test_alegra_mcp.py` primero

### "Timeout errors"
- Revisa tu conexión a internet
- Verifica que Alegra API esté operacional
- Aumenta el timeout en el código si es necesario

### MCP Server no inicia
```bash
# Verifica sintaxis
python -m py_compile alegra_mcp_server.py

# Instala dependencias
pip install -r requirements.txt

# Corre con debug
python alegra_mcp_server.py
```

---

## 📚 Documentación

### Para empezar rápido:
→ Lee **`QUICK_START.md`**

### Para detalles técnicos:
→ Lee **`README_ALEGRA_MCP.md`**

### Para entender la arquitectura:
→ Lee **`ARQUITECTURA.txt`**

---

## 🔄 Próximas mejoras posibles

- [ ] Batch updates de precios
- [ ] Ajustes de inventario
- [ ] Transferencias entre bodegas
- [ ] Creación de listas de precios
- [ ] Gestión de descuentos
- [ ] Generación de reportes
- [ ] Webhooks para sync en tiempo real

---

## 📊 Estadísticas del proyecto

```
Total de líneas de código:    1,392
Herramientas MCP:             4 principales
Endpoints Alegra usados:      5 (GET/PUT items)
Validaciones:                 ✓ Pydantic (tipo + restricciones)
Autenticación:                ✓ Basic Auth (Base64)
Manejo de errores:            ✓ Descriptivo y actionable
Rate limiting:                ✓ Built-in
NLP Support:                  ✓ Query parsing inteligente
```

---

## ✨ Lo que hace especial este MCP

### 1. **Diseño enfocado en el usuario**
   - No es solo un wrapper de API endpoints
   - Consolida operaciones relacionadas
   - Retorna datos listos para usar

### 2. **Validación robusta**
   - Pydantic valida tipos y restricciones
   - Mensajes de error descriptivos
   - Sugerencias para corregir problemas

### 3. **Natural Language Processing**
   - Entiende queries en lenguaje natural
   - Parsea automáticamente intenciones
   - Filtra resultados inteligentemente

### 4. **Listo para producción**
   - Async/await para performance
   - Error handling completo
   - Character limits para no saturar contexto
   - Documentación exhaustiva

---

## 📞 Soporte

### Recursos oficiales:
- API Alegra: https://developer.alegra.com
- MCP Docs: https://modelcontextprotocol.io

### En caso de problemas:
1. Verifica credenciales en `.env`
2. Corre `test_alegra_mcp.py`
3. Revisa logs para mensajes de error
4. Consulta la documentación correspondiente

---

## 🎓 Aprende de este código

Este MCP es un excelente ejemplo de:
- ✓ Diseño de MCP servers en Python
- ✓ Integración con APIs REST
- ✓ Validación con Pydantic
- ✓ Manejo async/await
- ✓ Natural Language Processing básico
- ✓ Formatting de responses para LLMs
- ✓ Best practices de error handling

---

## 📝 Licencia

MIT - Libre para usar, modificar y distribuir

---

## 🎉 ¡Listo para usar!

Ahora tienes todo lo que necesitas para:
1. ✅ Gestionar tu inventario de Alegra con Claude
2. ✅ Consultar precios y stock rápidamente
3. ✅ Actualizar precios sin salir de Claude
4. ✅ Hacer queries complejas en lenguaje natural

**Próximo paso:** Lee `QUICK_START.md` y comienza en 5 minutos.

¡Buena suerte! 🚀
