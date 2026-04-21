"""
Base Web Crawler Module for B2B Marketplace Data Collection

This module provides a robust foundation for scraping B2B marketplaces
with proper error handling, rate limiting, and data validation.
"""

import json
import time
import random
from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any
from urllib.parse import urljoin, urlparse
import requests
from bs4 import BeautifulSoup
from fake_useragent import UserAgent
from loguru import logger
from retrying import retry
import pandas as pd


class BaseCrawler(ABC):
    """
    Abstract base class for B2B marketplace crawlers.
    Provides common functionality for web scraping with ethical practices.
    """
    
    def __init__(self, base_url: str, delay_range: tuple = (2, 5)):
        """
        Initialize the crawler with base URL and delay settings.
        
        Args:
            base_url: Base URL of the marketplace
            delay_range: Tuple of (min, max) seconds between requests
        """
        self.base_url = base_url
        self.delay_range = delay_range
        self.session = requests.Session()
        self.ua = UserAgent()
        self.session.headers.update({
            'User-Agent': self.ua.random,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
        })
        self.scraped_data = []
        
    @retry(stop_max_attempt_number=3, wait_exponential_multiplier=1000, wait_exponential_max=10000)
    def make_request(self, url: str, params: Optional[Dict] = None) -> Optional[requests.Response]:
        """
        Make HTTP request with retry logic and error handling.
        
        Args:
            url: URL to request
            params: Query parameters
            
        Returns:
            Response object or None if failed
        """
        try:
            # Random delay to be respectful
            delay = random.uniform(*self.delay_range)
            time.sleep(delay)
            
            logger.info(f"Requesting: {url}")
            response = self.session.get(url, params=params, timeout=30)
            response.raise_for_status()
            return response
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Request failed for {url}: {e}")
            return None
    
    def get_page_content(self, url: str) -> Optional[BeautifulSoup]:
        """
        Get parsed HTML content from URL.
        
        Args:
            url: URL to fetch
            
        Returns:
            BeautifulSoup object or None if failed
        """
        response = self.make_request(url)
        if response and response.status_code == 200:
            return BeautifulSoup(response.content, 'html.parser')
        return None
    
    def validate_product_data(self, product_data: Dict) -> bool:
        """
        Validate that product data contains required fields.
        
        Args:
            product_data: Dictionary containing product information
            
        Returns:
            True if valid, False otherwise
        """
        required_fields = ['product_name', 'price', 'supplier_name']
        return all(field in product_data and product_data[field] for field in required_fields)
    
    def save_data(self, filename: str, format: str = 'json') -> None:
        """
        Save scraped data to file.
        
        Args:
            filename: Output filename
            format: File format ('json', 'csv', 'excel')
        """
        if not self.scraped_data:
            logger.warning("No data to save")
            return
            
        filepath = f"data/raw/{filename}"
        
        if format.lower() == 'json':
            with open(f"{filepath}.json", 'w', encoding='utf-8') as f:
                json.dump(self.scraped_data, f, indent=2, ensure_ascii=False)
                
        elif format.lower() == 'csv':
            df = pd.DataFrame(self.scraped_data)
            df.to_csv(f"{filepath}.csv", index=False, encoding='utf-8')
            
        elif format.lower() == 'excel':
            df = pd.DataFrame(self.scraped_data)
            df.to_excel(f"{filepath}.xlsx", index=False)
            
        logger.info(f"Saved {len(self.scraped_data)} products to {filepath}.{format}")
    
    @abstractmethod
    def get_category_urls(self) -> List[str]:
        """
        Get URLs for product categories to scrape.
        
        Returns:
            List of category URLs
        """
        pass
    
    @abstractmethod
    def extract_products_from_page(self, url: str) -> List[Dict]:
        """
        Extract product information from a category page.
        
        Args:
            url: Category page URL
            
        Returns:
            List of product dictionaries
        """
        pass
    
    @abstractmethod
    def get_product_details(self, product_url: str) -> Optional[Dict]:
        """
        Get detailed product information from product page.
        
        Args:
            product_url: URL of product page
            
        Returns:
            Product details dictionary or None
        """
        pass
    
    def scrape_category(self, category_url: str, max_products: int = 100) -> None:
        """
        Scrape all products from a category.
        
        Args:
            category_url: URL of category page
            max_products: Maximum products to collect from this category
        """
        logger.info(f"Starting to scrape category: {category_url}")
        products_collected = 0
        
        page = 1
        while products_collected < max_products:
            # Add pagination parameter if needed
            paginated_url = f"{category_url}?page={page}" if '?' not in category_url else f"{category_url}&page={page}"
            
            products = self.extract_products_from_page(paginated_url)
            if not products:
                logger.info(f"No more products found on page {page}")
                break
            
            for product in products:
                if products_collected >= max_products:
                    break
                    
                # Get detailed product information
                if 'product_url' in product:
                    detailed_product = self.get_product_details(product['product_url'])
                    if detailed_product and self.validate_product_data(detailed_product):
                        self.scraped_data.append(detailed_product)
                        products_collected += 1
                        logger.info(f"Collected {products_collected}/{max_products} products")
                else:
                    if self.validate_product_data(product):
                        self.scraped_data.append(product)
                        products_collected += 1
            
            page += 1
            
        logger.info(f"Finished scraping {category_url}. Collected {products_collected} products")
    
    def run(self, categories: Optional[List[str]] = None, max_products_per_category: int = 500) -> None:
        """
        Run the complete scraping process.
        
        Args:
            categories: List of categories to scrape (if None, scrape all)
            max_products_per_category: Maximum products per category
        """
        logger.info("Starting B2B marketplace scraping")
        
        category_urls = self.get_category_urls()
        if categories:
            # Filter categories if specified
            category_urls = [url for url in category_urls if any(cat.lower() in url.lower() for cat in categories)]
        
        for category_url in category_urls:
            try:
                self.scrape_category(category_url, max_products_per_category)
            except Exception as e:
                logger.error(f"Error scraping category {category_url}: {e}")
                continue
        
        logger.info(f"Scraping completed. Total products collected: {len(self.scraped_data)}")


class ProductDataStructure:
    """
    Standard structure for product data across different marketplaces.
    """
    
    @staticmethod
    def get_template() -> Dict[str, Any]:
        """
        Get template for product data structure.
        
        Returns:
            Dictionary with all expected fields
        """
        return {
            'product_name': '',
            'price': '',
            'supplier_name': '',
            'location': '',
            'product_description': '',
            'image_urls': [],
            'specifications': {},
            'minimum_order_quantity': '',
            'rating': '',
            'reviews_count': '',
            'contact_information': {
                'phone': '',
                'email': '',
                'website': ''
            },
            'product_url': '',
            'category': '',
            'scraped_timestamp': '',
            'marketplace': ''
        }
