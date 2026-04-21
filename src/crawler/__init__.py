"""
B2B Marketplace Web Crawlers Package

This package provides crawlers for various B2B marketplaces
with ethical scraping practices and robust data extraction.
"""

from .base_crawler import BaseCrawler, ProductDataStructure
from .indiamart_crawler import IndiaMARTCrawler

__all__ = [
    'BaseCrawler',
    'ProductDataStructure', 
    'IndiaMARTCrawler'
]

__version__ = "1.0.0"
__author__ = "Data Engineering Challenge"
