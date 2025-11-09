"""
Main Workflow Module
Orchestrates the entire reorder process.
"""

import logging
import sys
import os
from datetime import datetime

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.db_manager import DatabaseManager
from scraper.ecommerce_scraper import EcommerceScraper
from ai_agent.price_comparator import PriceComparator
from email_service.email_sender import EmailSender

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class WarehouseReorderWorkflow:
    """Main workflow orchestrator for the warehouse reorder system."""
    
    def __init__(self, db_path: str = "warehouse.db", 
                 sender_email: str = None, sender_password: str = None,
                 recipient_email: str = None):
        """
        Initialize the workflow.
        
        Args:
            db_path: Path to SQLite database
            sender_email: Email address for sending alerts
            sender_password: Email password
            recipient_email: Recipient email address
        """
        self.db = DatabaseManager(db_path)
        self.scraper = EcommerceScraper()
        self.comparator = PriceComparator()
        self.email_sender = EmailSender(
            sender_email=sender_email,
            sender_password=sender_password
        )
        self.recipient_email = recipient_email
    
    def process_product(self, product: dict) -> dict:
        """
        Process a single product: search, compare, and send alert.
        
        Args:
            product: Product dictionary from database
        
        Returns:
            Dictionary with processing results
        """
        product_name = product.get('name', '')
        product_id = product.get('id')
        
        logger.info(f"Processing product: {product_name} (ID: {product_id})")
        
        # Determine trigger reason
        trigger_reason = "Low Stock"
        if product.get('expiry_date'):
            expiry_date = datetime.strptime(product.get('expiry_date'), '%Y-%m-%d').date()
            if expiry_date <= datetime.now().date():
                trigger_reason = "Expired"
        
        # Search all vendors
        vendor_results = self.scraper.search_all_vendors(product_name)
        
        # Log what was found
        total_found = sum(len(products) for products in vendor_results.values())
        logger.info(f"Found {total_found} products across all vendors for {product_name}")
        
        # Find best deal
        recommendation = self.comparator.get_recommendation(product_name, vendor_results)
        best_deal = recommendation.get('best_deal')
        
        if not best_deal:
            # Check if any products were found at all
            if total_found == 0:
                logger.warning(f"No products found on any vendor for {product_name}")
                return {
                    'product_id': product_id,
                    'product_name': product_name,
                    'success': False,
                    'message': 'No products found on e-commerce sites. Sites may have changed structure or are blocking requests.',
                    'vendor_results': vendor_results
                }
            else:
                logger.warning(f"Found {total_found} products but none met the relevance criteria for {product_name}")
                return {
                    'product_id': product_id,
                    'product_name': product_name,
                    'success': False,
                    'message': f'Found {total_found} products but none met quality criteria',
                    'vendor_results': vendor_results
                }
        
        # Save price history
        for vendor, products in vendor_results.items():
            for prod in products[:3]:  # Save top 3 from each vendor
                self.db.save_price_history(
                    product_id,
                    vendor,
                    prod.get('price', 0),
                    prod.get('link', '')
                )
        
        # Log reorder
        reorder_log_id = self.db.log_reorder(
            product_id=product_id,
            product_name=product_name,
            trigger_reason=trigger_reason,
            best_price=best_deal.get('price', 0),
            best_vendor=best_deal.get('vendor', 'Unknown'),
            vendor_link=best_deal.get('link', ''),
            email_sent=False
        )
        
        # Send email if configured
        email_sent = False
        if self.recipient_email:
            email_sent = self.email_sender.send_email(
                recipient_email=self.recipient_email,
                product_name=product_name,
                best_price=best_deal.get('price', 0),
                vendor=best_deal.get('vendor', 'Unknown'),
                vendor_link=best_deal.get('link', ''),
                trigger_reason=trigger_reason
            )
            
            # Update log if email sent
            if email_sent:
                cursor = self.db.conn.cursor()
                cursor.execute("""
                    UPDATE reorder_logs 
                    SET email_sent = 1, email_sent_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                """, (reorder_log_id,))
                self.db.conn.commit()
        
        logger.info(f"Successfully processed {product_name}: "
                   f"Best price ₹{best_deal.get('price', 0)} from {best_deal.get('vendor', 'Unknown')}")
        
        return {
            'product_id': product_id,
            'product_name': product_name,
            'success': True,
            'best_deal': best_deal,
            'email_sent': email_sent,
            'trigger_reason': trigger_reason
        }
    
    def run_workflow(self) -> dict:
        """
        Run the complete workflow:
        1. Read DB for products needing reorder
        2. For each product: search, compare, send alert
        3. Update DB with results
        
        Returns:
            Dictionary with workflow results
        """
        logger.info("Starting warehouse reorder workflow...")
        
        # Get products needing reorder
        products = self.db.get_products_needing_reorder()
        
        if not products:
            logger.info("No products need reordering at this time")
            return {
                'total_products': 0,
                'processed': 0,
                'successful': 0,
                'failed': 0,
                'results': []
            }
        
        logger.info(f"Found {len(products)} products needing reorder")
        
        results = []
        successful = 0
        failed = 0
        
        # Process each product
        for product in products:
            try:
                result = self.process_product(product)
                results.append(result)
                
                if result.get('success'):
                    successful += 1
                else:
                    failed += 1
                    
            except Exception as e:
                logger.error(f"Error processing product {product.get('name')}: {e}")
                failed += 1
                results.append({
                    'product_id': product.get('id'),
                    'product_name': product.get('name'),
                    'success': False,
                    'error': str(e)
                })
        
        summary = {
            'total_products': len(products),
            'processed': len(results),
            'successful': successful,
            'failed': failed,
            'results': results,
            'timestamp': datetime.now().isoformat()
        }
        
        logger.info(f"Workflow completed: {successful} successful, {failed} failed")
        
        return summary
    
    def run_single_product(self, product_id: int) -> dict:
        """
        Run workflow for a single product by ID.
        
        Args:
            product_id: Product ID to process
        
        Returns:
            Dictionary with processing results
        """
        # Get product from database
        cursor = self.db.conn.cursor()
        cursor.execute("SELECT * FROM products WHERE id = ?", (product_id,))
        row = cursor.fetchone()
        
        if not row:
            return {
                'success': False,
                'message': f'Product with ID {product_id} not found'
            }
        
        product = dict(row)
        return self.process_product(product)
    
    def close(self):
        """Close database connection."""
        self.db.close()

