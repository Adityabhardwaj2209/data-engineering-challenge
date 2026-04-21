"""
Data Engineering Challenge - Main Package

This package provides a complete solution for B2B marketplace data collection,
processing, and analysis with user-friendly interfaces and comprehensive documentation.
"""

__version__ = "1.0.0"
__author__ = "Data Engineering Challenge"
__description__ = "B2B Marketplace Data Engineering Solution"

from .crawler import BaseCrawler, IndiaMARTCrawler, ProductDataStructure
from .data_processing import DataCleaner
from .eda import ExploratoryDataAnalysis

__all__ = [
    'BaseCrawler',
    'IndiaMARTCrawler', 
    'ProductDataStructure',
    'DataCleaner',
    'ExploratoryDataAnalysis'
]
