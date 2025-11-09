"""
Script to manually add a test link to a product for testing purposes.
This allows you to see how links are displayed even if the scraper doesn't work.
"""

import sys
import os
from datetime import datetime

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.db_manager import DatabaseManager
from config.config import Config


def add_test_link(product_id, vendor="Amazon", price=50000.0, link="https://www.amazon.in/dp/B08XYZ123"):
    """Add a test link to a product."""
    Config.load_from_file()
    db = DatabaseManager(Config.DB_PATH)
    
    # Add to price history
    db.save_price_history(product_id, vendor, price, link)
    print(f"[OK] Added test link to price history: {vendor} - Rs. {price:.2f}")
    
    # Add to reorder log
    cursor = db.conn.cursor()
    cursor.execute("SELECT name FROM products WHERE id = ?", (product_id,))
    product = cursor.fetchone()
    
    if product:
        product_name = product[0]
        db.log_reorder(
            product_id=product_id,
            product_name=product_name,
            trigger_reason="Expired",
            best_price=price,
            best_vendor=vendor,
            vendor_link=link,
            email_sent=False
        )
        print(f"[OK] Added test link to reorder log for: {product_name}")
        print(f"\n{'='*60}")
        print(f"Test Link Added Successfully!")
        print(f"{'='*60}")
        print(f"Product ID: {product_id}")
        print(f"Product Name: {product_name}")
        print(f"Vendor: {vendor}")
        print(f"Price: Rs. {price:.2f}")
        print(f"Link: {link}")
        print(f"{'='*60}\n")
        print("[TIP] Refresh your dashboard to see the links!")
    else:
        print(f"[ERROR] Product with ID {product_id} not found!")
    
    db.close()


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Add a test link to a product')
    parser.add_argument('--product-id', type=int, required=True, help='Product ID')
    parser.add_argument('--vendor', type=str, default='Amazon', help='Vendor name (default: Amazon)')
    parser.add_argument('--price', type=float, default=50000.0, help='Price (default: 50000.0)')
    parser.add_argument('--link', type=str, default='https://www.amazon.in/dp/B08XYZ123', help='Product link')
    
    args = parser.parse_args()
    
    add_test_link(args.product_id, args.vendor, args.price, args.link)

