"""
Database Manager Module
Handles SQLite database operations for products, stock levels, and reorder logs.
"""

import sqlite3
import os
from datetime import datetime
from typing import List, Dict, Optional, Tuple


class DatabaseManager:
    """Manages all database operations for the warehouse system."""
    
    def __init__(self, db_path: str = "warehouse.db"):
        """Initialize database connection and create tables if they don't exist."""
        self.db_path = db_path
        self.conn = None
        self._connect()
        self._create_tables()
    
    def _connect(self):
        """Establish database connection."""
        # Allow connection to be used across threads (needed for Streamlit)
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
    
    def _create_tables(self):
        """Create necessary tables if they don't exist."""
        cursor = self.conn.cursor()
        
        # Products table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                sku TEXT UNIQUE,
                category TEXT,
                current_stock INTEGER DEFAULT 0,
                min_stock_level INTEGER DEFAULT 10,
                expiry_date DATE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Reorder logs table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS reorder_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER,
                product_name TEXT,
                trigger_reason TEXT,
                best_price REAL,
                best_vendor TEXT,
                vendor_link TEXT,
                email_sent BOOLEAN DEFAULT 0,
                email_sent_at TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (product_id) REFERENCES products(id)
            )
        """)
        
        # Price history table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS price_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER,
                vendor TEXT,
                price REAL,
                link TEXT,
                scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (product_id) REFERENCES products(id)
            )
        """)
        
        self.conn.commit()
    
    def add_product(self, name: str, sku: str, category: str = None, 
                   current_stock: int = 0, min_stock_level: int = 10, 
                   expiry_date: str = None) -> int:
        """Add a new product to the database."""
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO products (name, sku, category, current_stock, min_stock_level, expiry_date)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (name, sku, category, current_stock, min_stock_level, expiry_date))
        self.conn.commit()
        return cursor.lastrowid
    
    def update_stock(self, product_id: int, new_stock: int):
        """Update stock level for a product."""
        cursor = self.conn.cursor()
        cursor.execute("""
            UPDATE products 
            SET current_stock = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (new_stock, product_id))
        self.conn.commit()
    
    def get_products_needing_reorder(self) -> List[Dict]:
        """Get all products that need reordering (low stock or expired)."""
        cursor = self.conn.cursor()
        today = datetime.now().date().isoformat()
        
        cursor.execute("""
            SELECT * FROM products
            WHERE current_stock <= min_stock_level
               OR (expiry_date IS NOT NULL AND expiry_date <= ?)
        """, (today,))
        
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    
    def get_expired_products(self) -> List[Dict]:
        """Get all expired products."""
        cursor = self.conn.cursor()
        today = datetime.now().date().isoformat()
        
        cursor.execute("""
            SELECT * FROM products
            WHERE expiry_date IS NOT NULL AND expiry_date <= ?
        """, (today,))
        
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    
    def get_low_stock_products(self) -> List[Dict]:
        """Get all products with low stock."""
        cursor = self.conn.cursor()
        
        cursor.execute("""
            SELECT * FROM products
            WHERE current_stock <= min_stock_level
        """)
        
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    
    def log_reorder(self, product_id: int, product_name: str, trigger_reason: str,
                   best_price: float, best_vendor: str, vendor_link: str,
                   email_sent: bool = False):
        """Log a reorder event."""
        cursor = self.conn.cursor()
        email_sent_at = datetime.now().isoformat() if email_sent else None
        
        cursor.execute("""
            INSERT INTO reorder_logs 
            (product_id, product_name, trigger_reason, best_price, best_vendor, vendor_link, email_sent, email_sent_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (product_id, product_name, trigger_reason, best_price, best_vendor, 
              vendor_link, email_sent, email_sent_at))
        self.conn.commit()
        return cursor.lastrowid
    
    def save_price_history(self, product_id: int, vendor: str, price: float, link: str):
        """Save price history for a product."""
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO price_history (product_id, vendor, price, link)
            VALUES (?, ?, ?, ?)
        """, (product_id, vendor, price, link))
        self.conn.commit()
    
    def get_all_products(self) -> List[Dict]:
        """Get all products."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM products ORDER BY name")
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    
    def get_reorder_logs(self, limit: int = 50) -> List[Dict]:
        """Get recent reorder logs."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM reorder_logs
            ORDER BY created_at DESC
            LIMIT ?
        """, (limit,))
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    
    def get_expired_products_with_links(self) -> List[Dict]:
        """Get expired products with their purchase links from reorder logs."""
        cursor = self.conn.cursor()
        today = datetime.now().date().isoformat()
        
        # First get all expired products
        cursor.execute("""
            SELECT 
                id,
                name,
                sku,
                category,
                current_stock,
                min_stock_level,
                expiry_date
            FROM products
            WHERE expiry_date IS NOT NULL AND expiry_date <= ?
            ORDER BY expiry_date ASC
        """, (today,))
        
        products = cursor.fetchall()
        result = []
        
        # For each product, get the most recent reorder log
        for product_row in products:
            product = dict(product_row)
            product_id = product['id']
            
            # Get most recent reorder log for this product
            cursor.execute("""
                SELECT 
                    vendor_link,
                    best_vendor,
                    best_price,
                    created_at as last_processed
                FROM reorder_logs
                WHERE product_id = ?
                ORDER BY created_at DESC
                LIMIT 1
            """, (product_id,))
            
            log_row = cursor.fetchone()
            if log_row:
                log_dict = dict(log_row)
                product.update(log_dict)
            else:
                # No reorder log yet
                product['vendor_link'] = None
                product['best_vendor'] = None
                product['best_price'] = None
                product['last_processed'] = None
            
            result.append(product)
        
        return result
    
    def get_products_needing_reorder_with_links(self) -> List[Dict]:
        """Get products needing reorder with their purchase links."""
        cursor = self.conn.cursor()
        today = datetime.now().date().isoformat()
        
        # Get products needing reorder
        cursor.execute("""
            SELECT * FROM products
            WHERE current_stock <= min_stock_level
               OR (expiry_date IS NOT NULL AND expiry_date <= ?)
        """, (today,))
        
        products = cursor.fetchall()
        result = []
        
        # For each product, get the most recent reorder log
        for product_row in products:
            product = dict(product_row)
            product_id = product['id']
            
            # Get most recent reorder log for this product
            cursor.execute("""
                SELECT 
                    vendor_link,
                    best_vendor,
                    best_price,
                    created_at as last_processed
                FROM reorder_logs
                WHERE product_id = ?
                ORDER BY created_at DESC
                LIMIT 1
            """, (product_id,))
            
            log_row = cursor.fetchone()
            if log_row:
                log_dict = dict(log_row)
                product.update(log_dict)
            else:
                # No reorder log yet
                product['vendor_link'] = None
                product['best_vendor'] = None
                product['best_price'] = None
                product['last_processed'] = None
            
            result.append(product)
        
        return result
    
    def get_price_history_for_product(self, product_id: int) -> List[Dict]:
        """Get price history (including links) for a specific product."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM price_history
            WHERE product_id = ?
            ORDER BY scraped_at DESC
        """, (product_id,))
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    
    def close(self):
        """Close database connection."""
        if self.conn:
            self.conn.close()

