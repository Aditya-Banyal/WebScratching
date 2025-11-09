"""
Main Entry Point
Run the warehouse reorder assistant.
"""

import argparse
import logging
import schedule
import time
from workflow.main_workflow import WarehouseReorderWorkflow
from config.config import Config

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def run_once():
    """Run the workflow once."""
    logger.info("Running warehouse reorder workflow (single run)...")
    
    workflow = WarehouseReorderWorkflow(
        db_path=Config.DB_PATH,
        sender_email=Config.SENDER_EMAIL,
        sender_password=Config.SENDER_PASSWORD,
        recipient_email=Config.RECIPIENT_EMAIL
    )
    
    try:
        results = workflow.run_workflow()
        logger.info(f"Workflow completed: {results}")
        return results
    finally:
        workflow.close()


def run_scheduled():
    """Run the workflow on a schedule."""
    logger.info(f"Starting scheduled workflow (interval: {Config.AUTO_RUN_INTERVAL}s)")
    
    schedule.every(Config.AUTO_RUN_INTERVAL).seconds.do(run_once)
    
    # Run once immediately
    run_once()
    
    # Keep running
    while True:
        schedule.run_pending()
        time.sleep(60)  # Check every minute


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description='Smart Warehouse Reorder Assistant')
    parser.add_argument('--config', type=str, default='config.env',
                       help='Path to configuration file')
    parser.add_argument('--schedule', action='store_true',
                       help='Run on schedule instead of once')
    parser.add_argument('--product-id', type=int,
                       help='Process a specific product by ID')
    
    args = parser.parse_args()
    
    # Load configuration
    Config.load_from_file(args.config)
    
    if args.product_id:
        # Process single product
        workflow = WarehouseReorderWorkflow(
            db_path=Config.DB_PATH,
            sender_email=Config.SENDER_EMAIL,
            sender_password=Config.SENDER_PASSWORD,
            recipient_email=Config.RECIPIENT_EMAIL
        )
        try:
            result = workflow.run_single_product(args.product_id)
            logger.info(f"Product processing result: {result}")
        finally:
            workflow.close()
    elif args.schedule:
        # Run on schedule
        run_scheduled()
    else:
        # Run once
        run_once()


if __name__ == "__main__":
    main()

