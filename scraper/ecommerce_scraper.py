"""
E-commerce Scraper Module
Scrapes product information from Amazon, Flipkart, and Reliance Digital.
"""

import requests
from bs4 import BeautifulSoup
import json
import time
from typing import List, Dict, Optional
from urllib.parse import quote_plus
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EcommerceScraper:
    """Scrapes product data from multiple e-commerce websites."""
    
    def __init__(self):
        """Initialize scraper with headers to mimic browser requests."""
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
        }
        self.session = requests.Session()
        self.session.headers.update(self.headers)
    
    def search_amazon(self, product_name: str) -> List[Dict]:
        """
        Search for products on Amazon.
        Returns list of product dictionaries with name, price, and link.
        """
        try:
            search_query = quote_plus(product_name)
            url = f"https://www.amazon.in/s?k={search_query}"
            
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            products = []
            
            # Amazon product containers
            items = soup.find_all('div', {'data-component-type': 's-search-result'})
            
            for item in items[:5]:  # Limit to top 5 results
                try:
                    # Product name
                    name_elem = item.find('h2', class_='a-size-mini')
                    if not name_elem:
                        name_elem = item.find('span', class_='a-text-normal')
                    name = name_elem.get_text(strip=True) if name_elem else "N/A"
                    
                    # Product link
                    link_elem = item.find('a', class_='a-link-normal')
                    link = "https://www.amazon.in" + link_elem['href'] if link_elem else None
                    
                    # Price
                    price_elem = item.find('span', class_='a-price-whole')
                    if not price_elem:
                        price_elem = item.find('span', class_='a-offscreen')
                    price_text = price_elem.get_text(strip=True) if price_elem else "0"
                    
                    # Clean price
                    price = float(price_text.replace(',', '').replace('₹', '').replace('Rs.', '').strip())
                    
                    if name and link and price > 0:
                        products.append({
                            'name': name,
                            'price': price,
                            'link': link,
                            'vendor': 'Amazon'
                        })
                except Exception as e:
                    logger.warning(f"Error parsing Amazon product: {e}")
                    continue
            
            return products
            
        except Exception as e:
            logger.error(f"Error scraping Amazon: {e}")
            return []
    
    def search_flipkart(self, product_name: str) -> List[Dict]:
        """
        Search for products on Flipkart.
        Returns list of product dictionaries with name, price, and link.
        """
        try:
            search_query = quote_plus(product_name)
            url = f"https://www.flipkart.com/search?q={search_query}"
            
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            products = []
            
            # Flipkart product containers
            items = soup.find_all('div', class_='_1AtVbE')
            
            for item in items[:5]:  # Limit to top 5 results
                try:
                    # Product name
                    name_elem = item.find('a', class_='s1Q9rs')
                    if not name_elem:
                        name_elem = item.find('div', class_='_4rR01T')
                    name = name_elem.get_text(strip=True) if name_elem else None
                    
                    # Product link
                    link_elem = item.find('a', class_='s1Q9rs')
                    if not link_elem:
                        link_elem = item.find('a', class_='_1fQZEK')
                    link = "https://www.flipkart.com" + link_elem['href'] if link_elem and link_elem.get('href') else None
                    
                    # Price
                    price_elem = item.find('div', class_='_30jeq3')
                    if not price_elem:
                        price_elem = item.find('div', class_='_25b18c')
                    price_text = price_elem.get_text(strip=True) if price_elem else "0"
                    
                    # Clean price
                    price = float(price_text.replace(',', '').replace('₹', '').replace('Rs.', '').strip())
                    
                    if name and link and price > 0:
                        products.append({
                            'name': name,
                            'price': price,
                            'link': link,
                            'vendor': 'Flipkart'
                        })
                except Exception as e:
                    logger.warning(f"Error parsing Flipkart product: {e}")
                    continue
            
            return products
            
        except Exception as e:
            logger.error(f"Error scraping Flipkart: {e}")
            return []
    
    def search_reliance_digital(self, product_name: str) -> List[Dict]:
        """
        Search for products on Reliance Digital.
        Returns list of product dictionaries with name, price, and link.
        """
        try:
            search_query = quote_plus(product_name)
            url = f"https://www.reliancedigital.in/search?q={search_query}"
            
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            products = []
            
            # Reliance Digital product containers
            items = soup.find_all('div', class_='sp')
            
            for item in items[:5]:  # Limit to top 5 results
                try:
                    # Product name
                    name_elem = item.find('p', class_='sp__name')
                    if not name_elem:
                        name_elem = item.find('a', class_='sp__name')
                    name = name_elem.get_text(strip=True) if name_elem else None
                    
                    # Product link
                    link_elem = item.find('a', class_='sp__name')
                    if not link_elem:
                        link_elem = item.find('a')
                    link = "https://www.reliancedigital.in" + link_elem['href'] if link_elem and link_elem.get('href') else None
                    
                    # Price
                    price_elem = item.find('span', class_='TextWeb__Text-sc-1cyx778-0')
                    if not price_elem:
                        price_elem = item.find('div', class_='sp__price')
                    price_text = price_elem.get_text(strip=True) if price_elem else "0"
                    
                    # Clean price
                    price = float(price_text.replace(',', '').replace('₹', '').replace('Rs.', '').strip())
                    
                    if name and link and price > 0:
                        products.append({
                            'name': name,
                            'price': price,
                            'link': link,
                            'vendor': 'Reliance Digital'
                        })
                except Exception as e:
                    logger.warning(f"Error parsing Reliance Digital product: {e}")
                    continue
            
            return products
            
        except Exception as e:
            logger.error(f"Error scraping Reliance Digital: {e}")
            return []
    
    def search_all_vendors(self, product_name: str) -> Dict[str, List[Dict]]:
        """
        Search all vendors for a product.
        Returns dictionary with vendor names as keys and product lists as values.
        """
        results = {
            'Amazon': [],
            'Flipkart': [],
            'Reliance Digital': []
        }
        
        logger.info(f"Searching for '{product_name}' across all vendors...")
        
        # Search Amazon
        results['Amazon'] = self.search_amazon(product_name)
        time.sleep(1)  # Rate limiting
        
        # Search Flipkart
        results['Flipkart'] = self.search_flipkart(product_name)
        time.sleep(1)  # Rate limiting
        
        # Search Reliance Digital
        results['Reliance Digital'] = self.search_reliance_digital(product_name)
        
        return results
    
    def get_results_json(self, product_name: str) -> str:
        """
        Get search results in JSON format.
        """
        results = self.search_all_vendors(product_name)
        return json.dumps(results, indent=2, ensure_ascii=False)

