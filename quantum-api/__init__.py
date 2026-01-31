"""
=====================================================
QUANTUM PRICING ENGINE - API MODULE
=====================================================
Author: Buthainah Elfakharany
Purpose: FastAPI-based REST API services
Version: 0.1.0
Last Updated: January 2026
=====================================================

This module handles:
- RESTful API endpoints
- Real-time pricing recommendations
- Customer risk scoring
- Analytics insights
- Authentication and rate limiting
=====================================================
"""

__version__ = "0.1.0"
__author__ = "Buthainah Elfakharany"

MODULE_NAME = "quantum-api"
MODULE_DESCRIPTION = "API Services for Quantum Pricing Engine"

# API Configuration
API_TITLE = "Quantum Pricing Engine API"
API_VERSION = "0.1.0"
API_DESCRIPTION = """
AI-Powered Dynamic Pricing & Revenue Intelligence Platform

## Features
- **Dynamic Pricing**: Get optimal price recommendations
- **Customer Intelligence**: Churn risk and CLV predictions
- **Analytics**: Real-time insights and metrics

## Authentication
All endpoints require JWT authentication.
"""

__all__ = [
    "__version__",
    "__author__",
    "MODULE_NAME",
    "MODULE_DESCRIPTION",
    "API_TITLE",
    "API_VERSION",
    "API_DESCRIPTION",
]