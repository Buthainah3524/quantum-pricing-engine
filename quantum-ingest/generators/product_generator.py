"""
=====================================================
PRODUCT DATA GENERATOR
=====================================================
Author: Buthainah Elfakharany
Purpose: Generate realistic product catalog for testing
=====================================================
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import uuid

class ProductGenerator:
    """Generate realistic product catalog"""
    
    def __init__(self, num_products=1000, random_seed=42):
        """
        Initialize product generator
        
        Args:
            num_products: Number of products to generate
            random_seed: Random seed for reproducibility
        """
        self.num_products = num_products
        np.random.seed(random_seed)
        random.seed(random_seed)
        
        # Product categories with realistic price ranges
        self.categories = {
            'electronics': {
                'percentage': 0.25,
                'subcategories': [
                    'smartphones', 'laptops', 'tablets', 'headphones',
                    'cameras', 'smartwatches', 'speakers', 'TVs'
                ],
                'price_range': (50, 2000),
                'margin_range': (0.15, 0.30)
            },
            'clothing': {
                'percentage': 0.30,
                'subcategories': [
                    'mens_shirts', 'womens_dresses', 'jeans', 'shoes',
                    'jackets', 'accessories', 'sportswear', 'kids_clothing'
                ],
                'price_range': (10, 200),
                'margin_range': (0.40, 0.60)
            },
            'home_garden': {
                'percentage': 0.20,
                'subcategories': [
                    'furniture', 'kitchen_appliances', 'bedding', 'decor',
                    'gardening_tools', 'lighting', 'storage', 'bathroom'
                ],
                'price_range': (20, 500),
                'margin_range': (0.25, 0.45)
            },
            'sports': {
                'percentage': 0.15,
                'subcategories': [
                    'gym_equipment', 'cycling', 'swimming', 'running',
                    'team_sports', 'outdoor', 'yoga', 'fitness_accessories'
                ],
                'price_range': (15, 300),
                'margin_range': (0.30, 0.50)
            },
            'books': {
                'percentage': 0.10,
                'subcategories': [
                    'fiction', 'non_fiction', 'textbooks', 'childrens_books',
                    'comics', 'magazines', 'ebooks', 'audiobooks'
                ],
                'price_range': (5, 50),
                'margin_range': (0.35, 0.55)
            }
        }
        
        # Brand tiers
        self.brand_tiers = {
            'premium': {'percentage': 0.20, 'price_multiplier': 1.5},
            'mid_range': {'percentage': 0.50, 'price_multiplier': 1.0},
            'budget': {'percentage': 0.30, 'price_multiplier': 0.7}
        }
        
        # Product adjectives for names
        self.adjectives = [
            'Pro', 'Ultra', 'Max', 'Plus', 'Elite', 'Premium',
            'Classic', 'Modern', 'Smart', 'Essential', 'Deluxe',
            'Advanced', 'Basic', 'Lite', 'Supreme'
        ]
        
        # Brand names
        self.brands = [
            'TechNova', 'StyleHub', 'HomeEase', 'FitPro', 'ReadWell',
            'SmartLife', 'ComfortZone', 'ActiveGear', 'UrbanStyle',
            'EcoHome', 'PeakPerform', 'DailyEssentials'
        ]
    
    def generate_products(self):
        """Generate product catalog"""
        print(f"\n{'='*60}")
        print(f"Generating {self.num_products:,} products...")
        print(f"{'='*60}\n")
        
        products = []
        
        for category_name, category_config in self.categories.items():
            num_category = int(self.num_products * category_config['percentage'])
            
            print(f"Generating {num_category:,} {category_name} products...")
            
            for _ in range(num_category):
                product = self._generate_single_product(category_name, category_config)
                products.append(product)
        
        # Convert to DataFrame
        df = pd.DataFrame(products)
        
        # Add derived fields
        df = self._add_derived_fields(df)
        
        print(f"\n✅ Generated {len(df):,} products")
        print(f"\nCategory Distribution:")
        print(df['category'].value_counts())
        
        return df
    
    def _generate_single_product(self, category_name, category_config):
        """Generate a single product"""
        
        product_id = str(uuid.uuid4())
        sku = f"{category_name[:3].upper()}-{random.randint(10000, 99999)}"
        
        # Select subcategory
        subcategory = random.choice(category_config['subcategories'])
        
        # Select brand tier
        brand_tier = random.choices(
            list(self.brand_tiers.keys()),
            weights=[t['percentage'] for t in self.brand_tiers.values()],
            k=1
        )[0]
        
        brand = random.choice(self.brands)
        
        # Generate product name
        adjective = random.choice(self.adjectives)
        product_name = f"{brand} {adjective} {subcategory.replace('_', ' ').title()}"
        
        # Base price
        min_price, max_price = category_config['price_range']
        base_price = random.uniform(min_price, max_price)
        
        # Apply brand tier multiplier
        price_multiplier = self.brand_tiers[brand_tier]['price_multiplier']
        base_price *= price_multiplier
        
        # Cost (based on margin)
        min_margin, max_margin = category_config['margin_range']
        margin = random.uniform(min_margin, max_margin)
        cost = base_price * (1 - margin)
        
        # Competitor price (varies around our price)
        competitor_price_variance = random.uniform(-0.15, 0.15)
        competitor_avg_price = base_price * (1 + competitor_price_variance)
        
        # Stock and sales data
        stock_quantity = random.randint(0, 500)
        is_in_stock = stock_quantity > 0
        
        # Sales metrics (last 30 days)
        units_sold_30d = random.randint(0, 200) if is_in_stock else 0
        views_30d = random.randint(units_sold_30d * 10, units_sold_30d * 50 + 1000)
        conversion_rate = units_sold_30d / views_30d if views_30d > 0 else 0
        
        # Product ratings
        avg_rating = round(random.uniform(3.5, 5.0), 1)
        num_reviews = random.randint(0, 500)
        
        # Launch date (last 2 years)
        days_since_launch = random.randint(0, 730)
        launch_date = datetime.now() - timedelta(days=days_since_launch)
        
        # Product attributes
        is_featured = random.random() < 0.1
        is_bestseller = units_sold_30d > 100
        is_new_arrival = days_since_launch < 30
        
        # Price elasticity (estimated)
        price_elasticity = random.uniform(-2.5, -0.5)  # Negative elasticity
        
        return {
            'product_id': product_id,
            'sku': sku,
            'product_name': product_name,
            'category': category_name,
            'subcategory': subcategory,
            'brand': brand,
            'brand_tier': brand_tier,
            'current_price': round(base_price, 2),
            'cost': round(cost, 2),
            'margin': round(margin, 3),
            'competitor_avg_price': round(competitor_avg_price, 2),
            'stock_quantity': stock_quantity,
            'is_in_stock': is_in_stock,
            'units_sold_30d': units_sold_30d,
            'views_30d': views_30d,
            'conversion_rate': round(conversion_rate, 4),
            'avg_rating': avg_rating,
            'num_reviews': num_reviews,
            'launch_date': launch_date,
            'days_since_launch': days_since_launch,
            'is_featured': is_featured,
            'is_bestseller': is_bestseller,
            'is_new_arrival': is_new_arrival,
            'price_elasticity': round(price_elasticity, 2)
        }
    
    def _add_derived_fields(self, df):
        """Add derived fields for analysis"""
        
        # Revenue (last 30 days)
        df['revenue_30d'] = df['units_sold_30d'] * df['current_price']
        
        # Profit (last 30 days)
        df['profit_30d'] = df['units_sold_30d'] * (df['current_price'] - df['cost'])
        
        # Profit margin percentage
        df['profit_margin_pct'] = ((df['current_price'] - df['cost']) / df['current_price'] * 100).round(2)
        
        # Price position vs competitors
        df['price_position'] = np.where(
            df['current_price'] < df['competitor_avg_price'] * 0.95, 'lower',
            np.where(df['current_price'] > df['competitor_avg_price'] * 1.05, 'higher', 'competitive')
        )
        
        # Stock status
        df['stock_status'] = pd.cut(
            df['stock_quantity'],
            bins=[-1, 0, 50, 200, 1000],
            labels=['out_of_stock', 'low', 'medium', 'high']
        )
        
        # Performance score (0-100)
        df['performance_score'] = (
            (df['units_sold_30d'] / df['units_sold_30d'].max() * 0.4) +
            (df['conversion_rate'] / df['conversion_rate'].max() * 0.3) +
            (df['avg_rating'] / 5.0 * 0.3)
        ) * 100
        df['performance_score'] = df['performance_score'].round(1)
        
        # Demand level
        df['demand_level'] = pd.cut(
            df['units_sold_30d'],
            bins=[-1, 10, 50, 100, 1000],
            labels=['low', 'medium', 'high', 'very_high']
        )
        
        # Days of supply (how long current stock will last)
        df['days_of_supply'] = np.where(
            df['units_sold_30d'] > 0,
            (df['stock_quantity'] / (df['units_sold_30d'] / 30)).round(0),
            999
        )
        
        # Pricing recommendation flag
        df['needs_price_optimization'] = (
            (df['conversion_rate'] < df['conversion_rate'].median()) |
            (df['price_position'] == 'higher') |
            (df['stock_quantity'] > 300)
        )
        
        return df
    
    def save_to_csv(self, df, filepath='data/raw/products.csv'):
        """Save products to CSV"""
        df.to_csv(filepath, index=False)
        print(f"\n✅ Saved to: {filepath}")
        return filepath
    
    def get_sample(self, df, n=10):
        """Get sample of generated data"""
        return df.sample(n=min(n, len(df)))


def main():
    """Main execution"""
    print("\n" + "█"*60)
    print("   PRODUCT CATALOG GENERATOR")
    print("   Quantum Pricing Engine")
    print("█"*60)
    
    # Generate products
    generator = ProductGenerator(num_products=1000)
    products_df = generator.generate_products()
    
    # Show statistics
    print(f"\n{'='*60}")
    print("Product Statistics:")
    print(f"{'='*60}")
    print(f"\nTotal Products: {len(products_df):,}")
    
    print(f"\nPrice Statistics:")
    print(products_df['current_price'].describe())
    
    print(f"\nIn Stock: {products_df['is_in_stock'].sum():,} ({products_df['is_in_stock'].mean():.1%})")
    print(f"Bestsellers: {products_df['is_bestseller'].sum():,}")
    print(f"New Arrivals: {products_df['is_new_arrival'].sum():,}")
    
    print(f"\nTop Categories:")
    print(products_df['category'].value_counts())
    
    print(f"\nBrand Tier Distribution:")
    print(products_df['brand_tier'].value_counts())
    
    print(f"\nPrice Position:")
    print(products_df['price_position'].value_counts())
    
    # Show sample
    print(f"\n{'='*60}")
    print("Sample Products:")
    print(f"{'='*60}\n")
    print(generator.get_sample(products_df, n=5)[
        ['sku', 'product_name', 'category', 'current_price', 
         'stock_quantity', 'units_sold_30d', 'avg_rating']
    ].to_string(index=False))
    
    # Save to CSV
    filepath = generator.save_to_csv(products_df)
    
    print(f"\n{'='*60}")
    print(f"✅ Product generation complete!")
    print(f"{'='*60}\n")
    
    return products_df


if __name__ == "__main__":
    products = main()