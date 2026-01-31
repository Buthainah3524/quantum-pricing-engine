"""
=====================================================
PRICING OPTIMIZATION MODEL - TRAINING
=====================================================
Author: Buthainah Elfakharany
Purpose: Train model for optimal price recommendations
=====================================================
"""

import pandas as pd
import numpy as np
from pathlib import Path
import pickle
import json
from datetime import datetime

# ML Libraries
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import xgboost as xgb

import warnings
warnings.filterwarnings('ignore')


class PricingOptimizer:
    """Train pricing optimization model"""
    
    def __init__(self, random_state=42):
        """Initialize optimizer"""
        self.random_state = random_state
        self.model = None
        self.feature_importance = None
        self.metrics = {}
        
    def load_data(self, data_path='data/processed/pricing_features.csv'):
        """Load processed features"""
        print(f"\n{'='*60}")
        print("Loading Processed Data...")
        print(f"{'='*60}")
        
        df = pd.read_csv(data_path)
        
        # Separate features and target
        X = df.drop('price_change_pct', axis=1)
        y = df['price_change_pct']
        
        print(f"✓ Loaded {len(df):,} products")
        print(f"✓ Features: {len(X.columns)}")
        print(f"✓ Target: price_change_pct")
        print(f"\nTarget Distribution:")
        print(f"  Mean: {y.mean():.2f}%")
        print(f"  Median: {y.median():.2f}%")
        print(f"  Std: {y.std():.2f}%")
        
        return X, y
    
    def split_data(self, X, y, test_size=0.2):
        """Split data into train and test sets"""
        print(f"\n{'='*60}")
        print("Splitting Data...")
        print(f"{'='*60}")
        
        X_train, X_test, y_train, y_test = train_test_split(
            X, y,
            test_size=test_size,
            random_state=self.random_state
        )
        
        print(f"✓ Train set: {len(X_train):,} samples")
        print(f"✓ Test set: {len(X_test):,} samples")
        
        return X_train, X_test, y_train, y_test
    
    def train_model(self, X_train, y_train):
        """Train XGBoost regression model"""
        print(f"\n{'='*60}")
        print("Training XGBoost Regressor...")
        print(f"{'='*60}")
        
        # Model parameters for regression
        params = {
            'max_depth': 6,
            'learning_rate': 0.1,
            'n_estimators': 200,
            'objective': 'reg:squarederror',
            'eval_metric': 'rmse',
            'random_state': self.random_state,
            'subsample': 0.8,
            'colsample_bytree': 0.8,
            'min_child_weight': 3,
            'gamma': 0.1
        }
        
        print("Model Parameters:")
        for key, value in params.items():
            print(f"  • {key}: {value}")
        
        # Train model
        self.model = xgb.XGBRegressor(**params)
        
        print("\n⏳ Training in progress...")
        self.model.fit(X_train, y_train, verbose=False)
        
        print("✅ Model training complete!")
        
        # Feature importance
        self.feature_importance = pd.DataFrame({
            'feature': X_train.columns,
            'importance': self.model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        return self.model
    
    def evaluate_model(self, X_test, y_test):
        """Evaluate model performance"""
        print(f"\n{'='*60}")
        print("Evaluating Model Performance...")
        print(f"{'='*60}")
        
        # Predictions
        y_pred = self.model.predict(X_test)
        
        # Metrics
        mse = mean_squared_error(y_test, y_pred)
        rmse = np.sqrt(mse)
        mae = mean_absolute_error(y_test, y_pred)
        r2 = r2_score(y_test, y_pred)
        
        # Mean Absolute Percentage Error
        mape = np.mean(np.abs((y_test - y_pred) / np.abs(y_test).clip(lower=0.1))) * 100
        
        print(f"\n📊 Regression Metrics:")
        print(f"   • RMSE: {rmse:.2f}%")
        print(f"   • MAE: {mae:.2f}%")
        print(f"   • MAPE: {mape:.2f}%")
        print(f"   • R² Score: {r2:.4f}")
        
        # Prediction ranges
        print(f"\n📈 Prediction Statistics:")
        print(f"   • Mean predicted change: {y_pred.mean():.2f}%")
        print(f"   • Std predicted change: {y_pred.std():.2f}%")
        print(f"   • Min predicted change: {y_pred.min():.2f}%")
        print(f"   • Max predicted change: {y_pred.max():.2f}%")
        
        # Store metrics
        self.metrics = {
            'rmse': float(rmse),
            'mae': float(mae),
            'mape': float(mape),
            'r2_score': float(r2)
        }
        
        return self.metrics
    
    def show_feature_importance(self, top_n=15):
        """Display top features"""
        print(f"\n{'='*60}")
        print(f"Top {top_n} Most Important Features:")
        print(f"{'='*60}")
        
        top_features = self.feature_importance.head(top_n)
        
        for idx, row in top_features.iterrows():
            importance_bar = '█' * int(row['importance'] * 50)
            print(f"{row['feature']:30s} {importance_bar} {row['importance']:.4f}")
        
        return top_features
    
    def predict_price_changes(self, X):
        """Predict optimal price changes"""
        if self.model is None:
            raise ValueError("Model not trained yet!")
        
        predictions = self.model.predict(X)
        return predictions
    
    def generate_pricing_recommendations(self, X, current_prices):
        """Generate actionable pricing recommendations"""
        
        # Predict price changes
        price_changes = self.predict_price_changes(X)
        
        # Calculate new prices
        new_prices = current_prices * (1 + price_changes / 100)
        
        # Create recommendations DataFrame
        recommendations = pd.DataFrame({
            'current_price': current_prices,
            'recommended_price': new_prices,
            'price_change_pct': price_changes,
            'price_change_amount': new_prices - current_prices
        })
        
        # Add action categories
        recommendations['action'] = pd.cut(
            recommendations['price_change_pct'],
            bins=[-100, -10, -5, 5, 10, 100],
            labels=['Decrease Significantly', 'Decrease Slightly', 
                   'Maintain', 'Increase Slightly', 'Increase Significantly']
        )
        
        return recommendations
    
    def save_model(self, model_dir='quantum-brain/models/trained'):
        """Save trained model"""
        print(f"\n{'='*60}")
        print("Saving Model...")
        print(f"{'='*60}")
        
        # Create directory
        model_path = Path(model_dir)
        model_path.mkdir(parents=True, exist_ok=True)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # Save model
        model_file = model_path / f'pricing_model_{timestamp}.pkl'
        with open(model_file, 'wb') as f:
            pickle.dump(self.model, f)
        print(f"✓ Model saved: {model_file}")
        
        # Save feature importance
        importance_file = model_path / f'pricing_feature_importance_{timestamp}.csv'
        self.feature_importance.to_csv(importance_file, index=False)
        print(f"✓ Feature importance saved: {importance_file}")
        
        # Save metrics
        metrics_file = model_path / f'pricing_metrics_{timestamp}.json'
        with open(metrics_file, 'w') as f:
            json.dump(self.metrics, f, indent=2)
        print(f"✓ Metrics saved: {metrics_file}")
        
        # Save latest
        latest_model = model_path / 'pricing_model_latest.pkl'
        with open(latest_model, 'wb') as f:
            pickle.dump(self.model, f)
        print(f"✓ Latest model saved: {latest_model}")
        
        return model_file


def main():
    """Main training pipeline"""
    print("\n" + "█"*60)
    print("   PRICING OPTIMIZATION MODEL - TRAINING")
    print("   Quantum Pricing Engine")
    print("█"*60)
    
    # Initialize optimizer
    optimizer = PricingOptimizer(random_state=42)
    
    # Load data
    X, y = optimizer.load_data()
    
    # Split data
    X_train, X_test, y_train, y_test = optimizer.split_data(X, y)
    
    # Train model
    model = optimizer.train_model(X_train, y_train)
    
    # Evaluate
    metrics = optimizer.evaluate_model(X_test, y_test)
    
    # Feature importance
    top_features = optimizer.show_feature_importance(top_n=15)
    
    # Save model
    model_file = optimizer.save_model()
    
    # Generate sample recommendations
    print(f"\n{'='*60}")
    print("Sample Pricing Recommendations:")
    print(f"{'='*60}")
    
    sample_X = X_test.head(10)
    sample_prices = pd.read_csv('data/raw/products.csv').head(10)['current_price']
    
    recommendations = optimizer.generate_pricing_recommendations(
        sample_X, 
        sample_prices
    )
    
    print("\n", recommendations[['current_price', 'recommended_price', 
                                 'price_change_pct', 'action']].to_string(index=False))
    
    # Final Summary
    print(f"\n{'='*60}")
    print("🎉 TRAINING COMPLETE!")
    print(f"{'='*60}")
    
    print(f"\n📊 Model Performance:")
    print(f"   • RMSE: {metrics['rmse']:.2f}%")
    print(f"   • MAE: {metrics['mae']:.2f}%")
    print(f"   • R² Score: {metrics['r2_score']:.4f}")
    
    print(f"\n🔝 Top 3 Features:")
    for idx, row in top_features.head(3).iterrows():
        print(f"   {idx+1}. {row['feature']}: {row['importance']:.4f}")
    
    print(f"\n💾 Model saved to: {model_file}")
    
    print(f"\n🚀 Next Steps:")
    print(f"   1. Use model for price recommendations")
    print(f"   2. Integrate with FastAPI")
    print(f"   3. A/B test pricing strategies")
    print(f"   4. Monitor pricing performance")
    
    return optimizer, metrics


if __name__ == "__main__":
    optimizer, metrics = main()