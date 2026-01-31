"""
=====================================================
QUANTUM PRICING ENGINE - TRANSFORMATION MODULE
=====================================================
Author: Buthainah Elfakharany
Purpose: dbt-based data transformation layer
Version: 0.1.0
Last Updated: January 2026
=====================================================

This module handles:
- dbt models (staging, intermediate, marts)
- Data quality tests
- Business logic transformations
- Feature engineering for ML
=====================================================
"""

__version__ = "0.1.0"
__author__ = "Buthainah Elfakharany"

MODULE_NAME = "quantum-transform"
MODULE_DESCRIPTION = "dbt Transformation Layer for Quantum Pricing Engine"

__all__ = [
    "__version__",
    "__author__",
    "MODULE_NAME",
    "MODULE_DESCRIPTION",
]