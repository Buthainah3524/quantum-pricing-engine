"""
=====================================================
QUANTUM PRICING ENGINE - ML/AI BRAIN MODULE
=====================================================
Author: Buthainah Elfakharany
Purpose: Machine learning models and AI engine
Version: 0.1.0
Last Updated: January 2026
=====================================================

This module handles:
- Dynamic pricing models (elasticity, optimal price)
- Customer intelligence (churn, CLV, segmentation)
- Model training and deployment
- Feature engineering
- Real-time inference
=====================================================
"""

__version__ = "0.1.0"
__author__ = "Buthainah Elfakharany"

MODULE_NAME = "quantum-brain"
MODULE_DESCRIPTION = "ML/AI Engine for Quantum Pricing Engine"

# Model registry
AVAILABLE_MODELS = {
    "pricing": [
        "price_elasticity",
        "demand_forecast",
        "optimal_pricing_rl",
        "competitor_response",
    ],
    "customer": [
        "churn_prediction",
        "clv_prediction",
        "customer_segmentation",
        "sentiment_analysis",
    ],
}

__all__ = [
    "__version__",
    "__author__",
    "MODULE_NAME",
    "MODULE_DESCRIPTION",
    "AVAILABLE_MODELS",
]