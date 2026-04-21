#!/usr/bin/env python3
"""
Setup script for B2B Marketplace Data Engineering Challenge

This script provides easy installation and setup for the project.
"""

import subprocess
import sys
import os
from pathlib import Path


def check_python_version():
    """Check if Python version is compatible."""
    if sys.version_info < (3, 8):
        print("Error: Python 3.8 or higher is required.")
        print(f"Current version: {sys.version}")
        sys.exit(1)
    print(f"Python version {sys.version_info.major}.{sys.version_info.minor} - OK")


def install_requirements():
    """Install required packages."""
    print("Installing required packages...")
    try:
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "-r", "requirements.txt"
        ])
        print("Requirements installed successfully!")
    except subprocess.CalledProcessError as e:
        print(f"Error installing requirements: {e}")
        sys.exit(1)


def create_directories():
    """Create necessary directories."""
    directories = [
        "data/raw",
        "data/processed", 
        "visualizations",
        "logs",
        "tests"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"Created directory: {directory}")


def setup_environment():
    """Set up environment configuration."""
    env_file = Path(".env")
    if not env_file.exists():
        env_content = """# B2B Marketplace Data Engineering Challenge Environment Configuration

# Scraping Configuration
SCRAPING_DELAY_MIN=2
SCRAPING_DELAY_MAX=5
MAX_PRODUCTS_PER_CATEGORY=500

# Data Processing
DATA_QUALITY_THRESHOLD=90
MAX_MISSING_PERCENTAGE=10

# Visualization
VISUALIZATION_THEME=seaborn
CHART_DPI=300

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/data_engineering_challenge.log
"""
        with open(env_file, "w") as f:
            f.write(env_content)
        print("Created .env configuration file")
    else:
        print(".env file already exists")


def run_tests():
    """Run basic tests to verify setup."""
    print("Running basic setup tests...")
    
    try:
        # Test imports
        import pandas as pd
        import numpy as np
        import matplotlib.pyplot as plt
        import seaborn as sns
        import plotly.express as px
        from bs4 import BeautifulSoup
        import requests
        print("All required packages imported successfully!")
        
        # Test our modules
        sys.path.append("src")
        from src.crawler import BaseCrawler, IndiaMARTCrawler
        from src.data_processing import DataCleaner
        from src.eda import ExploratoryDataAnalysis
        print("All custom modules imported successfully!")
        
        print("Setup tests passed!")
        
    except ImportError as e:
        print(f"Import error: {e}")
        print("Setup failed. Please check requirements installation.")
        return False
    
    return True


def main():
    """Main setup function."""
    print("="*60)
    print("B2B Marketplace Data Engineering Challenge - Setup")
    print("="*60)
    
    # Check Python version
    check_python_version()
    
    # Install requirements
    install_requirements()
    
    # Create directories
    create_directories()
    
    # Setup environment
    setup_environment()
    
    # Run tests
    if run_tests():
        print("\n" + "="*60)
        print("SETUP COMPLETED SUCCESSFULLY!")
        print("="*60)
        print("\nNext steps:")
        print("1. Run the full pipeline:")
        print("   python main.py --full-pipeline")
        print("\n2. Or run individual components:")
        print("   python main.py --scrape --categories electronics,industrial")
        print("   python main.py --clean --input data/raw/products.json --output data/processed/cleaned.csv")
        print("   python main.py --analyze --input data/processed/cleaned.csv")
        print("\n3. Open the demo notebook:")
        print("   jupyter notebook notebooks/eda_demo.ipynb")
        print("\n4. Check the documentation:")
        print("   cat README.md")
        print("="*60)
    else:
        print("\nSetup failed. Please check the error messages above.")
        sys.exit(1)


if __name__ == "__main__":
    main()
