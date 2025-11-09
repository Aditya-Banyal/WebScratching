"""
AI Agent Module for Price Comparison
Intelligently compares prices and selects the best vendor.
"""

import logging
from typing import List, Dict, Optional, Tuple

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PriceComparator:
    """
    AI Agent that compares prices from multiple vendors
    and selects the best option based on price and availability.
    """
    
    def __init__(self, price_weight: float = 0.7, availability_weight: float = 0.3):
        """
        Initialize the price comparator.
        
        Args:
            price_weight: Weight for price in scoring (0-1)
            availability_weight: Weight for availability in scoring (0-1)
        """
        self.price_weight = price_weight
        self.availability_weight = availability_weight
    
    def find_best_deal(self, vendor_results: Dict[str, List[Dict]]) -> Optional[Dict]:
        """
        Find the best deal across all vendors.
        
        Args:
            vendor_results: Dictionary with vendor names as keys and product lists as values
        
        Returns:
            Dictionary with best product details or None if no results
        """
        all_products = []
        
        # Flatten all products from all vendors
        for vendor, products in vendor_results.items():
            for product in products:
                product['vendor'] = vendor
                all_products.append(product)
        
        if not all_products:
            logger.warning("No products found from any vendor")
            return None
        
        # Sort by price (ascending)
        sorted_products = sorted(all_products, key=lambda x: x.get('price', float('inf')))
        
        # Get the cheapest product
        best_product = sorted_products[0]
        
        logger.info(f"Best deal found: {best_product['name'][:50]}... "
                   f"at ₹{best_product['price']} from {best_product['vendor']}")
        
        return {
            'name': best_product.get('name', 'Unknown'),
            'price': best_product.get('price', 0),
            'vendor': best_product.get('vendor', 'Unknown'),
            'link': best_product.get('link', ''),
            'all_options': sorted_products[:3]  # Top 3 options
        }
    
    def compare_and_rank(self, vendor_results: Dict[str, List[Dict]], 
                        top_n: int = 3) -> List[Dict]:
        """
        Compare all products and return top N ranked options.
        
        Args:
            vendor_results: Dictionary with vendor names as keys and product lists as values
            top_n: Number of top results to return
        
        Returns:
            List of ranked products
        """
        all_products = []
        
        # Flatten all products
        for vendor, products in vendor_results.items():
            for product in products:
                product['vendor'] = vendor
                all_products.append(product)
        
        if not all_products:
            return []
        
        # Score products (lower price = higher score)
        scored_products = []
        min_price = min(p.get('price', float('inf')) for p in all_products)
        max_price = max(p.get('price', 0) for p in all_products)
        price_range = max_price - min_price if max_price > min_price else 1
        
        for product in all_products:
            price = product.get('price', max_price)
            # Normalize price score (0-1, where 1 is best/cheapest)
            price_score = 1 - ((price - min_price) / price_range)
            
            # Availability score (assume all found products are available)
            availability_score = 1.0
            
            # Combined score
            total_score = (self.price_weight * price_score + 
                          self.availability_weight * availability_score)
            
            product['score'] = total_score
            product['price_score'] = price_score
            scored_products.append(product)
        
        # Sort by score (descending)
        ranked_products = sorted(scored_products, key=lambda x: x.get('score', 0), reverse=True)
        
        return ranked_products[:top_n]
    
    def analyze_product_match(self, search_query: str, product_name: str) -> float:
        """
        Analyze how well a product matches the search query.
        Returns a match score between 0 and 1.
        """
        query_words = set(search_query.lower().split())
        product_words = set(product_name.lower().split())
        
        if not query_words:
            return 0.0
        
        # Calculate Jaccard similarity
        intersection = query_words.intersection(product_words)
        union = query_words.union(product_words)
        
        similarity = len(intersection) / len(union) if union else 0.0
        return similarity
    
    def filter_by_relevance(self, vendor_results: Dict[str, List[Dict]], 
                           search_query: str, min_similarity: float = 0.3) -> Dict[str, List[Dict]]:
        """
        Filter products by relevance to search query.
        
        Args:
            vendor_results: Dictionary with vendor names as keys and product lists as values
            search_query: Original search query
            min_similarity: Minimum similarity score to include
        
        Returns:
            Filtered vendor results
        """
        filtered_results = {}
        
        for vendor, products in vendor_results.items():
            filtered_products = []
            for product in products:
                similarity = self.analyze_product_match(search_query, product.get('name', ''))
                if similarity >= min_similarity:
                    product['relevance_score'] = similarity
                    filtered_products.append(product)
            
            # Sort by relevance
            filtered_products.sort(key=lambda x: x.get('relevance_score', 0), reverse=True)
            filtered_results[vendor] = filtered_products
        
        return filtered_results
    
    def get_recommendation(self, product_name: str, 
                          vendor_results: Dict[str, List[Dict]]) -> Dict:
        """
        Get comprehensive recommendation for a product.
        
        Args:
            product_name: Name of the product
            vendor_results: Dictionary with vendor names as keys and product lists as values
        
        Returns:
            Dictionary with recommendation details
        """
        # Filter by relevance
        filtered_results = self.filter_by_relevance(vendor_results, product_name)
        
        # Find best deal
        best_deal = self.find_best_deal(filtered_results)
        
        if not best_deal:
            return {
                'product_name': product_name,
                'best_deal': None,
                'alternatives': [],
                'message': 'No suitable products found'
            }
        
        # Get top alternatives
        alternatives = self.compare_and_rank(filtered_results, top_n=3)
        
        return {
            'product_name': product_name,
            'best_deal': best_deal,
            'alternatives': alternatives,
            'total_options': sum(len(products) for products in filtered_results.values()),
            'vendors_checked': list(filtered_results.keys())
        }

