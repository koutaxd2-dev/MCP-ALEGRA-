import os
import asyncio
import json

os.environ['ALEGRA_EMAIL'] = 'santevinoteca@gmail.com'
os.environ['ALEGRA_TOKEN'] = 'bddbe6da354e2c33932a'

from alegra_mcp_server import _make_request

async def test():
    print("Consultando API de Alegra...")
    result = await _make_request('GET', '/items', params={'limit': 3})

    print("\nTipo de respuesta:", type(result))
    print("\nContenido de la respuesta:")
    print(json.dumps(result, indent=2, ensure_ascii=False))

asyncio.run(test())
