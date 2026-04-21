"""
IndiaMART Specific Web Crawler

This module implements a crawler specifically for IndiaMART marketplace,
extracting product information with proper data validation and error handling.
"""

import re
from typing import Dict, List, Optional
from urllib.parse import urljoin
from bs4 import BeautifulSoup
from loguru import logger
from datetime import datetime
from .base_crawler import BaseCrawler, ProductDataStructure


class IndiaMARTCrawler(BaseCrawler):
    """
    IndiaMART-specific crawler implementation.
    """
    
    def __init__(self):
        super().__init__(
            base_url="https://www.indiamart.com",
            delay_range=(3, 6)  # Conservative delay for IndiaMART
        )
        self.marketplace_name = "IndiaMART"
    
    def get_category_urls(self) -> List[str]:
        """
        Get URLs for major product categories on IndiaMART.
        
        Returns:
            List of category URLs
        """
        # Popular B2B categories on IndiaMART
        categories = [
            "https://www.indiamart.com/computer-peripherals/",
            "https://www.indiamart.com/industrial-machinery/",
            "https://www.indiamart.com/electrical-electronics/",
            "https://www.indiamart.com/textile-garments/",
            "https://www.indiamart.com/chemicals/",
            "https://www.indiamart.com/food-products/",
            "https://www.indiamart.com/pharmaceuticals/",
            "https://www.indiamart.com/construction-materials/"
        ]
        
        logger.info(f"Found {len(categories)} categories to scrape")
        return categories
    
    def extract_products_from_page(self, url: str) -> List[Dict]:
        """
        Extract product listings from a category page.
        
        Args:
            url: Category page URL
            
        Returns:
            List of basic product information
        """
        soup = self.get_page_content(url)
        if not soup:
            return []
        
        products = []
        
        # IndiaMART product cards (this selector may need updates based on current HTML structure)
        product_cards = soup.find_all('div', class_='prd-card') or soup.find_all('div', {'data-testid': 'product-card'})
        
        for card in product_cards:
            try:
                product = self._extract_basic_product_info(card)
                if product:
                    products.append(product)
            except Exception as e:
                logger.warning(f"Error extracting product from card: {e}")
                continue
        
        logger.info(f"Found {len(products)} products on page: {url}")
        return products
    
    def _extract_basic_product_info(self, card) -> Optional[Dict]:
        """
        Extract basic product information from a product card.
        
        Args:
            card: BeautifulSoup element representing product card
            
        Returns:
            Dictionary with basic product info
        """
        try:
            # Product name
            name_elem = card.find('h2') or card.find('h3') or card.find('a', class_='prd-name')
            product_name = name_elem.get_text(strip=True) if name_elem else ''
            
            # Product URL
            link_elem = card.find('a', href=True)
            product_url = urljoin(self.base_url, link_elem['href']) if link_elem else ''
            
            # Price
            price_elem = card.find('span', class_='price') or card.find('div', class_='prc')
            price = price_elem.get_text(strip=True) if price_elem else ''
            
            # Supplier name
            supplier_elem = card.find('div', class_='cmp-name') or card.find('span', class_='sup-name')
            supplier_name = supplier_elem.get_text(strip=True) if supplier_elem else ''
            
            # Location
            location_elem = card.find('div', class_='loc') or card.find('span', class_='city')
            location = location_elem.get_text(strip=True) if location_elem else ''
            
            if product_name and product_url:
                return {
                    'product_name': product_name,
                    'product_url': product_url,
                    'price': price,
                    'supplier_name': supplier_name,
                    'location': location,
                    'category': self._extract_category_from_url(product_url)
                }
            
        except Exception as e:
            logger.error(f"Error extracting basic product info: {e}")
        
        return None
    
    def get_product_details(self, product_url: str) -> Optional[Dict]:
        """
        Get detailed product information from product page.
        
        Args:
            product_url: URL of product page
            
        Returns:
            Complete product details dictionary
        """
        soup = self.get_page_content(product_url)
        if not soup:
            return None
        
        try:
            product = ProductDataStructure.get_template()
            product.update({
                'product_url': product_url,
                'marketplace': self.marketplace_name,
                'scraped_timestamp': datetime.now().isoformat()
            })
            
            # Extract detailed information
            product['product_name'] = self._get_text(soup, ['h1', '.prd-title', '.product-title'])
            product['price'] = self._get_price(soup)
            product['supplier_name'] = self._get_text(soup, ['.cmp-name', '.supplier-name', '.company-name'])
            product['location'] = self._get_text(soup, ['.loc', '.location', '.city'])
            product['product_description'] = self._get_description(soup)
            product['image_urls'] = self._get_image_urls(soup)
            product['specifications'] = self._get_specifications(soup)
            product['minimum_order_quantity'] = self._get_text(soup, ['.moq', '.min-order', '.min-qty'])
            product['rating'] = self._get_rating(soup)
            product['reviews_count'] = self._get_reviews_count(soup)
            product['contact_information'] = self._get_contact_info(soup)
            
            return product
            
        except Exception as e:
            logger.error(f"Error extracting product details from {product_url}: {e}")
            return None
    
    def _get_text(self, soup: BeautifulSoup, selectors: List[str]) -> str:
        """
        Get text content using multiple selectors.
        
        Args:
            soup: BeautifulSoup object
            selectors: List of CSS selectors to try
            
        Returns:
            Text content or empty string
        """
        for selector in selectors:
            elem = soup.select_one(selector)
            if elem:
                return elem.get_text(strip=True)
        return ''
    
    def _get_price(self, soup: BeautifulSoup) -> str:
        """
        Extract price information.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            Price string or empty string
        """
        price_selectors = [
            '.price', '.prc', '.amount', '.rs', 
            '[data-testid="price"]', '.product-price'
        ]
        
        for selector in price_selectors:
            elem = soup.select_one(selector)
            if elem:
                price_text = elem.get_text(strip=True)
                # Clean price text
                price_text = re.sub(r'[^\d.,\sRs$£]', '', price_text)
                return price_text
        
        return ''
    
    def _get_description(self, soup: BeautifulSoup) -> str:
        """
        Extract product description.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            Description text
        """
        desc_selectors = [
            '.description', '.desc', '.product-desc',
            '[data-testid="description"]', '.details'
        ]
        
        for selector in desc_selectors:
            elem = soup.select_one(selector)
            if elem:
                return elem.get_text(strip=True, separator=' ')
        
        return ''
    
    def _get_image_urls(self, soup: BeautifulSoup) -> List[str]:
        """
        Extract product image URLs.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            List of image URLs
        """
        images = []
        
        # Find all image elements
        img_elements = soup.find_all('img')
        for img in img_elements:
            src = img.get('src') or img.get('data-src')
            if src and ('product' in src.lower() or 'prd' in src.lower()):
                # Convert relative URLs to absolute
                if src.startswith('//'):
                    src = f'https:{src}'
                elif src.startswith('/'):
                    src = urljoin(self.base_url, src)
                images.append(src)
        
        return list(set(images))  # Remove duplicates
    
    def _get_specifications(self, soup: BeautifulSoup) -> Dict:
        """
        Extract product specifications.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            Dictionary of specifications
        """
        specs = {}
        
        # Look for specification tables or lists
        spec_tables = soup.find_all('table') or soup.find_all('.spec-list') or soup.find_all('.features')
        
        for table in spec_tables:
            rows = table.find_all('tr') if table.name == 'table' else table.find_all('li')
            
            for row in rows:
                if row.name == 'tr':
                    cells = row.find_all(['td', 'th'])
                    if len(cells) >= 2:
                        key = cells[0].get_text(strip=True)
                        value = cells[1].get_text(strip=True)
                        if key and value:
                            specs[key] = value
                else:
                    # Handle list items
                    text = row.get_text(strip=True)
                    if ':' in text:
                        key, value = text.split(':', 1)
                        specs[key.strip()] = value.strip()
        
        return specs
    
    def _get_rating(self, soup: BeautifulSoup) -> str:
        """
        Extract product rating.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            Rating string
        """
        rating_selectors = [
            '.rating', '.stars', '.rate', '[data-testid="rating"]'
        ]
        
        for selector in rating_selectors:
            elem = soup.select_one(selector)
            if elem:
                rating_text = elem.get_text(strip=True)
                # Extract numeric rating
                rating_match = re.search(r'(\d+\.?\d*)', rating_text)
                if rating_match:
                    return rating_match.group(1)
        
        return ''
    
    def _get_reviews_count(self, soup: BeautifulSoup) -> str:
        """
        Extract number of reviews.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            Reviews count string
        """
        review_selectors = [
            '.reviews', '.review-count', '.feedback', '[data-testid="reviews"]'
        ]
        
        for selector in review_selectors:
            elem = soup.select_one(selector)
            if elem:
                review_text = elem.get_text(strip=True)
                # Extract numeric count
                count_match = re.search(r'(\d+)', review_text)
                if count_match:
                    return count_match.group(1)
        
        return ''
    
    def _get_contact_info(self, soup: BeautifulSoup) -> Dict:
        """
        Extract contact information.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            Contact information dictionary
        """
        contact = {'phone': '', 'email': '', 'website': ''}
        
        # Phone
        phone_selectors = [
            '.phone', '.mobile', '.tel', '[data-testid="phone"]'
        ]
        contact['phone'] = self._get_text(soup, phone_selectors)
        
        # Email
        email_selectors = [
            '.email', '.mail', '[data-testid="email"]'
        ]
        contact['email'] = self._get_text(soup, email_selectors)
        
        # Website
        website_selectors = [
            '.website', '.site', '[data-testid="website"]'
        ]
        website_text = self._get_text(soup, website_selectors)
        if website_text and ('http' in website_text or 'www' in website_text):
            contact['website'] = website_text
        
        return contact
    
    def _extract_category_from_url(self, url: str) -> str:
        """
        Extract category name from product URL.
        
        Args:
            url: Product URL
            
        Returns:
            Category name
        """
        # Extract category from URL path
        path_parts = url.split('/')
        for part in path_parts:
            if part and part not in ['www.indiamart.com', 'impcat', 'prod']:
                return part.replace('-', ' ').title()
        return 'Unknown'
