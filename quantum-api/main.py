import pandas as pd
import joblib
import logging
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Quantum Pricing Engine API", version="2.0.0")

MODEL_PATH = "../quantum-brain/models/trained/pricing_model_latest.pkl"

class ProductFeatures(BaseModel):
    product_id: str
    inventory_pressure: float
    days_of_supply: float
    price_gap_pct: float
    current_price: float
    stock_quantity: int
    margin: float

class PricePredictionResponse(BaseModel):
    product_id: str
    recommended_price: float
    price_change_pct: float
    action: str

def load_model():
    try:
        return joblib.load(MODEL_PATH)
    except Exception as e:
        logger.error(f"Failed to load model from {MODEL_PATH}: {str(e)}")
        raise RuntimeError("Prediction model not available.")

pricing_model = load_model()

@app.get("/health")
def health_check():
    return {"status": "online", "model_version": "XGBoost_v2.1"}

@app.post("/predict", response_model=PricePredictionResponse)
async def predict_optimization(features: ProductFeatures):
    try:
        input_df = pd.DataFrame([features.dict(exclude={'product_id'})])
        
        # XGBoost prediction
        prediction_pct = float(pricing_model.predict(input_df)[0])
        
        recommended_price = features.current_price * (1 + (prediction_pct / 100))
        
        action = "Maintain"
        if prediction_pct > 5: action = "Increase"
        elif prediction_pct < -5: action = "Decrease"

        return {
            "product_id": features.product_id,
            "recommended_price": round(recommended_price, 2),
            "price_change_pct": round(prediction_pct, 4),
            "action": action
        }
    except Exception as e:
        logger.error(f"Inference error: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal inference error.")