"""
Script to add more products and test links to the database.
This helps demonstrate the expired products with links feature.
"""

import sys
import os
from datetime import datetime, timedelta

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.db_manager import DatabaseManager
from config.config import Config


def add_products_and_links():
    """Add more products and test links."""
    Config.load_from_file()
    db = DatabaseManager(Config.DB_PATH)
    
    # Products to add (some with expired dates, some without)
    new_products = [
        {
            "name": "iPhone 15 Pro Max",
            "sku": "IPH001",
            "category": "Electronics",
            "current_stock": 2,
            "min_stock_level": 5,
            "expiry_date": (datetime.now() - timedelta(days=5)).strftime("%Y-%m-%d")  # Expired 5 days ago
        },
        {
            "name": "Samsung Galaxy S24 Ultra",
            "sku": "SAM001",
            "category": "Electronics",
            "current_stock": 1,
            "min_stock_level": 3,
            "expiry_date": (datetime.now() - timedelta(days=10)).strftime("%Y-%m-%d")  # Expired 10 days ago
        },
        {
            "name": "Sony WH-1000XM5 Headphones",
            "sku": "SON001",
            "category": "Electronics",
            "current_stock": 4,
            "min_stock_level": 8,
            "expiry_date": (datetime.now() - timedelta(days=3)).strftime("%Y-%m-%d")  # Expired 3 days ago
        },
        {
            "name": "MacBook Pro M3",
            "sku": "MAC001",
            "category": "Electronics",
            "current_stock": 0,
            "min_stock_level": 2,
            "expiry_date": (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")  # Expired 7 days ago
        },
        {
            "name": "iPad Air 5th Gen",
            "sku": "IPD001",
            "category": "Electronics",
            "current_stock": 3,
            "min_stock_level": 6,
            "expiry_date": (datetime.now() - timedelta(days=2)).strftime("%Y-%m-%d")  # Expired 2 days ago
        },
        {
            "name": "Dell XPS 15 Laptop",
            "sku": "DELL001",
            "category": "Electronics",
            "current_stock": 1,
            "min_stock_level": 4,
            "expiry_date": (datetime.now() - timedelta(days=15)).strftime("%Y-%m-%d")  # Expired 15 days ago
        },
        {
            "name": "Logitech MX Master 3S Mouse",
            "sku": "LOG001",
            "category": "Accessories",
            "current_stock": 5,
            "min_stock_level": 10,
            "expiry_date": None  # Not expired
        },
        {
            "name": "Canon EOS R5 Camera",
            "sku": "CAN001",
            "category": "Electronics",
            "current_stock": 1,
            "min_stock_level": 2,
            "expiry_date": (datetime.now() - timedelta(days=20)).strftime("%Y-%m-%d")  # Expired 20 days ago
        }
    ]
    
    print("Adding products to database...")
    product_ids = []
    
    for product in new_products:
        try:
            product_id = db.add_product(**product)
            product_ids.append((product_id, product['name']))
            print(f"[OK] Added: {product['name']} (ID: {product_id})")
        except Exception as e:
            print(f"[ERROR] Error adding {product['name']}: {e}")
    
    print(f"\n{'='*60}")
    print("Adding test links to products...")
    print(f"{'='*60}\n")
    
    # Add test links for expired products
    test_links = [
        # (product_id, vendor, price, link)
        (1, "Amazon", 45000, "https://www.amazon.in/s?k=dell+inspiron+15+laptop"),
        (1, "Flipkart", 44500, "https://www.flipkart.com/search?q=dell+inspiron+15"),
        (1, "Reliance Digital", 46000, "https://www.reliancedigital.in/search?q=dell+inspiron+15"),
    ]
    
    # Find expired products and add links
    expired_products = db.get_expired_products()
    
    for product in expired_products:
        product_id = product['id']
        product_name = product['name'].lower()
        
        # Generate appropriate links based on product name
        if 'iphone' in product_name or '15' in product_name:
            links = [
                ("Amazon", 120000, "https://www.amazon.in/s?k=iphone+15+pro+max"),
                ("Flipkart", 118000, "https://www.flipkart.com/search?q=iphone+15+pro+max"),
                ("Reliance Digital", 122000, "https://www.reliancedigital.in/search?q=iphone+15+pro+max"),
            ]
        elif 'samsung' in product_name or 'galaxy' in product_name:
            links = [
                ("Amazon", 110000, "https://www.amazon.in/s?k=samsung+galaxy+s24+ultra"),
                ("Flipkart", 108000, "https://www.flipkart.com/search?q=samsung+galaxy+s24+ultra"),
                ("Reliance Digital", 112000, "https://www.reliancedigital.in/search?q=samsung+galaxy+s24+ultra"),
            ]
        elif 'sony' in product_name or 'headphone' in product_name:
            links = [
                ("Amazon", 28000, "https://www.amazon.in/s?k=sony+wh1000xm5"),
                ("Flipkart", 27500, "https://www.flipkart.com/search?q=sony+wh1000xm5"),
                ("Reliance Digital", 28500, "https://www.reliancedigital.in/search?q=sony+wh1000xm5"),
            ]
        elif 'macbook' in product_name or 'mac' in product_name:
            links = [
                ("Amazon", 180000, "https://www.amazon.in/s?k=macbook+pro+m3"),
                ("Flipkart", 178000, "https://www.flipkart.com/search?q=macbook+pro+m3"),
                ("Reliance Digital", 182000, "https://www.reliancedigital.in/search?q=macbook+pro+m3"),
            ]
        elif 'ipad' in product_name:
            links = [
                ("Amazon", 55000, "https://www.amazon.in/s?k=ipad+air+5th+gen"),
                ("Flipkart", 54000, "https://www.flipkart.com/search?q=ipad+air+5th+gen"),
                ("Reliance Digital", 56000, "https://www.reliancedigital.in/search?q=ipad+air+5th+gen"),
            ]
        elif 'dell' in product_name and 'xps' in product_name:
            links = [
                ("Amazon", 150000, "https://www.amazon.in/s?k=dell+xps+15"),
                ("Flipkart", 148000, "https://www.flipkart.com/search?q=dell+xps+15"),
                ("Reliance Digital", 152000, "https://www.reliancedigital.in/search?q=dell+xps+15"),
            ]
        elif 'canon' in product_name or 'camera' in product_name:
            links = [
                ("Amazon", 350000, "https://www.amazon.in/s?k=canon+eos+r5"),
                ("Flipkart", 348000, "https://www.flipkart.com/search?q=canon+eos+r5"),
                ("Reliance Digital", 352000, "https://www.reliancedigital.in/search?q=canon+eos+r5"),
            ]
        else:
            # Default links for other products
            links = [
                ("Amazon", 50000, f"https://www.amazon.in/s?k={product_name.replace(' ', '+')}"),
                ("Flipkart", 49000, f"https://www.flipkart.com/search?q={product_name.replace(' ', '+')}"),
                ("Reliance Digital", 51000, f"https://www.reliancedigital.in/search?q={product_name.replace(' ', '+')}"),
            ]
        
        # Add links to price history
        for vendor, price, link in links:
            db.save_price_history(product_id, vendor, price, link)
        
        # Add to reorder log with best deal
        if links:
            best_deal = min(links, key=lambda x: x[1])  # Get cheapest
            db.log_reorder(
                product_id=product_id,
                product_name=product['name'],
                trigger_reason="Expired",
                best_price=best_deal[1],
                best_vendor=best_deal[0],
                vendor_link=best_deal[2],
                email_sent=False
            )
            print(f"[OK] Added {len(links)} links for: {product['name']} (ID: {product_id})")
            print(f"     Best deal: {best_deal[0]} - Rs. {best_deal[1]:,.2f}")
    
    print(f"\n{'='*60}")
    print("Summary:")
    print(f"{'='*60}")
    print(f"Total products in database: {len(db.get_all_products())}")
    print(f"Expired products: {len(db.get_expired_products())}")
    print(f"Products needing reorder: {len(db.get_products_needing_reorder())}")
    print(f"{'='*60}\n")
    print("[TIP] Refresh your dashboard to see all the new products with links!")
    
    db.close()


if __name__ == "__main__":
    add_products_and_links()

