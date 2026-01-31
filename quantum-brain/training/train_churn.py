"""
=====================================================
CHURN PREDICTION MODEL - TRAINING
=====================================================
Author: Buthainah Elfakharany
Purpose: Train XGBoost model for customer churn prediction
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
from sklearn.metrics import (
    classification_report, 
    confusion_matrix, 
    roc_auc_score,
    roc_curve,
    precision_recall_curve,
    average_precision_score
)
import xgboost as xgb

# Suppress warnings
import warnings
warnings.filterwarnings('ignore')


class ChurnPredictor:
    """Train and evaluate churn prediction model"""
    
    def __init__(self, random_state=42):
        """Initialize predictor"""
        self.random_state = random_state
        self.model = None
        self.feature_importance = None
        self.metrics = {}
        
    def load_data(self, data_path='data/processed/churn_features.csv'):
        """Load processed features"""
        print(f"\n{'='*60}")
        print("Loading Processed Data...")
        print(f"{'='*60}")
        
        df = pd.read_csv(data_path)
        
        # Separate features and target
        X = df.drop('is_churned', axis=1)
        y = df['is_churned']
        
        print(f"✓ Loaded {len(df):,} samples")
        print(f"✓ Features: {len(X.columns)}")
        print(f"✓ Churn rate: {y.mean():.1%}")
        
        return X, y
    
    def split_data(self, X, y, test_size=0.2):
        """Split data into train and test sets"""
        print(f"\n{'='*60}")
        print("Splitting Data...")
        print(f"{'='*60}")
        
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, 
            test_size=test_size, 
            random_state=self.random_state,
            stratify=y
        )
        
        print(f"✓ Train set: {len(X_train):,} samples ({y_train.mean():.1%} churn)")
        print(f"✓ Test set: {len(X_test):,} samples ({y_test.mean():.1%} churn)")
        
        return X_train, X_test, y_train, y_test
    
    def train_model(self, X_train, y_train):
        """Train XGBoost model"""
        print(f"\n{'='*60}")
        print("Training XGBoost Model...")
        print(f"{'='*60}")
        
        # Define model parameters
        params = {
            'max_depth': 6,
            'learning_rate': 0.1,
            'n_estimators': 200,
            'objective': 'binary:logistic',
            'eval_metric': 'auc',
            'random_state': self.random_state,
            'scale_pos_weight': len(y_train[y_train==0]) / len(y_train[y_train==1]),  # Handle imbalance
            'subsample': 0.8,
            'colsample_bytree': 0.8,
            'min_child_weight': 3,
            'gamma': 0.1
        }
        
        print("Model Parameters:")
        for key, value in params.items():
            print(f"  • {key}: {value}")
        
        # Train model
        self.model = xgb.XGBClassifier(**params)
        
        print("\n⏳ Training in progress...")
        self.model.fit(
            X_train, 
            y_train,
            verbose=False
        )
        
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
        y_pred_proba = self.model.predict_proba(X_test)[:, 1]
        
        # Metrics
        print("\n📊 Classification Report:")
        print(classification_report(y_test, y_pred, target_names=['Not Churned', 'Churned']))
        
        # Confusion Matrix
        cm = confusion_matrix(y_test, y_pred)
        print("\n🔢 Confusion Matrix:")
        print(f"                Predicted")
        print(f"                Not Churned  Churned")
        print(f"Actual Not Churned    {cm[0,0]:5d}      {cm[0,1]:5d}")
        print(f"       Churned        {cm[1,0]:5d}      {cm[1,1]:5d}")
        
        # AUC Score
        auc_score = roc_auc_score(y_test, y_pred_proba)
        print(f"\n🎯 ROC-AUC Score: {auc_score:.4f}")
        
        # Average Precision
        avg_precision = average_precision_score(y_test, y_pred_proba)
        print(f"🎯 Average Precision: {avg_precision:.4f}")
        
        # Store metrics
        self.metrics = {
            'auc_score': float(auc_score),
            'avg_precision': float(avg_precision),
            'accuracy': float((y_pred == y_test).mean()),
            'precision': float(cm[1,1] / (cm[1,1] + cm[0,1])) if (cm[1,1] + cm[0,1]) > 0 else 0,
            'recall': float(cm[1,1] / (cm[1,1] + cm[1,0])) if (cm[1,1] + cm[1,0]) > 0 else 0,
            'confusion_matrix': cm.tolist()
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
    
    def predict_churn(self, X):
        """Predict churn probability"""
        if self.model is None:
            raise ValueError("Model not trained yet!")
        
        probabilities = self.model.predict_proba(X)[:, 1]
        predictions = self.model.predict(X)
        
        return predictions, probabilities
    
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
        model_file = model_path / f'churn_model_{timestamp}.pkl'
        with open(model_file, 'wb') as f:
            pickle.dump(self.model, f)
        print(f"✓ Model saved: {model_file}")
        
        # Save feature importance
        importance_file = model_path / f'feature_importance_{timestamp}.csv'
        self.feature_importance.to_csv(importance_file, index=False)
        print(f"✓ Feature importance saved: {importance_file}")
        
        # Save metrics
        metrics_file = model_path / f'metrics_{timestamp}.json'
        with open(metrics_file, 'w') as f:
            json.dump(self.metrics, f, indent=2)
        print(f"✓ Metrics saved: {metrics_file}")
        
        # Save latest (for easy loading)
        latest_model = model_path / 'churn_model_latest.pkl'
        with open(latest_model, 'wb') as f:
            pickle.dump(self.model, f)
        print(f"✓ Latest model saved: {latest_model}")
        
        return model_file
    
    def cross_validate(self, X, y, cv=5):
        """Perform cross-validation"""
        print(f"\n{'='*60}")
        print(f"Cross-Validation ({cv}-fold)...")
        print(f"{'='*60}")
        
        scores = cross_val_score(
            self.model, X, y, 
            cv=cv, 
            scoring='roc_auc',
            verbose=0
        )
        
        print(f"✓ CV Scores: {scores}")
        print(f"✓ Mean AUC: {scores.mean():.4f} (+/- {scores.std() * 2:.4f})")
        
        return scores


def main():
    """Main training pipeline"""
    print("\n" + "█"*60)
    print("   CHURN PREDICTION MODEL - TRAINING")
    print("   Quantum Pricing Engine")
    print("█"*60)
    
    # Initialize predictor
    predictor = ChurnPredictor(random_state=42)
    
    # Load data
    X, y = predictor.load_data()
    
    # Split data
    X_train, X_test, y_train, y_test = predictor.split_data(X, y)
    
    # Train model
    model = predictor.train_model(X_train, y_train)
    
    # Evaluate
    metrics = predictor.evaluate_model(X_test, y_test)
    
    # Feature importance
    top_features = predictor.show_feature_importance(top_n=15)
    
    # Cross-validation
    cv_scores = predictor.cross_validate(X_train, y_train, cv=5)
    
    # Save model
    model_file = predictor.save_model()
    
    # Final Summary
    print(f"\n{'='*60}")
    print("🎉 TRAINING COMPLETE!")
    print(f"{'='*60}")
    print(f"\n📊 Model Performance:")
    print(f"   • ROC-AUC Score: {metrics['auc_score']:.4f}")
    print(f"   • Accuracy: {metrics['accuracy']:.4f}")
    print(f"   • Precision: {metrics['precision']:.4f}")
    print(f"   • Recall: {metrics['recall']:.4f}")
    
    print(f"\n🔝 Top 3 Features:")
    for idx, row in top_features.head(3).iterrows():
        print(f"   {idx+1}. {row['feature']}: {row['importance']:.4f}")
    
    print(f"\n💾 Model saved to: {model_file}")
    
    print(f"\n🚀 Next Steps:")
    print(f"   1. Use model for predictions")
    print(f"   2. Deploy to SageMaker (optional)")
    print(f"   3. Integrate with FastAPI")
    print(f"   4. Build dashboard")
    
    return predictor, metrics


if __name__ == "__main__":
    predictor, metrics = main()