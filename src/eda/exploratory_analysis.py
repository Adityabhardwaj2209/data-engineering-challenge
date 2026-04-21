"""
Exploratory Data Analysis Module

This module provides comprehensive EDA functionality for B2B marketplace data
with statistical analysis, visualizations, and insights generation.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from typing import Dict, List, Tuple, Any, Optional
from loguru import logger
import warnings
warnings.filterwarnings('ignore')

# Set style
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")


class ExploratoryDataAnalysis:
    """
    Comprehensive EDA class for B2B marketplace data analysis.
    """
    
    def __init__(self, data: pd.DataFrame):
        """
        Initialize EDA with dataset.
        
        Args:
            data: Cleaned DataFrame for analysis
        """
        self.data = data.copy()
        self.figures = {}
        self.insights = []
        
        logger.info(f"EDA initialized with {len(data)} records")
    
    def generate_summary_statistics(self) -> Dict[str, Any]:
        """
        Generate comprehensive summary statistics.
        
        Returns:
            Dictionary with summary statistics
        """
        logger.info("Generating summary statistics...")
        
        summary = {
            'dataset_overview': {
                'total_records': len(self.data),
                'total_columns': len(self.data.columns),
                'memory_usage_mb': round(self.data.memory_usage(deep=True).sum() / 1024**2, 2)
            },
            'numeric_stats': {},
            'categorical_stats': {},
            'missing_values': {},
            'data_types': self.data.dtypes.to_dict()
        }
        
        # Numeric columns statistics
        numeric_cols = self.data.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            summary['numeric_stats'][col] = {
                'count': self.data[col].count(),
                'mean': round(self.data[col].mean(), 2),
                'median': round(self.data[col].median(), 2),
                'std': round(self.data[col].std(), 2),
                'min': self.data[col].min(),
                'max': self.data[col].max(),
                'q25': round(self.data[col].quantile(0.25), 2),
                'q75': round(self.data[col].quantile(0.75), 2)
            }
        
        # Categorical columns statistics
        categorical_cols = self.data.select_dtypes(include=['object']).columns
        for col in categorical_cols:
            value_counts = self.data[col].value_counts()
            summary['categorical_stats'][col] = {
                'unique_values': self.data[col].nunique(),
                'most_frequent': value_counts.index[0] if len(value_counts) > 0 else None,
                'frequency': value_counts.iloc[0] if len(value_counts) > 0 else 0
            }
        
        # Missing values
        missing_counts = self.data.isnull().sum()
        summary['missing_values'] = {
            col: {
                'count': missing_counts[col],
                'percentage': round((missing_counts[col] / len(self.data)) * 100, 2)
            }
            for col in self.data.columns if missing_counts[col] > 0
        }
        
        return summary
    
    def analyze_price_distribution(self) -> go.Figure:
        """
        Analyze price distribution and create visualizations.
        
        Returns:
            Plotly figure with price analysis
        """
        logger.info("Analyzing price distribution...")
        
        if 'price_numeric' not in self.data.columns:
            logger.warning("Price column not found")
            return go.Figure()
        
        # Create subplots
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=['Price Distribution', 'Price Box Plot', 'Price by Category', 'Price Range Distribution'],
            specs=[[{"secondary_y": False}, {"secondary_y": False}],
                   [{"secondary_y": False}, {"secondary_y": False}]]
        )
        
        # Price histogram
        fig.add_trace(
            go.Histogram(x=self.data['price_numeric'], nbinsx=50, name='Price Distribution'),
            row=1, col=1
        )
        
        # Price box plot
        fig.add_trace(
            go.Box(y=self.data['price_numeric'], name='Price Box Plot'),
            row=1, col=2
        )
        
        # Price by category
        if 'category_standardized' in self.data.columns:
            category_prices = self.data.groupby('category_standardized')['price_numeric'].mean().sort_values(ascending=False)
            fig.add_trace(
                go.Bar(x=category_prices.index, y=category_prices.values, name='Avg Price by Category'),
                row=2, col=1
            )
        
        # Price range distribution
        if 'price_range' in self.data.columns:
            price_range_counts = self.data['price_range'].value_counts()
            fig.add_trace(
                go.Pie(labels=price_range_counts.index, values=price_range_counts.values, name='Price Range'),
                row=2, col=2
            )
        
        fig.update_layout(
            title_text="Price Distribution Analysis",
            showlegend=False,
            height=800
        )
        
        self.figures['price_analysis'] = fig
        
        # Generate insights
        price_insights = self._generate_price_insights()
        self.insights.extend(price_insights)
        
        return fig
    
    def analyze_geographic_distribution(self) -> go.Figure:
        """
        Analyze geographic distribution of suppliers.
        
        Returns:
            Plotly figure with geographic analysis
        """
        logger.info("Analyzing geographic distribution...")
        
        if 'location_standardized' not in self.data.columns:
            logger.warning("Location column not found")
            return go.Figure()
        
        # Create subplots
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=['Top Locations', 'Location vs Price', 'Category Distribution by Location', 'Supplier Concentration'],
            specs=[[{"type": "bar"}, {"type": "scatter"}],
                   [{"type": "bar"}, {"type": "pie"}]]
        )
        
        # Top locations
        location_counts = self.data['location_standardized'].value_counts().head(10)
        fig.add_trace(
            go.Bar(x=location_counts.index, y=location_counts.values, name='Top Locations'),
            row=1, col=1
        )
        
        # Location vs Price
        if 'price_numeric' in self.data.columns:
            location_prices = self.data.groupby('location_standardized')['price_numeric'].mean().sort_values(ascending=False).head(10)
            fig.add_trace(
                go.Bar(x=location_prices.index, y=location_prices.values, name='Avg Price by Location'),
                row=1, col=2
            )
        
        # Category by location
        if 'category_standardized' in self.data.columns:
            location_category = self.data.groupby(['location_standardized', 'category_standardized']).size().unstack(fill_value=0)
            top_locations = location_counts.head(5).index
            location_category_top = location_category.loc[top_locations]
            
            for category in location_category_top.columns:
                fig.add_trace(
                    go.Bar(x=location_category_top.index, y=location_category_top[category], name=category),
                    row=2, col=1
                )
        
        # Supplier concentration
        fig.add_trace(
            go.Pie(labels=location_counts.head(5).index, values=location_counts.head(5).values, name='Top 5 Locations'),
            row=2, col=2
        )
        
        fig.update_layout(
            title_text="Geographic Distribution Analysis",
            height=800,
            showlegend=True
        )
        
        self.figures['geographic_analysis'] = fig
        
        # Generate insights
        geo_insights = self._generate_geographic_insights()
        self.insights.extend(geo_insights)
        
        return fig
    
    def analyze_product_categories(self) -> go.Figure:
        """
        Analyze product categories and trends.
        
        Returns:
            Plotly figure with category analysis
        """
        logger.info("Analyzing product categories...")
        
        if 'category_standardized' not in self.data.columns:
            logger.warning("Category column not found")
            return go.Figure()
        
        # Create subplots
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=['Category Distribution', 'Category Price Comparison', 'Product Quality by Category', 'Category Trends'],
            specs=[[{"type": "bar"}, {"type": "box"}],
                   [{"type": "bar"}, {"type": "scatter"}]]
        )
        
        # Category distribution
        category_counts = self.data['category_standardized'].value_counts()
        fig.add_trace(
            go.Bar(x=category_counts.index, y=category_counts.values, name='Product Count by Category'),
            row=1, col=1
        )
        
        # Category price comparison
        if 'price_numeric' in self.data.columns:
            for category in category_counts.index:
                category_data = self.data[self.data['category_standardized'] == category]['price_numeric']
                fig.add_trace(
                    go.Box(y=category_data, name=category),
                    row=1, col=2
                )
        
        # Product quality by category (using description length as proxy)
        if 'description_length' in self.data.columns:
            category_quality = self.data.groupby('category_standardized')['description_length'].mean().sort_values(ascending=False)
            fig.add_trace(
                go.Bar(x=category_quality.index, y=category_quality.values, name='Avg Description Length'),
                row=2, col=1
            )
        
        # Category trends (if timestamp available)
        if 'scraped_timestamp' in self.data.columns:
            self.data['scraped_date'] = pd.to_datetime(self.data['scraped_timestamp']).dt.date
            category_trends = self.data.groupby(['scraped_date', 'category_standardized']).size().unstack(fill_value=0)
            
            for category in category_trends.columns[:3]:  # Top 3 categories
                fig.add_trace(
                    go.Scatter(x=category_trends.index, y=category_trends[category], name=category),
                    row=2, col=2
                )
        
        fig.update_layout(
            title_text="Product Category Analysis",
            height=800,
            showlegend=True
        )
        
        self.figures['category_analysis'] = fig
        
        # Generate insights
        category_insights = self._generate_category_insights()
        self.insights.extend(category_insights)
        
        return fig
    
    def analyze_supplier_patterns(self) -> go.Figure:
        """
        Analyze supplier patterns and behavior.
        
        Returns:
            Plotly figure with supplier analysis
        """
        logger.info("Analyzing supplier patterns...")
        
        if 'supplier_name_cleaned' not in self.data.columns:
            logger.warning("Supplier column not found")
            return go.Figure()
        
        # Create subplots
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=['Top Suppliers', 'Supplier Price Range', 'Supplier Geographic Spread', 'Supplier Category Focus'],
            specs=[[{"type": "bar"}, {"type": "box"}],
                   [{"type": "bar"}, {"type": "bar"}]]
        )
        
        # Top suppliers by product count
        supplier_counts = self.data['supplier_name_cleaned'].value_counts().head(10)
        fig.add_trace(
            go.Bar(x=supplier_counts.index, y=supplier_counts.values, name='Products per Supplier'),
            row=1, col=1
        )
        
        # Supplier price range
        if 'price_numeric' in self.data.columns:
            top_suppliers = supplier_counts.head(5).index
            for supplier in top_suppliers:
                supplier_prices = self.data[self.data['supplier_name_cleaned'] == supplier]['price_numeric']
                fig.add_trace(
                    go.Box(y=supplier_prices, name=supplier),
                    row=1, col=2
                )
        
        # Supplier geographic spread
        if 'location_standardized' in self.data.columns:
            supplier_locations = self.data.groupby('supplier_name_cleaned')['location_standardized'].nunique().sort_values(ascending=False).head(10)
            fig.add_trace(
                go.Bar(x=supplier_locations.index, y=supplier_locations.values, name='Locations per Supplier'),
                row=2, col=1
            )
        
        # Supplier category focus
        if 'category_standardized' in self.data.columns:
            supplier_categories = self.data.groupby('supplier_name_cleaned')['category_standardized'].nunique().sort_values(ascending=False).head(10)
            fig.add_trace(
                go.Bar(x=supplier_categories.index, y=supplier_categories.values, name='Categories per Supplier'),
                row=2, col=2
            )
        
        fig.update_layout(
            title_text="Supplier Pattern Analysis",
            height=800,
            showlegend=True
        )
        
        self.figures['supplier_analysis'] = fig
        
        # Generate insights
        supplier_insights = self._generate_supplier_insights()
        self.insights.extend(supplier_insights)
        
        return fig
    
    def analyze_data_quality(self) -> go.Figure:
        """
        Analyze data quality and completeness.
        
        Returns:
            Plotly figure with data quality analysis
        """
        logger.info("Analyzing data quality...")
        
        # Create subplots
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=['Missing Values', 'Data Completeness', 'Data Types Distribution', 'Quality Score'],
            specs=[[{"type": "bar"}, {"type": "bar"}],
                   [{"type": "pie"}, {"type": "indicator"}]]
        )
        
        # Missing values
        missing_counts = self.data.isnull().sum()
        missing_counts = missing_counts[missing_counts > 0].sort_values(ascending=False)
        
        if len(missing_counts) > 0:
            fig.add_trace(
                go.Bar(x=missing_counts.index, y=missing_counts.values, name='Missing Values Count'),
                row=1, col=1
            )
        
        # Data completeness
        completeness = (1 - self.data.isnull().sum() / len(self.data)) * 100
        completeness = completeness.sort_values(ascending=False).head(10)
        
        fig.add_trace(
            go.Bar(x=completeness.index, y=completeness.values, name='Completeness %'),
            row=1, col=2
        )
        
        # Data types distribution
        type_counts = self.data.dtypes.value_counts()
        fig.add_trace(
            go.Pie(labels=type_counts.index.astype(str), values=type_counts.values, name='Data Types'),
            row=2, col=1
        )
        
        # Overall quality score
        overall_completeness = completeness.mean()
        fig.add_trace(
            go.Indicator(
                mode="gauge+number",
                value=overall_completeness,
                domain={'x': [0, 1], 'y': [0, 1]},
                title={'text': "Data Quality Score"},
                gauge={'axis': {'range': [None, 100]},
                       'bar': {'color': "darkblue"},
                       'steps': [
                           {'range': [0, 50], 'color': "lightgray"},
                           {'range': [50, 80], 'color': "gray"}],
                       'threshold': {'line': {'color': "red", 'width': 4},
                                   'thickness': 0.75, 'value': 90}}
            ),
            row=2, col=2
        )
        
        fig.update_layout(
            title_text="Data Quality Analysis",
            height=800,
            showlegend=False
        )
        
        self.figures['quality_analysis'] = fig
        
        return fig
    
    def _generate_price_insights(self) -> List[str]:
        """Generate insights from price analysis."""
        insights = []
        
        if 'price_numeric' in self.data.columns:
            price_stats = self.data['price_numeric'].describe()
            insights.append(f"Average product price is Rs {price_stats['mean']:,.2f}")
            insights.append(f"Price range: Rs {price_stats['min']:,.2f} to Rs {price_stats['max']:,.2f}")
            
            if 'category_standardized' in self.data.columns:
                highest_priced_category = self.data.groupby('category_standardized')['price_numeric'].mean().idxmax()
                insights.append(f"Highest priced category: {highest_priced_category}")
        
        return insights
    
    def _generate_geographic_insights(self) -> List[str]:
        """Generate insights from geographic analysis."""
        insights = []
        
        if 'location_standardized' in self.data.columns:
            top_location = self.data['location_standardized'].value_counts().index[0]
            location_diversity = self.data['location_standardized'].nunique()
            insights.append(f"Most products are from {top_location}")
            insights.append(f"Products span {location_diversity} different locations")
        
        return insights
    
    def _generate_category_insights(self) -> List[str]:
        """Generate insights from category analysis."""
        insights = []
        
        if 'category_standardized' in self.data.columns:
            top_category = self.data['category_standardized'].value_counts().index[0]
            category_diversity = self.data['category_standardized'].nunique()
            insights.append(f"Largest category: {top_category}")
            insights.append(f"Dataset includes {category_diversity} product categories")
        
        return insights
    
    def _generate_supplier_insights(self) -> List[str]:
        """Generate insights from supplier analysis."""
        insights = []
        
        if 'supplier_name_cleaned' in self.data.columns:
            total_suppliers = self.data['supplier_name_cleaned'].nunique()
            top_supplier = self.data['supplier_name_cleaned'].value_counts().index[0]
            insights.append(f"Dataset includes {total_suppliers} unique suppliers")
            insights.append(f"Most active supplier: {top_supplier}")
        
        return insights
    
    def generate_comprehensive_report(self) -> Dict[str, Any]:
        """
        Generate comprehensive EDA report.
        
        Returns:
            Dictionary with all analysis results
        """
        logger.info("Generating comprehensive EDA report...")
        
        # Generate all analyses
        summary_stats = self.generate_summary_statistics()
        price_fig = self.analyze_price_distribution()
        geo_fig = self.analyze_geographic_distribution()
        category_fig = self.analyze_product_categories()
        supplier_fig = self.analyze_supplier_patterns()
        quality_fig = self.analyze_data_quality()
        
        report = {
            'summary_statistics': summary_stats,
            'insights': self.insights,
            'figures': {
                'price_analysis': price_fig,
                'geographic_analysis': geo_fig,
                'category_analysis': category_fig,
                'supplier_analysis': supplier_fig,
                'quality_analysis': quality_fig
            },
            'recommendations': self._generate_recommendations()
        }
        
        logger.info("Comprehensive EDA report generated")
        return report
    
    def _generate_recommendations(self) -> List[str]:
        """Generate data-driven recommendations."""
        recommendations = []
        
        # Price-based recommendations
        if 'price_numeric' in self.data.columns:
            if self.data['price_numeric'].std() > self.data['price_numeric'].mean():
                recommendations.append("Consider price segmentation strategies due to high price variability")
        
        # Geographic recommendations
        if 'location_standardized' in self.data.columns:
            location_concentration = self.data['location_standardized'].value_counts().iloc[0] / len(self.data)
            if location_concentration > 0.5:
                top_location = self.data['location_standardized'].value_counts().index[0]
                recommendations.append(f"Expand supplier base beyond {top_location} to reduce geographic concentration")
        
        # Quality recommendations
        missing_percentage = (self.data.isnull().sum().sum() / (len(self.data) * len(self.data.columns))) * 100
        if missing_percentage > 10:
            recommendations.append("Improve data collection processes to reduce missing values")
        
        return recommendations
    
    def save_visualizations(self, output_dir: str = "visualizations") -> None:
        """
        Save all visualizations to files.
        
        Args:
            output_dir: Directory to save visualizations
        """
        import os
        os.makedirs(output_dir, exist_ok=True)
        
        for name, fig in self.figures.items():
            # Save as HTML
            fig.write_html(f"{output_dir}/{name}.html")
            # Save as PNG (requires kaleido)
            try:
                fig.write_image(f"{output_dir}/{name}.png")
            except Exception as e:
                logger.warning(f"Could not save {name} as PNG: {e}")
        
        logger.info(f"Visualizations saved to {output_dir}")
    
    def export_insights(self, output_file: str = "data/processed/eda_insights.json") -> None:
        """
        Export insights to JSON file.
        
        Args:
            output_file: Path to save insights
        """
        import json
        import os
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        
        insights_data = {
            'insights': self.insights,
            'summary_statistics': self.generate_summary_statistics(),
            'recommendations': self._generate_recommendations()
        }
        
        with open(output_file, 'w') as f:
            json.dump(insights_data, f, indent=2)
        
        logger.info(f"Insights exported to {output_file}")
