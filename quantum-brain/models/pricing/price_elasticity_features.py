

import pandas as pd
import numpy as np
from datetime import datetime
from pathlib import Path


class PricingFeatureEngineer:
    """Engineer features for pricing optimization"""
    
    def __init__(self):
        """Initialize feature engineer"""
        self.feature_columns = []
    
    def load_data(self, products_path='data/raw/products.csv'):
        """Load product data"""
        print(f"\n{'='*60}")
        print("Loading Product Data...")
        print(f"{'='*60}")
        
        df = pd.read_csv(products_path)
        print(f"✓ Loaded {len(df):,} products")
        print(f"✓ Categories: {df['category'].nunique()}")
        
        return df
    
    def create_features(self, df):
        """Create features for pricing model"""
        print(f"\n{'='*60}")
        print("Engineering Pricing Features...")
        print(f"{'='*60}")
        
        features_df = df.copy()
        
        # Convert dates
        features_df['launch_date'] = pd.to_datetime(features_df['launch_date'])
        
        # 1. Price Position Features
        features_df['price_index'] = (
            features_df['current_price'] / 
            features_df['competitor_avg_price'].clip(lower=1)
        )
        
        features_df['price_gap'] = (
            features_df['current_price'] - features_df['competitor_avg_price']
        )
        
        features_df['price_gap_pct'] = (
            features_df['price_gap'] / 
            features_df['competitor_avg_price'].clip(lower=1) * 100
        )
        
        # 2. Margin Features
        features_df['unit_profit'] = features_df['current_price'] - features_df['cost']
        
        features_df['profit_per_sale'] = (
            features_df['unit_profit'] * features_df['units_sold_30d']
        )
        
        features_df['margin_potential'] = (
            (features_df['competitor_avg_price'] - features_df['cost']) / 
            features_df['competitor_avg_price'].clip(lower=1)
        )
        
        # 3. Demand Features
        features_df['demand_strength'] = (
            features_df['units_sold_30d'] / 
            (features_df['days_since_launch'] / 30).clip(lower=1)
        )
        
        features_df['conversion_strength'] = features_df['conversion_rate'] * 100
        
        features_df['view_to_sale_ratio'] = (
            features_df['units_sold_30d'] / 
            features_df['views_30d'].clip(lower=1)
        )
        
        # 4. Inventory Features
        features_df['inventory_pressure'] = np.where(
            features_df['days_of_supply'] > 90, 1,
            np.where(features_df['days_of_supply'] > 60, 0.5, 0)
        )
        
        features_df['stock_to_sales_ratio'] = (
            features_df['stock_quantity'] / 
            features_df['units_sold_30d'].clip(lower=1)
        )
        
        # 5. Competitive Features
        features_df['is_price_leader'] = (
            features_df['current_price'] < features_df['competitor_avg_price']
        ).astype(int)
        
        features_df['competitive_advantage'] = np.where(
            features_df['price_gap_pct'] < -10, 1,
            np.where(features_df['price_gap_pct'] > 10, -1, 0)
        )
        
        # 6. Performance Features
        features_df['revenue_per_view'] = (
            features_df['revenue_30d'] / 
            features_df['views_30d'].clip(lower=1)
        )
        
        features_df['profit_margin_strength'] = (
            features_df['profit_margin_pct'] / 50  # Normalize to 0-1
        ).clip(upper=1)
        
        # 7. Category Features (One-Hot Encoding)
        category_dummies = pd.get_dummies(
            features_df['category'], 
            prefix='cat'
        )
        features_df = pd.concat([features_df, category_dummies], axis=1)
        
        brand_tier_dummies = pd.get_dummies(
            features_df['brand_tier'],
            prefix='tier'
        )
        features_df = pd.concat([features_df, brand_tier_dummies], axis=1)
        
        # 8. Elasticity-based Features
        features_df['elasticity_category'] = pd.cut(
            features_df['price_elasticity'],
            bins=[-10, -2, -1, -0.5, 0],
            labels=['highly_elastic', 'elastic', 'unit_elastic', 'inelastic']
        )
        
        elasticity_dummies = pd.get_dummies(
            features_df['elasticity_category'],
            prefix='elast'
        )
        features_df = pd.concat([features_df, elasticity_dummies], axis=1)
        
        # 9. Optimal Price Estimation (Simple)
        features_df['estimated_optimal_price'] = features_df.apply(
            lambda row: self._estimate_optimal_price(row),
            axis=1
        )
        
        # 10. Target Variable: Price Change Needed
        features_df['price_change_pct'] = (
            (features_df['estimated_optimal_price'] - features_df['current_price']) /
            features_df['current_price'] * 100
        )
        
        print(f"✓ Created {len(features_df.columns) - len(df.columns)} new features")
        
        return features_df
    
    def _estimate_optimal_price(self, row):
        """Estimate optimal price using elasticity"""
        
        # Base on elasticity and competitive position
        if row['price_elasticity'] == 0:
            return row['current_price']
        
        # If highly elastic and price too high, decrease
        if row['price_elasticity'] < -1.5 and row['price_gap_pct'] > 5:
            return row['current_price'] * 0.95
        
        # If inelastic and margin low, increase
        if row['price_elasticity'] > -0.5 and row['profit_margin_pct'] < 20:
            return row['current_price'] * 1.05
        
        # If excess inventory, decrease
        if row['days_of_supply'] > 90:
            return row['current_price'] * 0.90
        
        # If low stock and high demand, increase
        if row['days_of_supply'] < 30 and row['conversion_rate'] > 0.05:
            return row['current_price'] * 1.10
        
        # Otherwise, competitive pricing
        return row['competitor_avg_price'] * 0.98
    
    def select_features(self, df):
        """Select relevant features for model"""
        
        # Define feature columns
        self.feature_columns = [
            # Price features
            'current_price',
            'competitor_avg_price',
            'price_index',
            'price_gap',
            'price_gap_pct',
            
            # Margin features
            'cost',
            'margin',
            'profit_margin_pct',
            'unit_profit',
            'margin_potential',
            
            # Demand features
            'units_sold_30d',
            'views_30d',
            'conversion_rate',
            'demand_strength',
            'conversion_strength',
            'view_to_sale_ratio',
            
            # Inventory features
            'stock_quantity',
            'days_of_supply',
            'inventory_pressure',
            'stock_to_sales_ratio',
            
            # Competitive features
            'is_price_leader',
            'competitive_advantage',
            
            # Performance features
            'revenue_30d',
            'profit_30d',
            'performance_score',
            'revenue_per_view',
            'profit_margin_strength',
            
            # Elasticity
            'price_elasticity',
            
            # Product attributes
            'days_since_launch',
            'avg_rating',
            'num_reviews',
            
            # Category dummies
            'cat_electronics',
            'cat_clothing',
            'cat_home_garden',
            'cat_sports',
            'cat_books',
            
            # Brand tier dummies
            'tier_premium',
            'tier_mid_range',
            'tier_budget',
            
            # Elasticity dummies
            'elast_highly_elastic',
            'elast_elastic',
            'elast_unit_elastic',
            'elast_inelastic'
        ]
        
        # Target variable
        target = 'price_change_pct'
        
        X = df[self.feature_columns].copy()
        y = df[target].copy()
        
        print(f"\n{'='*60}")
        print("Feature Selection:")
        print(f"{'='*60}")
        print(f"✓ Selected {len(self.feature_columns)} features")
        print(f"✓ Target variable: {target}")
        print(f"\nTarget Statistics:")
        print(y.describe())
        
        return X, y
    
    def get_feature_info(self):
        """Get information about features"""
        
        feature_groups = {
            'Price Position (5)': [
                'current_price', 'competitor_avg_price', 'price_index',
                'price_gap', 'price_gap_pct'
            ],
            'Margin (5)': [
                'cost', 'margin', 'profit_margin_pct',
                'unit_profit', 'margin_potential'
            ],
            'Demand (6)': [
                'units_sold_30d', 'views_30d', 'conversion_rate',
                'demand_strength', 'conversion_strength', 'view_to_sale_ratio'
            ],
            'Inventory (4)': [
                'stock_quantity', 'days_of_supply',
                'inventory_pressure', 'stock_to_sales_ratio'
            ],
            'Competitive (2)': [
                'is_price_leader', 'competitive_advantage'
            ],
            'Performance (5)': [
                'revenue_30d', 'profit_30d', 'performance_score',
                'revenue_per_view', 'profit_margin_strength'
            ],
            'Product Attributes (4)': [
                'price_elasticity', 'days_since_launch',
                'avg_rating', 'num_reviews'
            ],
            'Category (5)': [
                'cat_electronics', 'cat_clothing', 'cat_home_garden',
                'cat_sports', 'cat_books'
            ],
            'Brand Tier (3)': [
                'tier_premium', 'tier_mid_range', 'tier_budget'
            ],
            'Elasticity (4)': [
                'elast_highly_elastic', 'elast_elastic',
                'elast_unit_elastic', 'elast_inelastic'
            ]
        }
        
        return feature_groups


def main():
    """Test feature engineering"""
    print("\n" + "█"*60)
    print("   PRICING OPTIMIZATION - FEATURE ENGINEERING")
    print("   Quantum Pricing Engine")
    print("█"*60)
    
    # Initialize
    engineer = PricingFeatureEngineer()
    
    # Load data
    df = engineer.load_data()
    
    # Create features
    features_df = engineer.create_features(df)
    
    # Select features
    X, y = engineer.select_features(features_df)
    
    # Show feature groups
    print(f"\n{'='*60}")
    print("Feature Groups:")
    print(f"{'='*60}")
    
    feature_groups = engineer.get_feature_info()
    for group_name, features in feature_groups.items():
        print(f"\n{group_name}:")
        for feat in features[:3]:  # Show first 3
            print(f"  • {feat}")
        if len(features) > 3:
            print(f"  ... and {len(features)-3} more")
    
    # Save processed data
    output_dir = Path('data/processed')
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Combine X and y
    processed_df = pd.concat([X, y], axis=1)
    output_path = output_dir / 'pricing_features.csv'
    processed_df.to_csv(output_path, index=False)
    
    print(f"\n{'='*60}")
    print(f"✅ Features saved to: {output_path}")
    print(f"{'='*60}")
    
    # Summary
    print(f"\n📊 Summary:")
    print(f"   Total samples: {len(X):,}")
    print(f"   Features: {len(X.columns)}")
    print(f"   Target (price_change_pct):")
    print(f"     Mean: {y.mean():.2f}%")
    print(f"     Std: {y.std():.2f}%")
    print(f"     Min: {y.min():.2f}%")
    print(f"     Max: {y.max():.2f}%")
    
    return X, y


if __name__ == "__main__":
    X, y = main()