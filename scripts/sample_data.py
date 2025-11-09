"""
Sample Data Script
Adds sample products to the database for testing.
"""

import sys
import os
from datetime import datetime, timedelta

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.db_manager import DatabaseManager


def add_sample_data():
    """Add sample products to the database."""
    db = DatabaseManager("warehouse.db")
    
    # Sample products
    products = [
        {
            "name": "Laptop Dell Inspiron 15",
            "sku": "LAP001",
            "category": "Electronics",
            "current_stock": 3,
            "min_stock_level": 10,
            "expiry_date": None
        },
        {
            "name": "Wireless Mouse Logitech",
            "sku": "MOU001",
            "category": "Electronics",
            "current_stock": 5,
            "min_stock_level": 15,
            "expiry_date": None
        },
        {
            "name": "USB-C Cable 2m",
            "sku": "CAB001",
            "category": "Accessories",
            "current_stock": 8,
            "min_stock_level": 20,
            "expiry_date": None
        },
        {
            "name": "Keyboard Mechanical RGB",
            "sku": "KEY001",
            "category": "Electronics",
            "current_stock": 2,
            "min_stock_level": 10,
            "expiry_date": None
        },
        {
            "name": "Monitor Stand Adjustable",
            "sku": "MON001",
            "category": "Electronics",
            "current_stock": 1,
            "min_stock_level": 5,
            "expiry_date": None
        },
        {
            "name": "Webcam HD 1080p",
            "sku": "WEB001",
            "category": "Electronics",
            "current_stock": 4,
            "min_stock_level": 10,
            "expiry_date": None
        },
        {
            "name": "Batteries AA Pack of 4",
            "sku": "BAT001",
            "category": "Consumables",
            "current_stock": 12,
            "min_stock_level": 50,
            "expiry_date": (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d")
        },
        {
            "name": "Printer Paper A4",
            "sku": "PAP001",
            "category": "Office Supplies",
            "current_stock": 6,
            "min_stock_level": 20,
            "expiry_date": None
        }
    ]
    
    print("Adding sample products to database...")
    for product in products:
        try:
            product_id = db.add_product(**product)
            print(f"[OK] Added: {product['name']} (ID: {product_id})")
        except Exception as e:
            print(f"[ERROR] Error adding {product['name']}: {e}")
    
    print("\n[SUCCESS] Sample data added successfully!")
    print(f"Total products: {len(db.get_all_products())}")
    print(f"Products needing reorder: {len(db.get_products_needing_reorder())}")
    
    db.close()


if __name__ == "__main__":
    add_sample_data()

