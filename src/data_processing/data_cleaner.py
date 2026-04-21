"""
Data Cleaning and Processing Module

This module provides comprehensive data cleaning, validation, and transformation
functions for scraped B2B marketplace data.
"""

import pandas as pd
import numpy as np
import re
from typing import Dict, List, Optional, Tuple, Any
from loguru import logger
from datetime import datetime
import json


class DataCleaner:
    """
    Comprehensive data cleaning and processing class for B2B marketplace data.
    """
    
    def __init__(self):
        self.cleaning_stats = {
            'total_records': 0,
            'cleaned_records': 0,
            'duplicates_removed': 0,
            'missing_values_filled': 0,
            'invalid_prices_removed': 0,
            'invalid_locations_standardized': 0
        }
    
    def load_raw_data(self, file_path: str) -> pd.DataFrame:
        """
        Load raw data from various file formats.
        
        Args:
            file_path: Path to raw data file
            
        Returns:
            DataFrame with raw data
        """
        try:
            if file_path.endswith('.json'):
                df = pd.read_json(file_path)
            elif file_path.endswith('.csv'):
                df = pd.read_csv(file_path)
            elif file_path.endswith('.xlsx'):
                df = pd.read_excel(file_path)
            else:
                raise ValueError(f"Unsupported file format: {file_path}")
            
            logger.info(f"Loaded {len(df)} records from {file_path}")
            self.cleaning_stats['total_records'] = len(df)
            return df
            
        except Exception as e:
            logger.error(f"Error loading data from {file_path}: {e}")
            raise
    
    def clean_price_column(self, df: pd.DataFrame, price_column: str = 'price') -> pd.DataFrame:
        """
        Clean and standardize price information.
        
        Args:
            df: Input DataFrame
            price_column: Name of price column
            
        Returns:
            DataFrame with cleaned prices
        """
        logger.info("Cleaning price column...")
        
        def extract_numeric_price(price_str):
            """Extract numeric price from string."""
            if pd.isna(price_str) or price_str == '':
                return np.nan
            
            # Remove currency symbols and text
            cleaned = re.sub(r'[^\d.,]', '', str(price_str))
            
            # Handle different number formats
            if ',' in cleaned and '.' in cleaned:
                # Assume comma is thousands separator
                cleaned = cleaned.replace(',', '')
            elif ',' in cleaned:
                # Might be decimal separator in some formats
                if cleaned.count(',') == 1 and len(cleaned.split(',')[1]) <= 2:
                    cleaned = cleaned.replace(',', '.')
                else:
                    cleaned = cleaned.replace(',', '')
            
            try:
                return float(cleaned)
            except ValueError:
                return np.nan
        
        # Extract numeric prices
        df['price_numeric'] = df[price_column].apply(extract_numeric_price)
        
        # Remove records with invalid prices
        valid_prices = df['price_numeric'].notna()
        invalid_count = len(df) - valid_prices.sum()
        self.cleaning_stats['invalid_prices_removed'] = invalid_count
        
        df = df[valid_prices].copy()
        
        # Standardize price format
        df['price_standardized'] = df['price_numeric'].apply(
            lambda x: f"Rs {x:,.2f}" if pd.notna(x) else ''
        )
        
        logger.info(f"Cleaned prices. Removed {invalid_count} records with invalid prices")
        return df
    
    def clean_location_column(self, df: pd.DataFrame, location_column: str = 'location') -> pd.DataFrame:
        """
        Clean and standardize location information.
        
        Args:
            df: Input DataFrame
            location_column: Name of location column
            
        Returns:
            DataFrame with cleaned locations
        """
        logger.info("Cleaning location column...")
        
        def standardize_location(location_str):
            """Standardize location format."""
            if pd.isna(location_str) or location_str == '':
                return 'Unknown'
            
            location = str(location_str).strip()
            
            # Remove common prefixes/suffixes
            location = re.sub(r'\b(India|IN)\b', '', location, flags=re.IGNORECASE)
            location = re.sub(r'\b\d{6}\b', '', location)  # Remove pin codes
            
            # Capitalize properly
            location = ' '.join(word.capitalize() for word in location.split())
            
            return location.strip() if location.strip() else 'Unknown'
        
        df['location_standardized'] = df[location_column].apply(standardize_location)
        
        # Count standardized locations
        standardized_count = (df[location_column] != df['location_standardized']).sum()
        self.cleaning_stats['invalid_locations_standardized'] = standardized_count
        
        logger.info(f"Standardized {standardized_count} locations")
        return df
    
    def clean_text_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean text columns (product names, descriptions, etc.).
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame with cleaned text columns
        """
        logger.info("Cleaning text columns...")
        
        text_columns = ['product_name', 'supplier_name', 'product_description']
        
        for col in text_columns:
            if col in df.columns:
                def clean_text(text):
                    """Clean text content."""
                    if pd.isna(text) or text == '':
                        return ''
                    
                    text = str(text)
                    # Remove extra whitespace
                    text = re.sub(r'\s+', ' ', text)
                    # Remove special characters but keep basic punctuation
                    text = re.sub(r'[^\w\s\-\.,;:]', '', text)
                    # Strip and capitalize
                    text = text.strip()
                    
                    return text
                
                df[f'{col}_cleaned'] = df[col].apply(clean_text)
        
        return df
    
    def handle_missing_values(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Handle missing values in the dataset.
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame with handled missing values
        """
        logger.info("Handling missing values...")
        
        # Count missing values before
        missing_before = df.isnull().sum().sum()
        
        # Fill missing values based on column type
        for col in df.columns:
            if df[col].dtype == 'object':
                # Fill categorical with 'Unknown' or empty string
                if 'name' in col.lower() or 'description' in col.lower():
                    df[col] = df[col].fillna('')
                else:
                    df[col] = df[col].fillna('Unknown')
            elif df[col].dtype in ['int64', 'float64']:
                # Fill numeric with median or 0
                if 'price' in col.lower():
                    df[col] = df[col].fillna(df[col].median())
                else:
                    df[col] = df[col].fillna(0)
        
        # Count missing values after
        missing_after = df.isnull().sum().sum()
        filled_count = missing_before - missing_after
        self.cleaning_stats['missing_values_filled'] = filled_count
        
        logger.info(f"Filled {filled_count} missing values")
        return df
    
    def remove_duplicates(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Remove duplicate records based on key fields.
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame with duplicates removed
        """
        logger.info("Removing duplicates...")
        
        initial_count = len(df)
        
        # Define columns to check for duplicates
        duplicate_columns = ['product_name_cleaned', 'supplier_name_cleaned', 'price_numeric']
        available_columns = [col for col in duplicate_columns if col in df.columns]
        
        if available_columns:
            df = df.drop_duplicates(subset=available_columns, keep='first')
        
        duplicates_removed = initial_count - len(df)
        self.cleaning_stats['duplicates_removed'] = duplicates_removed
        
        logger.info(f"Removed {duplicates_removed} duplicate records")
        return df
    
    def standardize_categories(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Standardize product categories.
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame with standardized categories
        """
        logger.info("Standardizing categories...")
        
        if 'category' not in df.columns:
            df['category'] = 'Unknown'
            return df
        
        # Category mapping for standardization
        category_mapping = {
            'computer peripherals': 'Electronics',
            'computer': 'Electronics',
            'laptop': 'Electronics',
            'industrial machinery': 'Industrial Machinery',
            'machinery': 'Industrial Machinery',
            'electrical electronics': 'Electronics',
            'electrical': 'Electronics',
            'textile garments': 'Textiles',
            'textile': 'Textiles',
            'garments': 'Textiles',
            'chemicals': 'Chemicals',
            'food products': 'Food & Beverages',
            'food': 'Food & Beverages',
            'pharmaceuticals': 'Pharmaceuticals',
            'construction materials': 'Construction',
            'construction': 'Construction'
        }
        
        def standardize_category(category):
            """Standardize category name."""
            if pd.isna(category) or category == '':
                return 'Unknown'
            
            category_lower = str(category).lower().strip()
            return category_mapping.get(category_lower, category.title())
        
        df['category_standardized'] = df['category'].apply(standardize_category)
        
        return df
    
    def add_derived_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Add derived features for analysis.
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame with additional features
        """
        logger.info("Adding derived features...")
        
        # Price ranges
        if 'price_numeric' in df.columns:
            df['price_range'] = pd.cut(
                df['price_numeric'],
                bins=[0, 1000, 5000, 20000, 100000, float('inf')],
                labels=['Budget', 'Mid-Range', 'Premium', 'High-End', 'Luxury'],
                include_lowest=True
            )
        
        # Text length features
        if 'product_description_cleaned' in df.columns:
            df['description_length'] = df['product_description_cleaned'].str.len()
            df['description_word_count'] = df['product_description_cleaned'].str.split().str.len()
        
        # Location features
        if 'location_standardized' in df.columns:
            df['has_location'] = df['location_standardized'] != 'Unknown'
        
        # Image count
        if 'image_urls' in df.columns:
            df['image_count'] = df['image_urls'].apply(
                lambda x: len(x) if isinstance(x, list) else 0
            )
        
        return df
    
    def validate_data_quality(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Validate data quality and generate quality report.
        
        Args:
            df: Input DataFrame
            
        Returns:
            Data quality report
        """
        logger.info("Validating data quality...")
        
        quality_report = {
            'total_records': len(df),
            'completeness': {},
            'consistency': {},
            'validity': {}
        }
        
        # Completeness check
        for col in df.columns:
            completeness = (df[col].notna().sum() / len(df)) * 100
            quality_report['completeness'][col] = round(completeness, 2)
        
        # Consistency check
        if 'price_numeric' in df.columns:
            negative_prices = (df['price_numeric'] < 0).sum()
            quality_report['consistency']['negative_prices'] = negative_prices
        
        # Validity check
        required_fields = ['product_name_cleaned', 'supplier_name_cleaned', 'price_numeric']
        for field in required_fields:
            if field in df.columns:
                valid_count = df[field].notna().sum()
                quality_report['validity'][field] = {
                    'valid_count': valid_count,
                    'valid_percentage': round((valid_count / len(df)) * 100, 2)
                }
        
        return quality_report
    
    def clean_data(self, input_file: str, output_file: str) -> Tuple[pd.DataFrame, Dict]:
        """
        Complete data cleaning pipeline.
        
        Args:
            input_file: Path to raw data file
            output_file: Path to save cleaned data
            
        Returns:
            Tuple of (cleaned DataFrame, cleaning statistics)
        """
        logger.info(f"Starting data cleaning for {input_file}")
        
        # Load data
        df = self.load_raw_data(input_file)
        
        # Apply cleaning steps
        df = self.clean_price_column(df)
        df = self.clean_location_column(df)
        df = self.clean_text_columns(df)
        df = self.standardize_categories(df)
        df = self.handle_missing_values(df)
        df = self.remove_duplicates(df)
        df = self.add_derived_features(df)
        
        # Update statistics
        self.cleaning_stats['cleaned_records'] = len(df)
        
        # Validate quality
        quality_report = self.validate_data_quality(df)
        
        # Save cleaned data
        if output_file.endswith('.csv'):
            df.to_csv(output_file, index=False)
        elif output_file.endswith('.xlsx'):
            df.to_excel(output_file, index=False)
        elif output_file.endswith('.json'):
            df.to_json(output_file, orient='records', indent=2)
        
        logger.info(f"Data cleaning completed. Cleaned data saved to {output_file}")
        
        return df, {
            'cleaning_stats': self.cleaning_stats,
            'quality_report': quality_report
        }
