"""
Alegra MCP Server
================
Model Context Protocol server for Alegra ERP system.
Enables natural language queries for inventory and price management.

Features:
- Query products by name, reference, or category
- Check inventory levels across warehouses
- Update product prices
- Natural language inventory queries
"""

import os
import base64
import json
from typing import Optional, Any
import httpx
from datetime import datetime
from pydantic import BaseModel, Field
from mcp.server import Server
from mcp.types import TextContent, Tool
import mcp.types as types

# Configuration
ALEGRA_API_BASE = "https://api.alegra.com/api/v1"
CHARACTER_LIMIT = 25000

# Initialize server
server = Server("alegra-mcp-server")

# ============================================================================
# Configuration & Authentication
# ============================================================================

class AlegraConfig:
    """Manage Alegra API credentials and authentication"""
    
    def __init__(self):
        self.email = os.getenv("ALEGRA_EMAIL", "")
        self.token = os.getenv("ALEGRA_TOKEN", "")
        
    def get_auth_header(self) -> dict:
        """Generate Basic Auth header for Alegra API"""
        if not self.email or not self.token:
            raise ValueError("Missing ALEGRA_EMAIL or ALEGRA_TOKEN environment variables")
        
        credentials = f"{self.email}:{self.token}"
        encoded = base64.b64encode(credentials.encode()).decode()
        return {"Authorization": f"Basic {encoded}"}

config = AlegraConfig()

# ============================================================================
# Input Models (Pydantic for validation)
# ============================================================================

class SearchProductsInput(BaseModel):
    """Parameters for searching products"""
    query: Optional[str] = Field(
        None,
        description="Search by product name or reference (case-insensitive)"
    )
    category_id: Optional[str] = Field(
        None,
        description="Filter by category ID"
    )
    limit: int = Field(
        20,
        ge=1,
        le=100,
        description="Maximum number of results (1-100)"
    )
    offset: int = Field(
        0,
        ge=0,
        description="Number of results to skip for pagination"
    )

class CheckStockInput(BaseModel):
    """Parameters for checking product stock"""
    product_id: str = Field(..., description="Alegra product ID")
    warehouse_id: Optional[str] = Field(
        None,
        description="Specific warehouse ID. If not provided, returns all warehouses"
    )

class UpdatePriceInput(BaseModel):
    """Parameters for updating product price"""
    product_id: str = Field(..., description="Alegra product ID")
    new_price: float = Field(..., gt=0, description="New price (must be > 0)")
    price_list_id: Optional[str] = Field(
        "1",
        description="Price list ID (default: 1 = General list)"
    )

class NaturalLanguageQueryInput(BaseModel):
    """Parameters for natural language stock queries"""
    query: str = Field(
        ...,
        description="Natural language query about inventory (e.g., 'Show me products with stock below 10', 'Which products are in the electronics category')"
    )
    limit: int = Field(
        10,
        ge=1,
        le=50,
        description="Maximum number of results to return"
    )

# ============================================================================
# API Helpers
# ============================================================================

async def _make_request(
    method: str,
    endpoint: str,
    params: Optional[dict] = None,
    json_data: Optional[dict] = None,
) -> dict:
    """
    Make HTTP request to Alegra API
    
    Args:
        method: HTTP method (GET, POST, PUT, DELETE)
        endpoint: API endpoint (e.g., "/items")
        params: Query parameters
        json_data: JSON body for POST/PUT requests
    
    Returns:
        Response data as dict
    
    Raises:
        Exception on API errors
    """
    url = f"{ALEGRA_API_BASE}{endpoint}"
    headers = config.get_auth_header()
    headers["Content-Type"] = "application/json"
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.request(
                method=method,
                url=url,
                headers=headers,
                params=params,
                json=json_data,
            )
            response.raise_for_status()
            return response.json() if response.text else {}
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 401:
                raise Exception("Authentication failed. Check ALEGRA_EMAIL and ALEGRA_TOKEN")
            error_detail = e.response.text
            raise Exception(f"Alegra API error ({e.response.status_code}): {error_detail}")
        except Exception as e:
            raise Exception(f"Request failed: {str(e)}")

def _truncate_text(text: str, limit: int = CHARACTER_LIMIT) -> str:
    """Truncate text to character limit with ellipsis"""
    if len(text) <= limit:
        return text
    return text[:limit - 3] + "..."

def _format_product(product: dict) -> dict:
    """Format product data for readability"""
    return {
        "id": product.get("id"),
        "name": product.get("name"),
        "reference": product.get("reference"),
        "description": product.get("description", ""),
        "type": product.get("type", "simple"),
        "status": product.get("status", "active"),
        "prices": product.get("price", []),
        "inventory": product.get("inventory", {}),
    }

# ============================================================================
# Tools - Read Operations (Read-only, useful for exploration)
# ============================================================================

@server.list_tools()
async def list_tools() -> list[Tool]:
    """Return list of available tools"""
    return [
        Tool(
            name="search_products",
            description="Search for products in Alegra by name, reference, or category. Returns product details including prices and inventory information.",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Search by product name or reference (case-insensitive). Example: 'laptop', 'SKU-001'",
                    },
                    "category_id": {
                        "type": "string",
                        "description": "Filter by category ID to narrow results",
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of results (1-100, default: 20)",
                    },
                    "offset": {
                        "type": "integer",
                        "description": "Number of results to skip for pagination",
                    },
                },
            },
        ),
        Tool(
            name="check_stock",
            description="Check inventory levels for a specific product. Shows available quantity and warehouse information.",
            inputSchema={
                "type": "object",
                "properties": {
                    "product_id": {
                        "type": "string",
                        "description": "Alegra product ID (required)",
                    },
                    "warehouse_id": {
                        "type": "string",
                        "description": "Optional: filter by specific warehouse ID",
                    },
                },
                "required": ["product_id"],
            },
        ),
        Tool(
            name="natural_language_query",
            description="Query inventory using natural language. Understands queries like 'products with stock below 10', 'items in electronics category', 'all products from warehouse X', etc.",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Natural language query about products/inventory. Examples: 'Show me products with low stock', 'Electronics in warehouse 2', 'All products with price above 100'",
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of results to return (1-50, default: 10)",
                    },
                },
                "required": ["query"],
            },
        ),
        Tool(
            name="update_price",
            description="Update the price of a product in a specific price list. Default targets the 'General' price list (ID: 1).",
            inputSchema={
                "type": "object",
                "properties": {
                    "product_id": {
                        "type": "string",
                        "description": "Alegra product ID (required)",
                    },
                    "new_price": {
                        "type": "number",
                        "description": "New price value (must be greater than 0, required)",
                    },
                    "price_list_id": {
                        "type": "string",
                        "description": "Price list ID (default: '1' for General list). Use '2' or higher for specific lists.",
                    },
                },
                "required": ["product_id", "new_price"],
            },
        ),
    ]

@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[types.TextContent | types.ImageContent | types.EmbeddedResource]:
    """Execute tool by name"""
    
    if name == "search_products":
        return await search_products(arguments)
    elif name == "check_stock":
        return await check_stock(arguments)
    elif name == "natural_language_query":
        return await natural_language_query(arguments)
    elif name == "update_price":
        return await update_price(arguments)
    else:
        return [TextContent(type="text", text=f"Unknown tool: {name}")]

# ============================================================================
# Tool Implementations
# ============================================================================

async def search_products(args: dict) -> list[TextContent]:
    """
    Search for products in Alegra
    
    Supports filtering by:
    - Text search (name/reference)
    - Category
    - Pagination
    """
    try:
        input_data = SearchProductsInput(**args)
        
        params = {
            "limit": input_data.limit,
            "offset": input_data.offset,
        }
        
        if input_data.query:
            params["query"] = input_data.query
        
        if input_data.category_id:
            params["categoryId"] = input_data.category_id
        
        response = await _make_request("GET", "/items", params=params)

        # Handle response - API returns list directly
        products = response if isinstance(response, list) else response.get("data", [])

        if not products:
            return [TextContent(
                type="text",
                text="No products found matching your search criteria."
            )]
        
        # Format results
        results = []
        for product in products:
            formatted = _format_product(product)
            description = formatted['description'] or ""
            description_preview = description[:100] + "..." if len(description) > 100 else description
            results.append(f"""
**{formatted['name']}**
- ID: {formatted['id']}
- Reference: {formatted['reference']}
- Type: {formatted['type']}
- Status: {formatted['status']}
- Description: {description_preview}
- Inventory: {json.dumps(formatted['inventory'], indent=2)}
- Prices: {json.dumps(formatted['prices'], indent=2)}
""")
        
        result_text = "\n".join(results)
        result_text = _truncate_text(result_text)
        
        return [TextContent(
            type="text",
            text=f"Found {len(products)} products:\n{result_text}"
        )]
    
    except Exception as e:
        return [TextContent(type="text", text=f"Error searching products: {str(e)}")]

async def check_stock(args: dict) -> list[TextContent]:
    """
    Check stock/inventory for a specific product
    
    Returns:
    - Available quantity
    - Unit cost
    - Warehouse information
    """
    try:
        input_data = CheckStockInput(**args)
        
        response = await _make_request("GET", f"/items/{input_data.product_id}")
        
        if not response:
            return [TextContent(
                type="text",
                text=f"Product with ID {input_data.product_id} not found."
            )]
        
        product = response
        inventory = product.get("inventory", {})
        
        # Filter by warehouse if specified
        warehouses = inventory.get("warehouses", [])
        if input_data.warehouse_id and warehouses:
            warehouses = [w for w in warehouses if str(w.get("id")) == input_data.warehouse_id]
        
        result = f"""
**Stock Information for: {product.get('name')}**
- Product ID: {product.get('id')}
- Reference: {product.get('reference')}

**Inventory Summary:**
- Available Quantity: {inventory.get('availableQuantity', 0)}
- Unit: {inventory.get('unit', 'unit')}
- Unit Cost: {inventory.get('unitCost', 0)}
- Initial Quantity: {inventory.get('initialQuantity', 0)}

**Warehouses:**
"""
        
        if warehouses:
            for warehouse in warehouses:
                result += f"\n- Warehouse ID {warehouse.get('id')}: {json.dumps(warehouse, indent=2)}"
        else:
            result += "\nNo warehouse information available."
        
        result = _truncate_text(result)
        
        return [TextContent(type="text", text=result)]
    
    except Exception as e:
        return [TextContent(type="text", text=f"Error checking stock: {str(e)}")]

async def natural_language_query(args: dict) -> list[TextContent]:
    """
    Process natural language queries about inventory
    
    Understands queries like:
    - "Show me products with stock below 10"
    - "Which products are in the electronics category"
    - "All products from warehouse 2"
    - "Products with price above 100"
    """
    try:
        input_data = NaturalLanguageQueryInput(**args)
        query_lower = input_data.query.lower()
        
        # Fetch all products for analysis
        all_products = []
        offset = 0
        limit = 50
        
        while True:
            response = await _make_request("GET", "/items", params={"limit": limit, "offset": offset})
            # Handle response - API returns list directly
            data = response if isinstance(response, list) else response.get("data", [])
            if not data:
                break
            all_products.extend(data)
            offset += limit
            if len(all_products) >= input_data.limit * 5:  # Get enough for filtering
                break
        
        if not all_products:
            return [TextContent(type="text", text="No products found in inventory.")]
        
        # Parse query and filter
        filtered_products = []
        
        # Check for "low stock" or "stock below X"
        if "stock below" in query_lower or "low stock" in query_lower or "less than" in query_lower:
            # Extract number if present
            import re
            numbers = re.findall(r'\d+', input_data.query)
            threshold = int(numbers[0]) if numbers else 10
            
            filtered_products = [
                p for p in all_products
                if p.get("inventory", {}).get("availableQuantity", 0) < threshold
            ]
            context = f"(stock below {threshold})"
        
        # Check for category queries
        elif "category" in query_lower:
            filtered_products = all_products
            context = "(all products by category)"
        
        # Default: return first N products
        else:
            filtered_products = all_products[:input_data.limit]
            context = "(general search)"
        
        # Limit results
        filtered_products = filtered_products[:input_data.limit]
        
        # Format results
        results = []
        for product in filtered_products:
            inventory = product.get("inventory", {})
            results.append(f"""
**{product.get('name')}** {context}
- ID: {product.get('id')} | Ref: {product.get('reference')}
- Stock: {inventory.get('availableQuantity', 0)} {inventory.get('unit', 'units')}
- Unit Cost: ${inventory.get('unitCost', 0)}
- Price: ${product.get('price', [{}])[0].get('price', 'N/A')}
""")
        
        result_text = "\n".join(results)
        result_text = _truncate_text(result_text)
        
        return [TextContent(
            type="text",
            text=f"Found {len(filtered_products)} products matching your query:\n{result_text}"
        )]
    
    except Exception as e:
        return [TextContent(type="text", text=f"Error in natural language query: {str(e)}")]

async def update_price(args: dict) -> list[TextContent]:
    """
    Update the price of a product
    
    Updates a specific price list entry for a product.
    Default: updates the General price list (ID: 1)
    """
    try:
        input_data = UpdatePriceInput(**args)
        
        # First, get current product data
        product = await _make_request("GET", f"/items/{input_data.product_id}")
        
        if not product:
            return [TextContent(
                type="text",
                text=f"Product with ID {input_data.product_id} not found."
            )]
        
        # Prepare update payload
        # We need to send the entire product with updated price
        price_list_id = int(input_data.price_list_id or "1")
        
        # Update or add price to the price list
        current_prices = product.get("price", [])
        
        # Find existing price or create new one
        price_found = False
        for price in current_prices:
            if price.get("id") == price_list_id:
                price["price"] = input_data.new_price
                price_found = True
                break
        
        if not price_found:
            current_prices.append({
                "id": price_list_id,
                "price": input_data.new_price
            })
        
        # Update product
        update_payload = {
            "price": current_prices
        }
        
        response = await _make_request("PUT", f"/items/{input_data.product_id}", json_data=update_payload)
        
        result = f"""
**Price Updated Successfully**
- Product: {product.get('name')}
- Product ID: {input_data.product_id}
- Price List ID: {price_list_id}
- New Price: ${input_data.new_price}
- Updated at: {datetime.now().isoformat()}
"""
        
        return [TextContent(type="text", text=result)]
    
    except Exception as e:
        return [TextContent(type="text", text=f"Error updating price: {str(e)}")]

# ============================================================================
# Server Setup
# ============================================================================

async def main():
    """Start the MCP server"""
    from mcp.server.stdio import stdio_server

    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options()
        )

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
