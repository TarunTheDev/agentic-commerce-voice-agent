"""
E-commerce module for the voice shopping assistant.
Implements ACP-inspired merchant layer with product catalog and order management.
"""

import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import Optional

# Product catalog - simple in-memory store
PRODUCTS = [
    {
        "id": "mug-001",
        "name": "Stoneware Coffee Mug",
        "description": "Classic stoneware mug perfect for your morning coffee",
        "price": 800,
        "currency": "INR",
        "category": "mug",
        "color": "white",
        "available_colors": ["white", "black", "blue", "red"],
    },
    {
        "id": "mug-002",
        "name": "Premium Ceramic Mug",
        "description": "Elegant ceramic mug with a glossy finish",
        "price": 1200,
        "currency": "INR",
        "category": "mug",
        "color": "blue",
        "available_colors": ["blue", "green", "white"],
    },
    {
        "id": "mug-003",
        "name": "Travel Coffee Mug",
        "description": "Insulated travel mug keeps your drinks hot for hours",
        "price": 1500,
        "currency": "INR",
        "category": "mug",
        "color": "black",
        "available_colors": ["black", "silver", "red"],
    },
    {
        "id": "tshirt-001",
        "name": "Classic Cotton T-Shirt",
        "description": "Comfortable 100% cotton t-shirt for everyday wear",
        "price": 599,
        "currency": "INR",
        "category": "tshirt",
        "color": "white",
        "available_colors": ["white", "black", "navy", "grey"],
        "available_sizes": ["S", "M", "L", "XL", "XXL"],
    },
    {
        "id": "tshirt-002",
        "name": "Premium V-Neck T-Shirt",
        "description": "Soft premium cotton v-neck t-shirt",
        "price": 899,
        "currency": "INR",
        "category": "tshirt",
        "color": "black",
        "available_colors": ["black", "white", "maroon"],
        "available_sizes": ["S", "M", "L", "XL"],
    },
    {
        "id": "tshirt-003",
        "name": "Graphic Print T-Shirt",
        "description": "Trendy graphic print t-shirt with modern design",
        "price": 799,
        "currency": "INR",
        "category": "tshirt",
        "color": "grey",
        "available_colors": ["grey", "white", "black"],
        "available_sizes": ["S", "M", "L", "XL"],
    },
    {
        "id": "hoodie-001",
        "name": "Classic Pullover Hoodie",
        "description": "Warm and cozy pullover hoodie with kangaroo pocket",
        "price": 1999,
        "currency": "INR",
        "category": "hoodie",
        "color": "black",
        "available_colors": ["black", "grey", "navy", "maroon"],
        "available_sizes": ["S", "M", "L", "XL", "XXL"],
    },
    {
        "id": "hoodie-002",
        "name": "Zip-Up Hoodie",
        "description": "Versatile zip-up hoodie with front pockets",
        "price": 2499,
        "currency": "INR",
        "category": "hoodie",
        "color": "grey",
        "available_colors": ["grey", "black", "olive"],
        "available_sizes": ["S", "M", "L", "XL"],
    },
    {
        "id": "hoodie-003",
        "name": "Premium Fleece Hoodie",
        "description": "Extra soft fleece-lined hoodie for maximum comfort",
        "price": 2999,
        "currency": "INR",
        "category": "hoodie",
        "color": "navy",
        "available_colors": ["navy", "black", "burgundy"],
        "available_sizes": ["S", "M", "L", "XL", "XXL"],
    },
    {
        "id": "cap-001",
        "name": "Baseball Cap",
        "description": "Classic adjustable baseball cap",
        "price": 499,
        "currency": "INR",
        "category": "cap",
        "color": "black",
        "available_colors": ["black", "white", "navy", "red"],
    },
    {
        "id": "bag-001",
        "name": "Canvas Tote Bag",
        "description": "Eco-friendly canvas tote bag for everyday use",
        "price": 699,
        "currency": "INR",
        "category": "bag",
        "color": "natural",
        "available_colors": ["natural", "black", "navy"],
    },
]

# In-memory orders store
ORDERS: list[dict] = []

# Path to orders JSON file for persistence
ORDERS_FILE = Path(__file__).parent.parent / "orders.json"


def _load_orders_from_file() -> list[dict]:
    """Load orders from JSON file if it exists."""
    global ORDERS
    if ORDERS_FILE.exists():
        try:
            with open(ORDERS_FILE, "r") as f:
                ORDERS = json.load(f)
        except (json.JSONDecodeError, IOError):
            ORDERS = []
    return ORDERS


def _save_orders_to_file() -> None:
    """Save orders to JSON file."""
    try:
        with open(ORDERS_FILE, "w") as f:
            json.dump(ORDERS, f, indent=2, default=str)
    except IOError as e:
        print(f"Error saving orders: {e}")


# Load existing orders on module import
_load_orders_from_file()


def list_products(
    category: Optional[str] = None,
    max_price: Optional[int] = None,
    min_price: Optional[int] = None,
    color: Optional[str] = None,
    search_query: Optional[str] = None,
) -> list[dict]:
    """
    List products from the catalog with optional filters.
    
    Args:
        category: Filter by product category (mug, tshirt, hoodie, cap, bag)
        max_price: Maximum price filter
        min_price: Minimum price filter
        color: Filter by color
        search_query: Search in name and description
    
    Returns:
        List of matching products
    """
    results = PRODUCTS.copy()
    
    if category:
        category_lower = category.lower().replace("-", "").replace(" ", "")
        # Handle common variations
        category_map = {
            "mug": "mug",
            "mugs": "mug",
            "coffeemug": "mug",
            "coffeemugs": "mug",
            "tshirt": "tshirt",
            "tshirts": "tshirt",
            "shirt": "tshirt",
            "shirts": "tshirt",
            "hoodie": "hoodie",
            "hoodies": "hoodie",
            "cap": "cap",
            "caps": "cap",
            "hat": "cap",
            "hats": "cap",
            "bag": "bag",
            "bags": "bag",
            "tote": "bag",
            "totebag": "bag",
        }
        mapped_category = category_map.get(category_lower, category_lower)
        results = [p for p in results if p["category"] == mapped_category]
    
    if max_price is not None:
        results = [p for p in results if p["price"] <= max_price]
    
    if min_price is not None:
        results = [p for p in results if p["price"] >= min_price]
    
    if color:
        color_lower = color.lower()
        results = [
            p for p in results 
            if p.get("color", "").lower() == color_lower 
            or color_lower in [c.lower() for c in p.get("available_colors", [])]
        ]
    
    if search_query:
        query_lower = search_query.lower()
        results = [
            p for p in results 
            if query_lower in p["name"].lower() 
            or query_lower in p.get("description", "").lower()
        ]
    
    return results


def get_product_by_id(product_id: str) -> Optional[dict]:
    """Get a specific product by its ID."""
    for product in PRODUCTS:
        if product["id"] == product_id:
            return product
    return None


def get_product_by_name(name: str) -> Optional[dict]:
    """Find a product by partial name match."""
    name_lower = name.lower()
    for product in PRODUCTS:
        if name_lower in product["name"].lower():
            return product
    return None


def create_order(
    line_items: list[dict],
    customer_name: Optional[str] = None,
) -> dict:
    """
    Create a new order.
    
    Args:
        line_items: List of items, each with:
            - product_id: The product ID
            - quantity: Number of items (default 1)
            - size: Optional size for clothing items
            - color: Optional color preference
        customer_name: Optional customer name
    
    Returns:
        The created order object
    """
    order_id = f"ORD-{uuid.uuid4().hex[:8].upper()}"
    order_items = []
    total = 0
    
    for item in line_items:
        product_id = item.get("product_id")
        quantity = item.get("quantity", 1)
        size = item.get("size")
        color = item.get("color")
        
        product = get_product_by_id(product_id)
        if not product:
            # Try to find by name
            product = get_product_by_name(product_id)
        
        if product:
            item_total = product["price"] * quantity
            total += item_total
            
            order_item = {
                "product_id": product["id"],
                "product_name": product["name"],
                "quantity": quantity,
                "unit_price": product["price"],
                "currency": product["currency"],
                "item_total": item_total,
            }
            
            if size:
                order_item["size"] = size
            if color:
                order_item["color"] = color
            
            order_items.append(order_item)
    
    if not order_items:
        return {"error": "No valid products found in the order"}
    
    order = {
        "id": order_id,
        "items": order_items,
        "total": total,
        "currency": "INR",
        "status": "CONFIRMED",
        "created_at": datetime.now().isoformat(),
    }
    
    if customer_name:
        order["customer_name"] = customer_name
    
    ORDERS.append(order)
    _save_orders_to_file()
    
    return order


def get_last_order() -> Optional[dict]:
    """Get the most recent order."""
    if ORDERS:
        return ORDERS[-1]
    return None


def get_all_orders() -> list[dict]:
    """Get all orders."""
    return ORDERS.copy()


def get_order_by_id(order_id: str) -> Optional[dict]:
    """Get a specific order by ID."""
    for order in ORDERS:
        if order["id"] == order_id:
            return order
    return None


def format_product_for_voice(product: dict) -> str:
    """Format a product for voice response."""
    name = product["name"]
    price = product["price"]
    currency = product["currency"]
    
    # Format price nicely
    if currency == "INR":
        price_str = f"{price} rupees"
    else:
        price_str = f"{price} {currency}"
    
    colors = product.get("available_colors", [])
    sizes = product.get("available_sizes", [])
    
    result = f"{name} at {price_str}"
    
    if colors:
        result += f", available in {', '.join(colors)}"
    if sizes:
        result += f", sizes {', '.join(sizes)}"
    
    return result


def format_order_for_voice(order: dict) -> str:
    """Format an order for voice response."""
    order_id = order["id"]
    items = order["items"]
    total = order["total"]
    currency = order["currency"]
    
    items_str = ", ".join([
        f"{item['quantity']} x {item['product_name']}" + 
        (f" (size {item['size']})" if item.get('size') else "") +
        (f" in {item['color']}" if item.get('color') else "")
        for item in items
    ])
    
    if currency == "INR":
        total_str = f"{total} rupees"
    else:
        total_str = f"{total} {currency}"
    
    return f"Order {order_id}: {items_str}. Total: {total_str}"
