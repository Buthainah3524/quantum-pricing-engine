"""
=====================================================
QUANTUM PRICING ENGINE - API
=====================================================
Author: Buthainah Elfakharany
Purpose: REST API for pricing and customer intelligence
=====================================================
"""

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import pandas as pd
import pickle
from pathlib import Path
from datetime import datetime
import uvicorn

# Initialize FastAPI app
app = FastAPI(
    title="Quantum Pricing Engine API",
    description="AI-Powered Dynamic Pricing & Customer Intelligence Platform",
    version="0.1.0",
    contact={
        "name": "Buthainah Elfakharany",
        "url": "https://www.linkedin.com/in/buthainah-elfakharany-b91563354",
    },
    license_info={
        "name": "Proprietary",
    }
)

# CORS middleware configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Path Configuration using Pathlib for cross-platform compatibility
BASE_DIR = Path(__file__).resolve().parent
CHURN_MODEL_PATH = BASE_DIR.parent / "quantum-brain" / "models" / "trained" / "churn_model_latest.pkl"
CUSTOMER_DATA_PATH = BASE_DIR.parent / "data" / "processed" / "churn_predictions.csv"

# Global variables for models and data
churn_model = None
customer_predictions = None

def load_resources():
    global churn_model, customer_predictions
    
    # Load churn model
    try:
        if CHURN_MODEL_PATH.exists():
            with open(CHURN_MODEL_PATH, 'rb') as f:
                churn_model = pickle.load(f)
            print("✅ Churn model loaded successfully")
        else:
            print(f"⚠️ Model path not found: {CHURN_MODEL_PATH}")
    except Exception as e:
        print(f"❌ Error loading model: {e}")

    # Load customer data
    try:
        if CUSTOMER_DATA_PATH.exists():
            customer_predictions = pd.read_csv(CUSTOMER_DATA_PATH)
            # Ensure ID is string for consistent lookups
            customer_predictions['customer_id'] = customer_predictions['customer_id'].astype(str)
            print(f"✅ Loaded predictions for {len(customer_predictions):,} customers")
        else:
            print(f"⚠️ Data path not found: {CUSTOMER_DATA_PATH}")
    except Exception as e:
        print(f"❌ Error loading data: {e}")

load_resources()

# =====================================================
# PYDANTIC MODELS (Schemas)
# =====================================================

class HealthResponse(BaseModel):
    status: str
    timestamp: str
    version: str
    models_loaded: Dict[str, bool]


class CustomerRiskResponse(BaseModel):
    customer_id: str
    churn_probability: float = Field(..., ge=0, le=1)
    risk_level: str
    recommendation: str
    last_updated: str


class RetentionStatsResponse(BaseModel):
    total_customers: int
    churn_rate: float
    risk_distribution: Dict[str, int]
    avg_churn_probability: float


# =====================================================
# API ENDPOINTS
# =====================================================

@app.get("/")
async def root():
    return {
        "name": "Quantum Pricing Engine API",
        "version": "0.1.0",
        "status": "Online",
        "documentation": "/docs"
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "0.1.0",
        "models_loaded": {
            "churn_model": churn_model is not None,
            "customer_data": customer_predictions is not None
        }
    }


@app.get("/customer/{customer_id}/risk", response_model=CustomerRiskResponse)
async def get_customer_risk(customer_id: str):
    if customer_predictions is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Analytics data is currently unavailable"
        )
    
    # Filter data for the specific customer
    customer = customer_predictions[customer_predictions['customer_id'] == str(customer_id)]
    
    if customer.empty:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Customer ID {customer_id} not found in database"
        )
    
    data = customer.iloc[0]
    
    return {
        "customer_id": str(data['customer_id']),
        "churn_probability": float(data['churn_probability']),
        "risk_level": str(data['risk_level']),
        "recommendation": str(data['recommendation']),
        "last_updated": datetime.now().isoformat()
    }


@app.get("/retention/stats", response_model=RetentionStatsResponse)
async def get_retention_stats():
    if customer_predictions is None:
        raise HTTPException(status_code=503, detail="Analytics data unavailable")
    
    # Convert numpy/pandas types to native Python types for JSON compatibility
    total = int(len(customer_predictions))
    # Check if 'churn_prediction' exists, otherwise default to 0
    churn_rate = float(customer_predictions['churn_prediction'].mean()) if 'churn_prediction' in customer_predictions.columns else 0.0
    avg_prob = float(customer_predictions['churn_probability'].mean())
    risk_dist = {str(k): int(v) for k, v in customer_predictions['risk_level'].value_counts().to_dict().items()}
    
    return {
        "total_customers": total,
        "churn_rate": churn_rate,
        "risk_distribution": risk_dist,
        "avg_churn_probability": avg_prob
    }


@app.get("/retention/top-risk")
async def get_top_risk_customers(limit: int = 10, min_probability: float = 0.7):
    if customer_predictions is None:
        raise HTTPException(status_code=503, detail="Analytics data unavailable")
    
    high_risk = customer_predictions[
        customer_predictions['churn_probability'] >= min_probability
    ].sort_values('churn_probability', ascending=False).head(limit)
    
    customers = []
    for _, row in high_risk.iterrows():
        customers.append({
            "customer_id": str(row['customer_id']),
            "churn_probability": float(row['churn_probability']),
            "risk_level": str(row['risk_level']),
            "recommendation": str(row['recommendation'])
        })
    
    return {
        "customers": customers,
        "total_count": len(customers)
    }


# =====================================================
# SERVER RUNNER
# =====================================================

if __name__ == "__main__":
    print("\n" + "="*60)
    print("🚀 STARTING QUANTUM PRICING ENGINE API")
    print("="*60)
    
    # Use the 'app' object directly for reliability
    uvicorn.run(app, host="0.0.0.0", port=8000)