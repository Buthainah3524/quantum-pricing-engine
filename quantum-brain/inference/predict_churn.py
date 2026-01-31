"""
=====================================================
CHURN PREDICTION - INFERENCE
=====================================================
Author: Buthainah Elfakharany
Purpose: Make predictions on new customers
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


class ChurnPredictor:
    """Make churn predictions on new data"""
    
    def __init__(self, model_path='quantum-brain/models/trained/churn_model_latest.pkl'):
        """Initialize predictor with trained model"""
        self.model_path = Path(model_path)
        self.model = None
        self.load_model()
    
    def load_model(self):
        """Load trained model"""
        if not self.model_path.exists():
            raise FileNotFoundError(
                f"Model not found at {self.model_path}\n"
                "Please train the model first: python quantum-brain/training/train_churn.py"
            )
        
        with open(self.model_path, 'rb') as f:
            self.model = pickle.load(f)
        
        print(f"✅ Model loaded from: {self.model_path}")
    
    def predict(self, X):
        """
        Predict churn probability
        
        Args:
            X: DataFrame with features
            
        Returns:
            predictions: Binary predictions (0/1)
            probabilities: Churn probabilities (0-1)
        """
        predictions = self.model.predict(X)
        probabilities = self.model.predict_proba(X)[:, 1]
        
        return predictions, probabilities
    
    def predict_with_risk_level(self, X):
        """
        Predict with risk levels
        
        Returns:
            DataFrame with predictions and risk levels
        """
        predictions, probabilities = self.predict(X)
        
        # Create results DataFrame
        results = pd.DataFrame({
            'churn_prediction': predictions,
            'churn_probability': probabilities
        })
        
        # Add risk level
        results['risk_level'] = pd.cut(
            results['churn_probability'],
            bins=[0, 0.3, 0.5, 0.7, 1.0],
            labels=['Low', 'Medium', 'High', 'Critical']
        )
        
        # Add recommendation
        results['recommendation'] = results['risk_level'].map({
            'Low': 'Monitor',
            'Medium': 'Engage with targeted content',
            'High': 'Offer retention discount (10-15%)',
            'Critical': 'Priority intervention (call/email + 20% discount)'
        })
        
        return results
    
    def batch_predict(self, data_path='data/processed/churn_features.csv', output_path=None):
        """
        Make predictions on batch of customers
        
        Args:
            data_path: Path to customer data
            output_path: Path to save predictions
        """
        print(f"\n{'='*60}")
        print("Batch Prediction")
        print(f"{'='*60}")
        
        # Load data
        df = pd.read_csv(data_path)
        
        # Separate features
        if 'is_churned' in df.columns:
            X = df.drop('is_churned', axis=1)
            y_true = df['is_churned']
        else:
            X = df
            y_true = None
        
        print(f"✓ Loaded {len(X):,} customers")
        
        # Predict
        results = self.predict_with_risk_level(X)
        
        # Add customer info if available
        if 'customer_id' in df.columns:
            results.insert(0, 'customer_id', df['customer_id'])
        
        # Statistics
        print(f"\n📊 Prediction Statistics:")
        print(f"   Total customers: {len(results):,}")
        print(f"   Predicted to churn: {results['churn_prediction'].sum():,} ({results['churn_prediction'].mean():.1%})")
        print(f"\n   Risk Level Distribution:")
        print(results['risk_level'].value_counts().to_string())
        
        # If we have true labels, show accuracy
        if y_true is not None:
            accuracy = (results['churn_prediction'] == y_true).mean()
            print(f"\n   Accuracy: {accuracy:.1%}")
        
        # Save results
        if output_path:
            output_file = Path(output_path)
            output_file.parent.mkdir(parents=True, exist_ok=True)
            results.to_csv(output_file, index=False)
            print(f"\n✅ Predictions saved to: {output_file}")
        
        return results
    
    def get_high_risk_customers(self, results, threshold=0.7):
        """Get customers at high risk of churning"""
        high_risk = results[results['churn_probability'] >= threshold].copy()
        high_risk = high_risk.sort_values('churn_probability', ascending=False)
        
        return high_risk
    
    def generate_retention_report(self, results):
        """Generate retention action report"""
        print(f"\n{'='*60}")
        print("RETENTION ACTION REPORT")
        print(f"{'='*60}")
        
        # Group by risk level
        risk_summary = results.groupby('risk_level').agg({
            'churn_prediction': 'count',
            'churn_probability': 'mean'
        }).round(3)
        risk_summary.columns = ['Count', 'Avg Probability']
        
        print(f"\n{risk_summary}")
        
        # Action items
        print(f"\n📋 Recommended Actions:")
        
        critical = len(results[results['risk_level'] == 'Critical'])
        high = len(results[results['risk_level'] == 'High'])
        medium = len(results[results['risk_level'] == 'Medium'])
        
        if critical > 0:
            print(f"\n🔴 CRITICAL ({critical} customers):")
            print(f"   • Immediate personal outreach (call/email)")
            print(f"   • Offer 20-25% retention discount")
            print(f"   • Estimated cost: ${critical * 100:,.0f}")
            print(f"   • Potential revenue saved: ${critical * 1500:,.0f}")
        
        if high > 0:
            print(f"\n🟠 HIGH RISK ({high} customers):")
            print(f"   • Send targeted retention email campaign")
            print(f"   • Offer 10-15% discount")
            print(f"   • Add to priority support list")
        
        if medium > 0:
            print(f"\n🟡 MEDIUM RISK ({medium} customers):")
            print(f"   • Engage with personalized content")
            print(f"   • Send product recommendations")
            print(f"   • Monitor closely")
        
        return risk_summary


def main():
    """Main inference pipeline"""
    print("\n" + "█"*60)
    print("   CHURN PREDICTION - INFERENCE")
    print("   Quantum Pricing Engine")
    print("█"*60)
    
    # Initialize predictor
    predictor = ChurnPredictor()
    
    # Make batch predictions
    results = predictor.batch_predict(
        data_path='data/processed/churn_features.csv',
        output_path='data/processed/churn_predictions.csv'
    )
    
    # Get high-risk customers
    print(f"\n{'='*60}")
    print("High-Risk Customers (Top 10):")
    print(f"{'='*60}")
    
    high_risk = predictor.get_high_risk_customers(results, threshold=0.7)
    if len(high_risk) > 0:
        print(f"\n{high_risk[['churn_probability', 'risk_level', 'recommendation']].head(10)}")
    else:
        print("\n✅ No high-risk customers found!")
    
    # Generate retention report
    risk_summary = predictor.generate_retention_report(results)
    
    # Summary
    print(f"\n{'='*60}")
    print("✅ INFERENCE COMPLETE!")
    print(f"{'='*60}")
    print(f"\n💾 Predictions saved to: data/processed/churn_predictions.csv")
    print(f"\n🎯 Use this data to:")
    print(f"   • Target retention campaigns")
    print(f"   • Prioritize customer support")
    print(f"   • Optimize discount strategies")
    print(f"   • Build dashboard visualizations")
    
    return results


if __name__ == "__main__":
    results = main()