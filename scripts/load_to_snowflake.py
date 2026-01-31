"""
=====================================================
LOAD DATA TO SNOWFLAKE
=====================================================
Purpose: Load data from S3/local to Snowflake
=====================================================
"""

import sys
from pathlib import Path
import pandas as pd

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from quantum_ingest.loaders.snowflake_loader import SnowflakeLoader


def main():
    """Load all data to Snowflake"""
    print("\n" + "█"*60)
    print("   LOAD DATA TO SNOWFLAKE")
    print("   Quantum Pricing Engine")
    print("█"*60)
    
    # Initialize Snowflake Loader
    print(f"\n{'='*60}")
    print("Initializing Snowflake Loader...")
    print(f"{'='*60}")
    
    loader = SnowflakeLoader()
    
    # Connect
    if not loader.connect():
        print("\n❌ Failed to connect to Snowflake")
        print("\nPlease configure Snowflake credentials in .env:")
        print("   SNOWFLAKE_ACCOUNT=your_account")
        print("   SNOWFLAKE_USER=your_username")
        print("   SNOWFLAKE_PASSWORD=your_password")
        return False
    
    # Create database and schemas
    print(f"\n{'='*60}")
    print("Setting up Database...")
    print(f"{'='*60}")
    
    if not loader.create_database_schema():
        print("❌ Failed to create database/schemas")
        return False
    
    # Files to load
    files_to_load = [
        {
            'local': 'data/raw/customers.csv',
            'table': 'CUSTOMERS_RAW',
            'type': 'customers'
        },
        {
            'local': 'data/raw/products.csv',
            'table': 'PRODUCTS_RAW',
            'type': 'products'
        },
        {
            'local': 'data/raw/transactions.csv',
            'table': 'TRANSACTIONS_RAW',
            'type': 'transactions'
        }
    ]
    
    # Load each file
    print(f"\n{'='*60}")
    print("Loading Data to Snowflake...")
    print(f"{'='*60}")
    
    load_results = []
    
    for file_info in files_to_load:
        local_path = Path(file_info['local'])
        
        if not local_path.exists():
            print(f"\n⚠️  {local_path} not found - skipping")
            continue
        
        print(f"\n📥 Loading {file_info['type']} to {file_info['table']}...")
        
        # Read dataframe
        df = pd.read_csv(local_path)
        print(f"   Rows: {len(df):,}")
        print(f"   Columns: {len(df.columns)}")
        
        # Load to Snowflake
        if file_info['type'] == 'customers':
            success = loader.load_customers(df)
        elif file_info['type'] == 'products':
            success = loader.load_products(df)
        elif file_info['type'] == 'transactions':
            success = loader.load_transactions(df)
        
        if success:
            # Verify row count
            row_count = loader.get_row_count(file_info['table'])
            print(f"   ✅ Loaded successfully")
            print(f"   Rows in table: {row_count:,}")
            
            load_results.append({
                'type': file_info['type'],
                'table': file_info['table'],
                'rows': row_count,
                'status': 'success'
            })
        else:
            print(f"   ❌ Load failed")
            load_results.append({
                'type': file_info['type'],
                'table': file_info['table'],
                'status': 'failed'
            })
    
    # Summary
    print(f"\n{'='*60}")
    print("LOAD SUMMARY")
    print(f"{'='*60}")
    
    successful = [r for r in load_results if r['status'] == 'success']
    failed = [r for r in load_results if r['status'] == 'failed']
    
    print(f"\n✅ Successful: {len(successful)}")
    for result in successful:
        print(f"   - {result['table']}: {result.get('rows', 0):,} rows")
    
    if failed:
        print(f"\n❌ Failed: {len(failed)}")
        for result in failed:
            print(f"   - {result['table']}")
    
    print(f"\n{'='*60}")
    if len(successful) == len(load_results):
        print("🎉 ALL DATA LOADED SUCCESSFULLY!")
    else:
        print("⚠️  SOME LOADS FAILED")
    print(f"{'='*60}\n")
    
    # Disconnect
    loader.disconnect()
    
    return len(successful) == len(load_results)


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)