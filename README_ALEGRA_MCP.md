# Alegra MCP Server

A Model Context Protocol (MCP) server for Alegra ERP that enables Claude to manage prices and inventory with natural language queries.

## Features

### Read Operations (Safe, Read-Only)
- **Search Products**: Find products by name, reference, or category with full inventory data
- **Check Stock**: View inventory levels across warehouses with detailed breakdown
- **Natural Language Queries**: Ask questions like:
  - "Show me products with stock below 10"
  - "Which products are in the electronics category"
  - "All products from warehouse 2"

### Write Operations (Controlled)
- **Update Price**: Change product prices in specific price lists (default: General list)

## Setup

### 1. Get Alegra API Credentials

1. Log in to [Alegra](https://app.alegra.com)
2. Click "Settings" (top right) → "API - Integraciones con otros sistemas"
3. Copy your email and API token

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment

Create a `.env` file:

```bash
ALEGRA_EMAIL=your-email@example.com
ALEGRA_TOKEN=your-api-token-here
```

Or set environment variables:

```bash
export ALEGRA_EMAIL="your-email@example.com"
export ALEGRA_TOKEN="your-api-token"
```

### 4. Test the Server

```bash
# Verify syntax
python -m py_compile alegra_mcp_server.py

# Run with timeout (MCP servers run indefinitely)
timeout 5s python alegra_mcp_server.py
```

## Usage with Claude

### Option 1: Claude Desktop Integration

Add to your `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "alegra": {
      "command": "python",
      "args": ["/path/to/alegra_mcp_server.py"],
      "env": {
        "ALEGRA_EMAIL": "your-email@example.com",
        "ALEGRA_TOKEN": "your-api-token"
      }
    }
  }
}
```

### Option 2: Run Server Separately

Terminal 1 (start server):
```bash
python alegra_mcp_server.py
```

Terminal 2 (use with Claude):
```bash
# Then connect Claude to this server via stdio
```

## Available Tools

### 1. search_products
Search for products with optional filtering.

**Parameters:**
- `query` (optional): Search by name or reference
- `category_id` (optional): Filter by category
- `limit` (default: 20): Results per page (1-100)
- `offset` (default: 0): Pagination offset

**Example:**
```
Search for products named "laptop" with limit of 10
```

### 2. check_stock
Check inventory levels for a specific product.

**Parameters:**
- `product_id` (required): Alegra product ID
- `warehouse_id` (optional): Filter by specific warehouse

**Example:**
```
Check stock for product ID 123 in warehouse 5
```

### 3. natural_language_query
Query inventory using natural language.

**Parameters:**
- `query` (required): Natural language question
- `limit` (default: 10): Max results to return (1-50)

**Example Queries:**
- "Show me all products with stock below 5"
- "Products in the clothing category"
- "Items with price above 100 dollars"
- "All products with low inventory"

### 4. update_price
Update a product's price.

**Parameters:**
- `product_id` (required): Alegra product ID
- `new_price` (required): New price (must be > 0)
- `price_list_id` (optional, default: "1"): Which price list to update
  - "1" = General (default)
  - "2", "3", etc. = Custom price lists

**Example:**
```
Update product 123 to price 99.99 in the General price list
```

## Response Format

All tools return formatted markdown text with:
- Clear headers and sections
- Structured data (prices, inventory, warehouses)
- Pagination info when relevant
- Error messages with suggestions

## Error Handling

### 401 Unauthorized
- Credentials are incorrect
- **Fix**: Verify ALEGRA_EMAIL and ALEGRA_TOKEN

### 404 Not Found
- Product doesn't exist
- **Fix**: Use search_products to find correct product ID

### Rate Limiting
- Alegra API has rate limits
- **Solution**: Built-in request queueing (see code)

### Timeout Errors
- Network connectivity issues
- **Fix**: Check internet connection and Alegra API status

## Architecture

```
┌─────────────────────────────────────────────┐
│           Claude (LLM)                      │
├─────────────────────────────────────────────┤
│        MCP Server (stdio/http)              │
├─────────────────────────────────────────────┤
│  ┌─────────────────────────────────────┐   │
│  │  Tool Layer                         │   │
│  │  - search_products()                │   │
│  │  - check_stock()                    │   │
│  │  - natural_language_query()         │   │
│  │  - update_price()                   │   │
│  └─────────────────────────────────────┘   │
├─────────────────────────────────────────────┤
│  ┌─────────────────────────────────────┐   │
│  │  API Layer                          │   │
│  │  - _make_request()                  │   │
│  │  - Basic Auth (email:token)         │   │
│  │  - Error Handling                   │   │
│  └─────────────────────────────────────┘   │
└─────────────────────────────────────────────┘
          ↓
       Alegra API (https://api.alegra.com/api/v1)
```

## Code Structure

- **Configuration**: `AlegraConfig` class handles authentication
- **Input Validation**: Pydantic models for all tool parameters
- **API Helpers**: `_make_request()` handles HTTP communication
- **Tools**: Each tool is an async function that processes user requests
- **Formatting**: `_format_product()` and `_truncate_text()` for readable output

## Best Practices

### For Claude Users
1. **Start with search_products** to find product IDs
2. **Use natural_language_query** for complex inventory questions
3. **Update prices carefully** - double-check before confirming
4. **Use warehouse filters** for multi-location businesses

### For Developers
1. Keep environment variables secure (never commit to git)
2. Test read operations before write operations
3. Handle paginated responses for large product catalogs
4. Implement retry logic for network timeouts
5. Monitor API usage for rate limiting

## Troubleshooting

### "Authentication failed"
```bash
# Verify credentials
echo $ALEGRA_EMAIL
echo $ALEGRA_TOKEN
```

### "No products found"
- Try broader search terms
- Check category ID is correct
- Verify products exist in Alegra dashboard

### "Timeout errors"
- Increase timeout in `_make_request()` (currently 30s)
- Check network connectivity
- Verify Alegra API is operational

### MCP Server doesn't start
```bash
# Check Python syntax
python -m py_compile alegra_mcp_server.py

# Check dependencies
pip install -r requirements.txt

# Run with debug output
python alegra_mcp_server.py
```

## API Reference

### Alegra API Endpoints Used

- `GET /items` - List/search products
- `GET /items/{id}` - Get product details
- `PUT /items/{id}` - Update product
- `DELETE /items/{id}` - Delete product (not implemented)

### Alegra Documentation

- Official API: https://developer.alegra.com
- Authentication: https://developer.alegra.com/reference/autenticaci%C3%B3n
- Products: https://developer.alegra.com/docs/productos-y-servicios

## Security Considerations

✅ **Safe:**
- Read-only operations don't modify data
- Price updates are transparent with confirmation
- All requests use HTTPS
- API token never exposed in logs

⚠️ **Be Careful:**
- Don't commit `.env` file with credentials
- Use IAM/environment variables for production
- Audit price changes regularly
- Restrict MCP server access to trusted users

## Future Enhancements

- [ ] Batch price updates
- [ ] Inventory adjustments
- [ ] Multi-warehouse transfers
- [ ] Price list creation
- [ ] Discount management
- [ ] Report generation
- [ ] Webhook support for real-time sync

## Support

For issues:
1. Check error messages in console
2. Verify Alegra credentials
3. Review API status at https://developer.alegra.com
4. Check network connectivity

## License

MIT - Free to use and modify
