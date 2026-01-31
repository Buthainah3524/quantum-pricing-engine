"""
=====================================================
QUANTUM PRICING ENGINE - DATA INGESTION MODULE
=====================================================
Author: Buthainah Elfakharany
Purpose: Data ingestion layer for competitor prices, transactions, and events
Version: 0.1.0
Last Updated: January 2026
=====================================================

This module handles:
- Web scraping of competitor prices
- Real-time event streaming
- Data generation for testing
- Data loading to S3 and Snowflake
=====================================================
"""

__version__ = "0.1.0"
__author__ = "Buthainah Elfakharany"
__email__ = "Contact via LinkedIn"

# Module metadata
MODULE_NAME = "quantum-ingest"
MODULE_DESCRIPTION = "Data Ingestion Layer for Quantum Pricing Engine"

# Import key classes/functions when needed
# from .scrapers.base_scraper import BaseScraper
# from .loaders.s3_loader import S3Loader
# from .generators.customer_generator import CustomerGenerator

__all__ = [
    "__version__",
    "__author__",
    "MODULE_NAME",
    "MODULE_DESCRIPTION",
]