"""
Script to make a product expired by setting its expiry date to a past date.
This allows testing the expired products functionality.
"""

import sys
import os
from datetime import datetime, timedelta

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.db_manager import DatabaseManager
from config.config import Config


def make_product_expired(product_id=None):
    """Make a product expired by setting expiry date to yesterday."""
    # Load configuration
    Config.load_from_file()
    
    # Initialize database
    db = DatabaseManager(Config.DB_PATH)
    
    # Get all products
    all_products = db.get_all_products()
    
    if not all_products:
        print("No products found in database!")
        db.close()
        return
    
    # If no product_id specified, use the first product
    if product_id is None:
        product = all_products[0]
        product_id = product['id']
    else:
        # Find product by ID
        product = None
        for p in all_products:
            if p['id'] == product_id:
                product = p
                break
        
        if not product:
            print(f"Product with ID {product_id} not found!")
            db.close()
            return
    
    # Set expiry date to yesterday
    yesterday = (datetime.now() - timedelta(days=1)).date().isoformat()
    
    # Update the product's expiry date
    cursor = db.conn.cursor()
    cursor.execute("""
        UPDATE products 
        SET expiry_date = ?, updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
    """, (yesterday, product_id))
    db.conn.commit()
    
    print(f"\n{'='*60}")
    print(f"Product Updated Successfully!")
    print(f"{'='*60}")
    print(f"Product ID: {product_id}")
    print(f"Product Name: {product['name']}")
    print(f"New Expiry Date: {yesterday} (EXPIRED)")
    print(f"{'='*60}\n")
    
    # Close database
    db.close()


def list_products():
    """List all products so user can choose which one to expire."""
    Config.load_from_file()
    db = DatabaseManager(Config.DB_PATH)
    
    products = db.get_all_products()
    
    if not products:
        print("No products found in database!")
        db.close()
        return
    
    print(f"\n{'='*60}")
    print(f"Available Products:")
    print(f"{'='*60}")
    for p in products:
        expiry_status = f"Expires: {p.get('expiry_date', 'N/A')}" if p.get('expiry_date') else "No expiry date"
        print(f"ID: {p['id']} | {p['name']} | {expiry_status}")
    print(f"{'='*60}\n")
    
    db.close()


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Make a product expired')
    parser.add_argument('--product-id', type=int, help='Product ID to make expired (default: first product)')
    parser.add_argument('--list', action='store_true', help='List all products')
    
    args = parser.parse_args()
    
    if args.list:
        list_products()
    else:
        make_product_expired(args.product_id)

