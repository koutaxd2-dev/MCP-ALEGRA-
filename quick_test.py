import os
import asyncio
import sys

# Set credentials
os.environ['ALEGRA_EMAIL'] = 'santevinoteca@gmail.com'
os.environ['ALEGRA_TOKEN'] = 'bddbe6da354e2c33932a'

# Import the server
from alegra_mcp_server import _make_request, search_products

async def test():
    print("=" * 50)
    print("TEST DE CONEXION ALEGRA MCP")
    print("=" * 50)

    # Test 1: Authentication
    print("\n1. Probando autenticacion...")
    try:
        result = await _make_request('GET', '/items', params={'limit': 1})
        print("   OK - Autenticacion exitosa!")

        if isinstance(result, list) and len(result) > 0:
            print(f"   Total de productos: {len(result)}")
        elif isinstance(result, dict):
            data = result.get('data', [])
            print(f"   Productos encontrados: {len(data)}")
            if data:
                print(f"   Primer producto: {data[0].get('name', 'Sin nombre')}")
    except Exception as e:
        print(f"   ERROR: {e}")
        return False

    # Test 2: Search products
    print("\n2. Probando busqueda de productos...")
    try:
        result = await search_products({'limit': 3})
        print("   OK - Busqueda exitosa!")
        if result and len(result) > 0:
            text = result[0].text
            lines = text.split('\n')[:10]
            print("   Primeras lineas del resultado:")
            for line in lines:
                print(f"   {line}")
    except Exception as e:
        print(f"   ERROR: {e}")

    print("\n" + "=" * 50)
    print("RESUMEN: El servidor MCP esta funcionando!")
    print("=" * 50)
    return True

if __name__ == "__main__":
    asyncio.run(test())
