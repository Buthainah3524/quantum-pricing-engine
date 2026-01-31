"""
=====================================================
PRICING OPTIMIZATION - INFERENCE
=====================================================
Author: Buthainah Elfakharany
Purpose: Generate pricing recommendations for products
=====================================================
"""

import pandas as pd
import numpy as np
import pickle
from pathlib import Path
import sys

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))


class PricingPredictor:
    """Generate pricing recommendations"""
    
    def __init__(self, model_path='quantum-brain/models/trained/pricing_model_latest.pkl'):
        """Initialize predictor with trained model"""
        self.model_path = Path(model_path)
        self.model = None
        self.load_model()
    
    def load_model(self):
        """Load trained model"""
        if not self.model_path.exists():
            raise FileNotFoundError(
                f"Model not found at {self.model_path}\n"
                "Please train the model first: python quantum-brain/training/train_pricing.py"
            )
        
        with open(self.model_path, 'rb') as f:
            self.model = pickle.load(f)
        
        print(f"✅ Model loaded from: {self.model_path}")
    
    def predict(self, X):
        """
        Predict optimal price changes
        
        Args:
            X: DataFrame with features
            
        Returns:
            price_changes: Percentage price changes
        """
        predictions = self.model.predict(X)
        return predictions
    
    def generate_recommendations(self, X, products_df):
        """
        Generate comprehensive pricing recommendations
        
        Returns:
            DataFrame with recommendations
        """
        # Predict price changes
        price_changes = self.predict(X)
        
        # Calculate new prices
        current_prices = products_df['current_price'].values
        recommended_prices = current_prices * (1 + price_changes / 100)
        
        # Calculate revenue impact
        units_sold = products_df['units_sold_30d'].values
        current_revenue = current_prices * units_sold
        projected_revenue = recommended_prices * units_sold
        
        # Create results DataFrame
        results = pd.DataFrame({
            'product_id': products_df['product_id'],
            'product_name': products_df['product_name'],
            'category': products_df['category'],
            'current_price': current_prices,
            'recommended_price': recommended_prices,
            'price_change_pct': price_changes,
            'price_change_amount': recommended_prices - current_prices,
            'competitor_avg_price': products_df['competitor_avg_price'],
            'units_sold_30d': units_sold,
            'current_revenue_30d': current_revenue,
            'projected_revenue_30d': projected_revenue,
            'revenue_impact': projected_revenue - current_revenue,
            'margin_current': products_df['profit_margin_pct'],
            'stock_quantity': products_df['stock_quantity'],
            'days_of_supply': products_df['days_of_supply']
        })
        
        # Add action categories
        results['action'] = pd.cut(
            results['price_change_pct'],
            bins=[-100, -10, -5, 5, 10, 100],
            labels=['Decrease Significantly', 'Decrease Slightly', 
                   'Maintain', 'Increase Slightly', 'Increase Significantly']
        )
        
        # Add priority levels
        results['priority'] = 'Low'
        results.loc[
            (results['revenue_impact'].abs() > 1000) |
            (results['days_of_supply'] > 90) |
            (results['days_of_supply'] < 30),
            'priority'
        ] = 'High'
        
        results.loc[
            (results['revenue_impact'].abs() > 500) &
            (results['revenue_impact'].abs() <= 1000),
            'priority'
        ] = 'Medium'
        
        # Round values
        results['recommended_price'] = results['recommended_price'].round(2)
        results['price_change_amount'] = results['price_change_amount'].round(2)
        results['revenue_impact'] = results['revenue_impact'].round(2)
        
        return results
    
    def batch_predict(
        self, 
        features_path='data/processed/pricing_features.csv',
        products_path='data/raw/products.csv',
        output_path='data/processed/pricing_recommendations.csv'
    ):
        """Make batch predictions"""
        print(f"\n{'='*60}")
        print("Batch Pricing Predictions")
        print(f"{'='*60}")
        
        # Load data
        features_df = pd.read_csv(features_path)
        products_df = pd.read_csv(products_path)
        
        # Separate features
        X = features_df.drop('price_change_pct', axis=1, errors='ignore')
        
        print(f"✓ Loaded {len(X):,} products")
        
        # Generate recommendations
        results = self.generate_recommendations(X, products_df)
        
        # Statistics
        print(f"\n📊 Recommendation Statistics:")
        print(f"   Total products: {len(results):,}")
        
        print(f"\n   Action Distribution:")
        print(results['action'].value_counts().to_string())
        
        print(f"\n   Priority Distribution:")
        print(results['priority'].value_counts().to_string())
        
        print(f"\n   Revenue Impact:")
        print(f"   • Total projected impact: ${results['revenue_impact'].sum():,.2f}")
        print(f"   • Positive impact: ${results[results['revenue_impact'] > 0]['revenue_impact'].sum():,.2f}")
        print(f"   • Negative impact: ${results[results['revenue_impact'] < 0]['revenue_impact'].sum():,.2f}")
        
        # Save results
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        results.to_csv(output_file, index=False)
        print(f"\n✅ Recommendations saved to: {output_file}")
        
        return results
    
    def get_top_opportunities(self, results, n=10):
        """Get top pricing opportunities by revenue impact"""
        opportunities = results.nlargest(n, 'revenue_impact')
        return opportunities
    
    def get_urgent_actions(self, results):
        """Get products needing urgent price changes"""
        urgent = results[
            (results['priority'] == 'High') &
            (results['action'] != 'Maintain')
        ].sort_values('revenue_impact', ascending=False)
        
        return urgent
    
    def generate_pricing_report(self, results):
        """Generate executive pricing report"""
        print(f"\n{'='*60}")
        print("PRICING OPTIMIZATION REPORT")
        print(f"{'='*60}")
        
        # Overall statistics
        total_products = len(results)
        avg_change = results['price_change_pct'].mean()
        total_impact = results['revenue_impact'].sum()
        
        print(f"\n📊 Executive Summary:")
        print(f"   • Products analyzed: {total_products:,}")
        print(f"   • Average recommended change: {avg_change:+.2f}%")
        print(f"   • Projected revenue impact: ${total_impact:,.2f}")
        
        # Action breakdown
        print(f"\n📋 Recommended Actions:")
        action_summary = results.groupby('action').agg({
            'product_id': 'count',
            'revenue_impact': 'sum'
        }).round(2)
        action_summary.columns = ['Count', 'Revenue Impact']
        print(action_summary)
        
        # Category insights
        print(f"\n🏷️  Category Insights:")
        category_summary = results.groupby('category').agg({
            'price_change_pct': 'mean',
            'revenue_impact': 'sum'
        }).round(2)
        category_summary.columns = ['Avg Price Change %', 'Revenue Impact']
        print(category_summary)
        
        # Top opportunities
        print(f"\n🎯 Top 5 Revenue Opportunities:")
        top_5 = self.get_top_opportunities(results, n=5)
        print(top_5[['product_name', 'current_price', 'recommended_price', 
                     'price_change_pct', 'revenue_impact']].to_string(index=False))
        
        # Urgent actions
        urgent = self.get_urgent_actions(results)
        if len(urgent) > 0:
            print(f"\n🚨 Urgent Actions Needed ({len(urgent)} products):")
            print(urgent.head(5)[['product_name', 'action', 'days_of_supply', 
                                  'revenue_impact']].to_string(index=False))
        
        return action_summary


def main():
    """Main inference pipeline"""
    print("\n" + "█"*60)
    print("   PRICING OPTIMIZATION - INFERENCE")
    print("   Quantum Pricing Engine")
    print("█"*60)
    
    # Initialize predictor
    predictor = PricingPredictor()
    
    # Make batch predictions
    results = predictor.batch_predict()
    
    # Generate report
    predictor.generate_pricing_report(results)
    
    # Summary
    print(f"\n{'='*60}")
    print("✅ PRICING ANALYSIS COMPLETE!")
    print(f"{'='*60}")
    
    print(f"\n💾 Recommendations saved to: data/processed/pricing_recommendations.csv")
    
    print(f"\n🎯 Use this data to:")
    print(f"   • Optimize product pricing")
    print(f"   • Maximize revenue")
    print(f"   • Improve margins")
    print(f"   • Clear excess inventory")
    print(f"   • Stay competitive")
    
    return results


if __name__ == "__main__":
    results = main()