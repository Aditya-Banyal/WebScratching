"""
Script to display expired products with their purchase links.
Run this script to see all expired products and their associated links.
"""

import sys
import os
from datetime import datetime

# Fix encoding for Windows console
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.db_manager import DatabaseManager
from config.config import Config


def main():
    """Display expired products with links."""
    # Load configuration
    Config.load_from_file()
    
    # Initialize database
    db = DatabaseManager(Config.DB_PATH)
    
    # Get expired products with links
    expired_products = db.get_expired_products_with_links()
    
    if not expired_products:
        print("[OK] No expired products found!")
        db.close()
        return
    
    print(f"\n{'='*80}")
    print(f"EXPIRED PRODUCTS WITH LINKS")
    print(f"{'='*80}\n")
    print(f"Found {len(expired_products)} expired product(s)\n")
    
    for idx, product in enumerate(expired_products, 1):
        print(f"{idx}. {product['name']} (SKU: {product.get('sku', 'N/A')})")
        print(f"   Product ID: {product['id']}")
        print(f"   Category: {product.get('category', 'N/A')}")
        print(f"   Current Stock: {product['current_stock']}")
        print(f"   Min Stock Level: {product['min_stock_level']}")
        print(f"   Expiry Date: {product.get('expiry_date', 'N/A')}")
        
        if product.get('vendor_link'):
            print(f"   Best Vendor: {product.get('best_vendor', 'N/A')}")
            if product.get('best_price'):
                print(f"   Best Price: Rs. {product['best_price']:.2f}")
            print(f"   Last Processed: {product.get('last_processed', 'Never')}")
            print(f"   [LINK] Purchase Link: {product['vendor_link']}")
        else:
            print(f"   [WARNING] No purchase link available. Run workflow to get links.")
        
        # Show price history if available
        price_history = db.get_price_history_for_product(product['id'])
        if price_history:
            print(f"   Available Purchase Links:")
            for history in price_history:
                if history.get('link'):
                    price_str = f"Rs. {history.get('price', 0):.2f}" if history.get('price') else "N/A"
                    print(f"      - {history.get('vendor', 'Unknown')}: {price_str} - {history['link']}")
        
        print()
    
    print(f"{'='*80}\n")
    
    # Close database
    db.close()


if __name__ == "__main__":
    main()

