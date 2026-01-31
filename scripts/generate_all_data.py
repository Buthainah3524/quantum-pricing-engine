"""
=====================================================
GENERATE ALL SAMPLE DATA
=====================================================
Purpose: Generate all sample datasets in one go
=====================================================
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from quantum_ingest.generators.customer_generator import CustomerGenerator
from quantum_ingest.generators.product_generator import ProductGenerator
from quantum_ingest.generators.transaction_generator import TransactionGenerator
import pandas as pd


def main():
    """Generate all sample data"""
    print("\n" + "█"*60)
    print("   QUANTUM PRICING ENGINE")
    print("   COMPLETE DATA GENERATION")
    print("█"*60)
    
    # Configuration
    NUM_CUSTOMERS = 10000
    NUM_PRODUCTS = 1000
    NUM_TRANSACTIONS = 50000
    DATE_RANGE_DAYS = 365
    
    print(f"\n{'='*60}")
    print("Configuration:")
    print(f"{'='*60}")
    print(f"Customers: {NUM_CUSTOMERS:,}")
    print(f"Products: {NUM_PRODUCTS:,}")
    print(f"Transactions: {NUM_TRANSACTIONS:,}")
    print(f"Date Range: {DATE_RANGE_DAYS} days")
    
    # Step 1: Generate Customers
    print(f"\n{'='*60}")
    print("STEP 1: Generating Customers")
    print(f"{'='*60}")
    
    customer_gen = CustomerGenerator(num_customers=NUM_CUSTOMERS)
    customers_df = customer_gen.generate_customers()
    customer_gen.save_to_csv(customers_df)
    
    print(f"\n✅ Customers generated: {len(customers_df):,}")
    print(f"   Segments: {customers_df['segment'].value_counts().to_dict()}")
    print(f"   Churn Rate: {customers_df['is_churned'].mean():.1%}")
    
    # Step 2: Generate Products
    print(f"\n{'='*60}")
    print("STEP 2: Generating Products")
    print(f"{'='*60}")
    
    product_gen = ProductGenerator(num_products=NUM_PRODUCTS)
    products_df = product_gen.generate_products()
    product_gen.save_to_csv(products_df)
    
    print(f"\n✅ Products generated: {len(products_df):,}")
    print(f"   Categories: {products_df['category'].value_counts().to_dict()}")
    print(f"   Avg Price: ${products_df['current_price'].mean():.2f}")
    
    # Step 3: Generate Transactions
    print(f"\n{'='*60}")
    print("STEP 3: Generating Transactions")
    print(f"{'='*60}")
    
    transaction_gen = TransactionGenerator(
        customers_df=customers_df,
        products_df=products_df,
        num_transactions=NUM_TRANSACTIONS,
        date_range_days=DATE_RANGE_DAYS
    )
    transactions_df = transaction_gen.generate_transactions()
    transaction_gen.save_to_csv(transactions_df)
    
    print(f"\n✅ Transactions generated: {len(transactions_df):,}")
    print(f"   Total Revenue: ${transactions_df['revenue'].sum():,.2f}")
    print(f"   Avg Order Value: ${transactions_df['total_amount'].mean():.2f}")
    
    # Summary Statistics
    print(f"\n{'='*60}")
    print("GENERATION SUMMARY")
    print(f"{'='*60}")
    
    print(f"\n📊 Dataset Statistics:")
    print(f"   Customers: {len(customers_df):,}")
    print(f"   Products: {len(products_df):,}")
    print(f"   Transactions: {len(transactions_df):,}")
    
    print(f"\n💰 Business Metrics:")
    print(f"   Total Revenue: ${transactions_df['revenue'].sum():,.2f}")
    print(f"   Total CLV: ${customers_df['total_spent'].sum():,.2f}")
    print(f"   Avg Customer Value: ${customers_df['total_spent'].mean():.2f}")
    print(f"   Avg Product Price: ${products_df['current_price'].mean():.2f}")
    
    print(f"\n📁 Files Saved:")
    print(f"   ✓ data/raw/customers.csv")
    print(f"   ✓ data/raw/products.csv")
    print(f"   ✓ data/raw/transactions.csv")
    
    print(f"\n{'='*60}")
    print("🎉 ALL DATA GENERATED SUCCESSFULLY!")
    print(f"{'='*60}")
    
    print(f"\n🚀 Next Steps:")
    print(f"   1. Run: python scripts/setup_aws.py")
    print(f"   2. Run: python scripts/upload_to_s3.py")
    print(f"   3. Setup Snowflake and load data")
    
    print()
    
    return {
        'customers': customers_df,
        'products': products_df,
        'transactions': transactions_df
    }


if __name__ == "__main__":
    data = main()