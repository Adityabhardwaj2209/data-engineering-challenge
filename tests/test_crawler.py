#!/usr/bin/env python3
"""
Test suite for web crawler functionality
"""

import unittest
import sys
import os
from pathlib import Path
import json
from unittest.mock import Mock, patch, MagicMock

# Add src to path
sys.path.append(str(Path(__file__).parent.parent / "src"))

from src.crawler.base_crawler import BaseCrawler, ProductDataStructure
from src.crawler.indiamart_crawler import IndiaMARTCrawler


class TestBaseCrawler(unittest.TestCase):
    """Test cases for BaseCrawler class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.crawler = BaseCrawler("https://example.com", delay_range=(1, 2))
    
    def test_initialization(self):
        """Test crawler initialization."""
        self.assertEqual(self.crawler.base_url, "https://example.com")
        self.assertEqual(self.crawler.delay_range, (1, 2))
        self.assertIsNotNone(self.crawler.session)
        self.assertEqual(len(self.crawler.scraped_data), 0)
    
    def test_product_data_structure_template(self):
        """Test product data structure template."""
        template = ProductDataStructure.get_template()
        required_fields = [
            'product_name', 'price', 'supplier_name', 'location',
            'product_description', 'image_urls', 'specifications',
            'minimum_order_quantity', 'rating', 'reviews_count',
            'contact_information', 'product_url', 'category',
            'scraped_timestamp', 'marketplace'
        ]
        
        for field in required_fields:
            self.assertIn(field, template)
    
    def test_validate_product_data(self):
        """Test product data validation."""
        # Valid data
        valid_data = {
            'product_name': 'Test Product',
            'price': '$100',
            'supplier_name': 'Test Supplier'
        }
        self.assertTrue(self.crawler.validate_product_data(valid_data))
        
        # Invalid data - missing required field
        invalid_data = {
            'product_name': 'Test Product',
            'price': '$100'
        }
        self.assertFalse(self.crawler.validate_product_data(invalid_data))
        
        # Invalid data - empty required field
        invalid_data2 = {
            'product_name': '',
            'price': '$100',
            'supplier_name': 'Test Supplier'
        }
        self.assertFalse(self.crawler.validate_product_data(invalid_data2))


class TestIndiaMARTCrawler(unittest.TestCase):
    """Test cases for IndiaMARTCrawler class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.crawler = IndiaMARTCrawler()
    
    def test_initialization(self):
        """Test IndiaMART crawler initialization."""
        self.assertEqual(self.crawler.base_url, "https://www.indiamart.com")
        self.assertEqual(self.crawler.marketplace_name, "IndiaMART")
        self.assertEqual(self.crawler.delay_range, (3, 6))
    
    def test_get_category_urls(self):
        """Test category URL generation."""
        categories = self.crawler.get_category_urls()
        self.assertIsInstance(categories, list)
        self.assertGreater(len(categories), 0)
        
        for url in categories:
            self.assertTrue(url.startswith("https://www.indiamart.com"))
    
    @patch('src.crawler.indiamart_crawler.BeautifulSoup')
    def test_extract_products_from_page(self, mock_soup):
        """Test product extraction from page."""
        # Mock HTML structure
        mock_response = Mock()
        mock_response.find_all.return_value = [
            self._create_mock_product_card(
                name="Test Product",
                price="$100",
                supplier="Test Supplier",
                location="Mumbai",
                url="https://example.com/product/1"
            )
        ]
        
        mock_soup_instance = Mock()
        mock_soup_instance.find_all.return_value = mock_response.find_all.return_value
        mock_soup.return_value = mock_soup_instance
        
        # Mock the get_page_content method
        self.crawler.get_page_content = Mock(return_value=mock_soup_instance)
        
        products = self.crawler.extract_products_from_page("https://example.com/category")
        
        self.assertIsInstance(products, list)
        if products:
            product = products[0]
            self.assertIn('product_name', product)
            self.assertIn('price', product)
            self.assertIn('supplier_name', product)
    
    def test_extract_category_from_url(self):
        """Test category extraction from URL."""
        url1 = "https://www.indiamart.com/computer-peripherals/laptops/"
        category1 = self.crawler._extract_category_from_url(url1)
        self.assertEqual(category1, "Computer Peripherals")
        
        url2 = "https://www.indiamart.com/industrial-machinery/"
        category2 = self.crawler._extract_category_from_url(url2)
        self.assertEqual(category2, "Industrial Machinery")
        
        url3 = "https://www.indiamart.com/unknown-category/"
        category3 = self.crawler._extract_category_from_url(url3)
        self.assertEqual(category3, "Unknown Category")
    
    def _create_mock_product_card(self, name, price, supplier, location, url):
        """Helper method to create mock product card."""
        mock_card = Mock()
        
        # Mock different elements
        def mock_find(tag_or_class, class_name=None):
            if tag_or_class == 'h2' or class_name == 'prd-name':
                mock_elem = Mock()
                mock_elem.get_text.return_value = name
                return mock_elem
            elif tag_or_class == 'a' and class_name is None:
                mock_elem = Mock()
                mock_elem.__getitem__ = Mock(return_value=url)
                return mock_elem
            elif class_name == 'price':
                mock_elem = Mock()
                mock_elem.get_text.return_value = price
                return mock_elem
            elif class_name == 'cmp-name':
                mock_elem = Mock()
                mock_elem.get_text.return_value = supplier
                return mock_elem
            elif class_name == 'loc':
                mock_elem = Mock()
                mock_elem.get_text.return_value = location
                return mock_elem
            return None
        
        mock_card.find = Mock(side_effect=mock_find)
        return mock_card


class TestDataProcessing(unittest.TestCase):
    """Test cases for data processing functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        sys.path.append(str(Path(__file__).parent.parent / "src"))
        from src.data_processing import DataCleaner
        self.cleaner = DataCleaner()
        
        # Create sample data
        self.sample_data = {
            'product_name': ['Product 1', 'Product 2', 'Product 3'],
            'price': ['$100', 'Rs 200', '300'],
            'supplier_name': ['Supplier A', 'Supplier B', 'Supplier A'],
            'location': ['Mumbai', 'Delhi', ''],
            'category': ['Electronics', 'Electronics', 'Industrial']
        }
    
    def test_initialization(self):
        """Test data cleaner initialization."""
        self.assertEqual(self.cleaner.cleaning_stats['total_records'], 0)
        self.assertEqual(self.cleaner.cleaning_stats['cleaned_records'], 0)
    
    def test_extract_numeric_price(self):
        """Test numeric price extraction."""
        test_cases = [
            ('$100', 100.0),
            ('Rs 200', 200.0),
            ('300', 300.0),
            ('$1,000.50', 1000.5),
            ('Invalid', None),
            ('', None)
        ]
        
        for price_str, expected in test_cases:
            result = self.cleaner._extract_numeric_price(price_str)
            self.assertEqual(result, expected, f"Failed for price: {price_str}")
    
    def test_standardize_location(self):
        """Test location standardization."""
        test_cases = [
            ('mumbai', 'Mumbai'),
            ('DELHI', 'Delhi'),
            ('Bangalore, India', 'Bangalore'),
            ('', 'Unknown'),
            ('  pune  ', 'Pune')
        ]
        
        for location, expected in test_cases:
            result = self.cleaner._standardize_location(location)
            self.assertEqual(result, expected, f"Failed for location: {location}")


class TestEDA(unittest.TestCase):
    """Test cases for EDA functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        sys.path.append(str(Path(__file__).parent.parent / "src"))
        from src.eda import ExploratoryDataAnalysis
        import pandas as pd
        import numpy as np
        
        # Create sample data
        np.random.seed(42)
        self.sample_df = pd.DataFrame({
            'product_name_cleaned': [f'Product {i}' for i in range(50)],
            'supplier_name_cleaned': [f'Supplier {i%5}' for i in range(50)],
            'price_numeric': np.random.uniform(100, 1000, 50),
            'location_standardized': np.random.choice(['Mumbai', 'Delhi', 'Bangalore'], 50),
            'category_standardized': np.random.choice(['Electronics', 'Industrial'], 50),
            'description_length': np.random.randint(50, 200, 50)
        })
        
        self.eda = ExploratoryDataAnalysis(self.sample_df)
    
    def test_initialization(self):
        """Test EDA initialization."""
        self.assertEqual(len(self.eda.data), 50)
        self.assertEqual(len(self.eda.figures), 0)
        self.assertEqual(len(self.eda.insights), 0)
    
    def test_generate_summary_statistics(self):
        """Test summary statistics generation."""
        summary = self.eda.generate_summary_statistics()
        
        self.assertIn('dataset_overview', summary)
        self.assertIn('numeric_stats', summary)
        self.assertIn('categorical_stats', summary)
        
        # Check dataset overview
        overview = summary['dataset_overview']
        self.assertEqual(overview['total_records'], 50)
        self.assertGreater(overview['total_columns'], 0)
    
    def test_generate_insights(self):
        """Test insights generation."""
        # Test price insights
        price_insights = self.eda._generate_price_insights()
        self.assertIsInstance(price_insights, list)
        
        # Test geographic insights
        geo_insights = self.eda._generate_geographic_insights()
        self.assertIsInstance(geo_insights, list)
        
        # Test category insights
        category_insights = self.eda._generate_category_insights()
        self.assertIsInstance(category_insights, list)
        
        # Test supplier insights
        supplier_insights = self.eda._generate_supplier_insights()
        self.assertIsInstance(supplier_insights, list)


def run_tests():
    """Run all tests."""
    print("="*60)
    print("B2B Marketplace Data Engineering Challenge - Test Suite")
    print("="*60)
    
    # Create test suite
    test_suite = unittest.TestSuite()
    
    # Add test cases
    test_classes = [
        TestBaseCrawler,
        TestIndiaMARTCrawler,
        TestDataProcessing,
        TestEDA
    ]
    
    for test_class in test_classes:
        tests = unittest.TestLoader().loadTestsFromTestCase(test_class)
        test_suite.addTests(tests)
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    # Print results
    print("\n" + "="*60)
    print("TEST RESULTS")
    print("="*60)
    print(f"Tests run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"Success rate: {((result.testsRun - len(result.failures) - len(result.errors)) / result.testsRun * 100):.1f}%")
    
    if result.failures:
        print("\nFAILURES:")
        for test, traceback in result.failures:
            print(f"- {test}: {traceback}")
    
    if result.errors:
        print("\nERRORS:")
        for test, traceback in result.errors:
            print(f"- {test}: {traceback}")
    
    print("="*60)
    
    return result.wasSuccessful()


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
