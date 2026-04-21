#!/usr/bin/env python3
"""
B2B Marketplace Data Engineering Challenge - Main Entry Point

This script provides a user-friendly interface to run the complete data pipeline:
1. Web scraping from B2B marketplaces
2. Data cleaning and processing
3. Exploratory data analysis with visualizations

Usage:
    python main.py --scrape --categories electronics,industrial
    python main.py --clean --input data/raw/products.json --output data/processed/cleaned_products.csv
    python main.py --analyze --input data/processed/cleaned_products.csv
    python main.py --full-pipeline --categories electronics,industrial
"""

import argparse
import sys
import os
from pathlib import Path
from loguru import logger
import json

# Add src to path
sys.path.append(str(Path(__file__).parent / "src"))

from src.crawler import IndiaMARTCrawler
from src.data_processing import DataCleaner
from src.eda import ExploratoryDataAnalysis


def setup_logging():
    """Setup logging configuration."""
    logger.remove()
    logger.add(
        sys.stdout,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        level="INFO"
    )
    logger.add(
        "logs/data_engineering_challenge.log",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
        level="DEBUG",
        rotation="10 MB",
        retention="7 days"
    )


def run_scraping(categories: list = None, max_products: int = 500):
    """
    Run web scraping for specified categories.
    
    Args:
        categories: List of categories to scrape
        max_products: Maximum products per category
    """
    logger.info("Starting web scraping...")
    
    try:
        # Initialize crawler
        crawler = IndiaMARTCrawler()
        
        # Run scraping
        crawler.run(categories=categories, max_products_per_category=max_products)
        
        # Save data
        timestamp = crawler.scraped_data[0].get('scraped_timestamp', 'unknown').split('T')[0] if crawler.scraped_data else 'unknown'
        filename = f"indiamart_products_{timestamp}"
        crawler.save_data(filename, format='json')
        crawler.save_data(filename, format='csv')
        
        logger.info(f"Scraping completed. Data saved as {filename}")
        
    except Exception as e:
        logger.error(f"Scraping failed: {e}")
        raise


def run_data_cleaning(input_file: str, output_file: str):
    """
    Run data cleaning and processing.
    
    Args:
        input_file: Path to raw data file
        output_file: Path to save cleaned data
    """
    logger.info("Starting data cleaning...")
    
    try:
        # Initialize cleaner
        cleaner = DataCleaner()
        
        # Clean data
        cleaned_data, stats = cleaner.clean_data(input_file, output_file)
        
        # Save cleaning statistics
        stats_file = output_file.replace('.csv', '_stats.json').replace('.json', '_stats.json')
        with open(stats_file, 'w') as f:
            json.dump(stats, f, indent=2)
        
        logger.info(f"Data cleaning completed. Cleaned data saved to {output_file}")
        logger.info(f"Cleaning statistics saved to {stats_file}")
        
        # Print summary
        print(f"\n{'='*50}")
        print("DATA CLEANING SUMMARY")
        print(f"{'='*50}")
        print(f"Total records: {stats['cleaning_stats']['total_records']}")
        print(f"Cleaned records: {stats['cleaning_stats']['cleaned_records']}")
        print(f"Duplicates removed: {stats['cleaning_stats']['duplicates_removed']}")
        print(f"Missing values filled: {stats['cleaning_stats']['missing_values_filled']}")
        print(f"Invalid prices removed: {stats['cleaning_stats']['invalid_prices_removed']}")
        print(f"{'='*50}\n")
        
    except Exception as e:
        logger.error(f"Data cleaning failed: {e}")
        raise


def run_eda(input_file: str):
    """
    Run exploratory data analysis.
    
    Args:
        input_file: Path to cleaned data file
    """
    logger.info("Starting exploratory data analysis...")
    
    try:
        # Load data
        import pandas as pd
        if input_file.endswith('.json'):
            data = pd.read_json(input_file)
        elif input_file.endswith('.csv'):
            data = pd.read_csv(input_file)
        elif input_file.endswith('.xlsx'):
            data = pd.read_excel(input_file)
        else:
            raise ValueError("Unsupported file format")
        
        # Initialize EDA
        eda = ExploratoryDataAnalysis(data)
        
        # Generate comprehensive report
        report = eda.generate_comprehensive_report()
        
        # Save visualizations
        eda.save_visualizations()
        
        # Export insights
        eda.export_insights()
        
        logger.info("EDA completed successfully")
        
        # Print insights
        print(f"\n{'='*50}")
        print("EXPLORATORY DATA ANALYSIS INSIGHTS")
        print(f"{'='*50}")
        
        for i, insight in enumerate(report['insights'], 1):
            print(f"{i}. {insight}")
        
        print(f"\n{'='*50}")
        print("RECOMMENDATIONS")
        print(f"{'='*50}")
        
        for i, rec in enumerate(report['recommendations'], 1):
            print(f"{i}. {rec}")
        
        print(f"\n{'='*50}")
        print("DATASET SUMMARY")
        print(f"{'='*50}")
        summary = report['summary_statistics']['dataset_overview']
        print(f"Total records: {summary['total_records']}")
        print(f"Total columns: {summary['total_columns']}")
        print(f"Memory usage: {summary['memory_usage_mb']} MB")
        print(f"{'='*50}\n")
        
    except Exception as e:
        logger.error(f"EDA failed: {e}")
        raise


def run_full_pipeline(categories: list = None, max_products: int = 500):
    """
    Run the complete data pipeline.
    
    Args:
        categories: List of categories to scrape
        max_products: Maximum products per category
    """
    logger.info("Starting full pipeline...")
    
    try:
        # Step 1: Scraping
        print("\n" + "="*50)
        print("STEP 1: WEB SCRAPING")
        print("="*50)
        run_scraping(categories, max_products)
        
        # Step 2: Data Cleaning
        print("\n" + "="*50)
        print("STEP 2: DATA CLEANING")
        print("="*50)
        
        # Find the most recent raw data file
        data_dir = Path("data/raw")
        json_files = list(data_dir.glob("indiamart_products_*.json"))
        if not json_files:
            raise FileNotFoundError("No raw data files found")
        
        latest_file = max(json_files, key=lambda x: x.stat().st_mtime)
        cleaned_file = f"data/processed/{latest_file.stem}_cleaned.csv"
        
        run_data_cleaning(str(latest_file), cleaned_file)
        
        # Step 3: EDA
        print("\n" + "="*50)
        print("STEP 3: EXPLORATORY DATA ANALYSIS")
        print("="*50)
        run_eda(cleaned_file)
        
        print("\n" + "="*50)
        print("PIPELINE COMPLETED SUCCESSFULLY!")
        print("="*50)
        print("Check the following directories for results:")
        print("- data/raw/ - Raw scraped data")
        print("- data/processed/ - Cleaned data and statistics")
        print("- visualizations/ - Interactive charts and graphs")
        print("- logs/ - Detailed execution logs")
        print("="*50)
        
    except Exception as e:
        logger.error(f"Pipeline failed: {e}")
        raise


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="B2B Marketplace Data Engineering Challenge",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Scrape specific categories
  python main.py --scrape --categories electronics,industrial
  
  # Clean data
  python main.py --clean --input data/raw/products.json --output data/processed/cleaned.csv
  
  # Run EDA
  python main.py --analyze --input data/processed/cleaned.csv
  
  # Run full pipeline
  python main.py --full-pipeline --categories electronics,industrial
        """
    )
    
    parser.add_argument('--scrape', action='store_true', help='Run web scraping')
    parser.add_argument('--clean', action='store_true', help='Run data cleaning')
    parser.add_argument('--analyze', action='store_true', help='Run exploratory data analysis')
    parser.add_argument('--full-pipeline', action='store_true', help='Run complete pipeline')
    
    parser.add_argument('--categories', type=str, help='Comma-separated list of categories to scrape')
    parser.add_argument('--max-products', type=int, default=500, help='Maximum products per category')
    
    parser.add_argument('--input', type=str, help='Input file path')
    parser.add_argument('--output', type=str, help='Output file path')
    
    args = parser.parse_args()
    
    # Setup logging
    setup_logging()
    
    # Create necessary directories
    os.makedirs("data/raw", exist_ok=True)
    os.makedirs("data/processed", exist_ok=True)
    os.makedirs("visualizations", exist_ok=True)
    os.makedirs("logs", exist_ok=True)
    
    try:
        if args.full_pipeline:
            categories = args.categories.split(',') if args.categories else None
            run_full_pipeline(categories, args.max_products)
            
        elif args.scrape:
            categories = args.categories.split(',') if args.categories else None
            run_scraping(categories, args.max_products)
            
        elif args.clean:
            if not args.input or not args.output:
                print("Error: --input and --output required for data cleaning")
                sys.exit(1)
            run_data_cleaning(args.input, args.output)
            
        elif args.analyze:
            if not args.input:
                print("Error: --input required for EDA")
                sys.exit(1)
            run_eda(args.input)
            
        else:
            parser.print_help()
            
    except KeyboardInterrupt:
        logger.info("Process interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Execution failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
