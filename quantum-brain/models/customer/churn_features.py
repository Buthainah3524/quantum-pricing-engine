"""
=====================================================
CHURN PREDICTION - FEATURE ENGINEERING
=====================================================
Author: Buthainah Elfakharany
Purpose: Prepare features for churn prediction model
=====================================================
"""

import pandas as pd
import numpy as np
from datetime import datetime
from pathlib import Path


class ChurnFeatureEngineer:
    """Engineer features for churn prediction"""
    
    def __init__(self):
        """Initialize feature engineer"""
        self.feature_columns = []
    
    def load_data(self, customers_path='data/raw/customers.csv'):
        """Load customer data"""
        print(f"\n{'='*60}")
        print("Loading Customer Data...")
        print(f"{'='*60}")
        
        df = pd.read_csv(customers_path)
        print(f"✓ Loaded {len(df):,} customers")
        print(f"✓ Churn rate: {df['is_churned'].mean():.1%}")
        
        return df
    
    def create_features(self, df):
        """Create features for ML model"""
        print(f"\n{'='*60}")
        print("Engineering Features...")
        print(f"{'='*60}")
        
        features_df = df.copy()
        
        # Convert dates
        features_df['registration_date'] = pd.to_datetime(features_df['registration_date'])
        features_df['last_purchase_date'] = pd.to_datetime(features_df['last_purchase_date'])
        
        # 1. Recency Features
        features_df['days_since_registration'] = (
            datetime.now() - features_df['registration_date']
        ).dt.days
        
        features_df['recency_ratio'] = (
            features_df['days_since_last_purchase'] / 
            features_df['days_since_registration'].clip(lower=1)
        )
        
        # 2. Frequency Features
        features_df['orders_per_month'] = (
            features_df['total_orders'] / 
            features_df['customer_lifetime_months'].clip(lower=1)
        )
        
        features_df['days_between_orders'] = (
            features_df['customer_lifetime_months'] * 30 / 
            features_df['total_orders'].clip(lower=1)
        )
        
        # 3. Monetary Features
        features_df['spend_per_order'] = (
            features_df['total_spent'] / 
            features_df['total_orders'].clip(lower=1)
        )
        
        features_df['spend_per_month'] = (
            features_df['total_spent'] / 
            features_df['customer_lifetime_months'].clip(lower=1)
        )
        
        # 4. Engagement Features
        features_df['is_active'] = (
            features_df['days_since_last_purchase'] <= 30
        ).astype(int)
        
        features_df['purchase_acceleration'] = np.where(
            features_df['days_between_orders'] > 0,
            30 / features_df['days_between_orders'],
            0
        )
        
        # 5. Segment Features (One-Hot Encoding)
        segment_dummies = pd.get_dummies(
            features_df['segment'], 
            prefix='segment'
        )
        features_df = pd.concat([features_df, segment_dummies], axis=1)
        
        # 6. RFM Features
        features_df['rfm_normalized'] = features_df['rfm_score'] / 444  # Max RFM
        
        # 7. Loyalty Features
        features_df['loyalty_score'] = (
            features_df['recency_score'] * 
            features_df['frequency_score'] * 
            features_df['monetary_score']
        )
        
        # 8. Risk Indicators
        features_df['high_recency_flag'] = (
            features_df['days_since_last_purchase'] > 60
        ).astype(int)
        
        features_df['low_frequency_flag'] = (
            features_df['total_orders'] < 3
        ).astype(int)
        
        features_df['low_spend_flag'] = (
            features_df['total_spent'] < 500
        ).astype(int)
        
        print(f"✓ Created {len(features_df.columns) - len(df.columns)} new features")
        
        return features_df
    
    def select_features(self, df):
        """Select relevant features for model"""
        
        # Define feature columns
        self.feature_columns = [
            # Recency
            'days_since_last_purchase',
            'recency_score',
            'recency_ratio',
            
            # Frequency
            'total_orders',
            'frequency_score',
            'orders_per_month',
            'days_between_orders',
            'purchase_frequency',
            
            # Monetary
            'total_spent',
            'monetary_score',
            'avg_order_value',
            'spend_per_order',
            'spend_per_month',
            
            # RFM
            'rfm_score',
            'rfm_normalized',
            'loyalty_score',
            
            # Customer Age
            'customer_lifetime_months',
            'days_since_registration',
            
            # Engagement
            'is_active',
            'purchase_acceleration',
            
            # Predictions
            'predicted_clv_12m',
            'price_sensitivity',
            
            # Flags
            'high_recency_flag',
            'low_frequency_flag',
            'low_spend_flag',
            
            # Segment (one-hot encoded)
            'segment_high_value',
            'segment_medium_value',
            'segment_low_value'
        ]
        
        # Target variable
        target = 'is_churned'
        
        X = df[self.feature_columns].copy()
        y = df[target].copy()
        
        print(f"\n{'='*60}")
        print("Feature Selection:")
        print(f"{'='*60}")
        print(f"✓ Selected {len(self.feature_columns)} features")
        print(f"✓ Target variable: {target}")
        print(f"✓ Positive class (churned): {y.sum():,} ({y.mean():.1%})")
        
        return X, y
    
    def get_feature_info(self):
        """Get information about features"""
        
        feature_groups = {
            'Recency Features (3)': [
                'days_since_last_purchase',
                'recency_score',
                'recency_ratio'
            ],
            'Frequency Features (6)': [
                'total_orders',
                'frequency_score',
                'orders_per_month',
                'days_between_orders',
                'purchase_frequency'
            ],
            'Monetary Features (5)': [
                'total_spent',
                'monetary_score',
                'avg_order_value',
                'spend_per_order',
                'spend_per_month'
            ],
            'RFM & Loyalty (3)': [
                'rfm_score',
                'rfm_normalized',
                'loyalty_score'
            ],
            'Engagement (2)': [
                'is_active',
                'purchase_acceleration'
            ],
            'Segment (3)': [
                'segment_high_value',
                'segment_medium_value',
                'segment_low_value'
            ],
            'Other (7)': [
                'customer_lifetime_months',
                'days_since_registration',
                'predicted_clv_12m',
                'price_sensitivity',
                'high_recency_flag',
                'low_frequency_flag',
                'low_spend_flag'
            ]
        }
        
        return feature_groups


def main():
    """Test feature engineering"""
    print("\n" + "█"*60)
    print("   CHURN PREDICTION - FEATURE ENGINEERING")
    print("   Quantum Pricing Engine")
    print("█"*60)
    
    # Initialize
    engineer = ChurnFeatureEngineer()
    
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
        for feat in features:
            print(f"  • {feat}")
    
    # Save processed data
    output_dir = Path('data/processed')
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Combine X and y
    processed_df = pd.concat([X, y], axis=1)
    output_path = output_dir / 'churn_features.csv'
    processed_df.to_csv(output_path, index=False)
    
    print(f"\n{'='*60}")
    print(f"✅ Features saved to: {output_path}")
    print(f"{'='*60}")
    
    # Summary
    print(f"\n📊 Summary:")
    print(f"   Total samples: {len(X):,}")
    print(f"   Features: {len(X.columns)}")
    print(f"   Churned: {y.sum():,} ({y.mean():.1%})")
    print(f"   Not churned: {(~y).sum():,} ({(~y).mean():.1%})")
    
    return X, y


if __name__ == "__main__":
    X, y = main()