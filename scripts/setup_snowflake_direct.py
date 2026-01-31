"""
=====================================================
SNOWFLAKE SETUP - DIRECT SQL
=====================================================
Author: Buthainah Elfakharany
Purpose: Setup Snowflake database and schemas
=====================================================
"""

import snowflake.connector
import pandas as pd
from pathlib import Path

# Snowflake credentials
SNOWFLAKE_CONFIG = {
    'account': 'NKSSMFI-KK84996',
    'user': 'BUTHAINAH3524',
    'password': 'ButhainahAtef432003',
    'warehouse': 'QUANTUM_WH',
    'role': 'ACCOUNTADMIN'
}

def connect_snowflake():
    """Connect to Snowflake"""
    print("\n" + "="*60)
    print("Connecting to Snowflake...")
    print("="*60)
    
    try:
        conn = snowflake.connector.connect(**SNOWFLAKE_CONFIG)
        print("✅ Connected successfully!")
        return conn
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        return None

def setup_database(conn):
    """Create database and schemas"""
    print("\n" + "="*60)
    print("Setting up Database and Schemas...")
    print("="*60)
    
    cursor = conn.cursor()
    
    try:
        # Create database
        cursor.execute("CREATE DATABASE IF NOT EXISTS QUANTUM_DB")
        print("✓ Database: QUANTUM_DB")
        
        # Use database
        cursor.execute("USE DATABASE QUANTUM_DB")
        
        # Create warehouse
        cursor.execute("""
            CREATE WAREHOUSE IF NOT EXISTS QUANTUM_WH 
            WITH WAREHOUSE_SIZE = 'XSMALL' 
            AUTO_SUSPEND = 300 
            AUTO_RESUME = TRUE
        """)
        print("✓ Warehouse: QUANTUM_WH")
        
        # Create schemas
        schemas = ['RAW', 'STAGING', 'ANALYTICS', 'ML_FEATURES']
        for schema in schemas:
            cursor.execute(f"CREATE SCHEMA IF NOT EXISTS {schema}")
            print(f"✓ Schema: {schema}")
        
        print("\n✅ Database setup complete!")
        return True
        
    except Exception as e:
        print(f"❌ Setup failed: {e}")
        return False

def create_tables(conn):
    """Create tables in RAW schema"""
    print("\n" + "="*60)
    print("Creating Tables...")
    print("="*60)
    
    cursor = conn.cursor()
    
    try:
        cursor.execute("USE SCHEMA RAW")
        
        # Customers table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS CUSTOMERS_RAW (
                customer_id VARCHAR(100),
                first_name VARCHAR(50),
                last_name VARCHAR(50),
                email VARCHAR(100),
                phone VARCHAR(50),
                city VARCHAR(50),
                registration_date TIMESTAMP,
                last_purchase_date TIMESTAMP,
                days_since_last_purchase NUMBER,
                total_orders NUMBER,
                total_spent FLOAT,
                avg_order_value FLOAT,
                purchase_frequency FLOAT,
                segment VARCHAR(50),
                price_sensitivity FLOAT,
                is_churned BOOLEAN,
                churn_probability FLOAT,
                recency_score NUMBER,
                frequency_score NUMBER,
                monetary_score NUMBER,
                rfm_score NUMBER,
                customer_lifetime_months FLOAT,
                predicted_clv_12m FLOAT
            )
        """)
        print("✓ Table: CUSTOMERS_RAW")
        
        # Products table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS PRODUCTS_RAW (
                product_id VARCHAR(100),
                sku VARCHAR(50),
                product_name VARCHAR(200),
                category VARCHAR(50),
                subcategory VARCHAR(50),
                brand VARCHAR(50),
                brand_tier VARCHAR(50),
                current_price FLOAT,
                cost FLOAT,
                margin FLOAT,
                profit_margin_pct FLOAT,
                competitor_avg_price FLOAT,
                price_difference_pct FLOAT,
                price_positioning VARCHAR(50),
                stock_quantity NUMBER,
                is_in_stock BOOLEAN,
                stock_status VARCHAR(50),
                stock_health VARCHAR(50),
                days_of_supply NUMBER,
                units_sold_30d NUMBER,
                revenue_30d FLOAT,
                profit_30d FLOAT,
                sales_velocity VARCHAR(50),
                views_30d NUMBER,
                conversion_rate FLOAT,
                avg_rating FLOAT,
                num_reviews NUMBER,
                launch_date TIMESTAMP,
                days_since_launch NUMBER,
                lifecycle_stage VARCHAR(50),
                performance_score FLOAT,
                product_health_score FLOAT,
                demand_level VARCHAR(50),
                price_position VARCHAR(50),
                price_elasticity FLOAT,
                is_featured BOOLEAN,
                is_bestseller BOOLEAN,
                is_new_arrival BOOLEAN,
                needs_price_optimization BOOLEAN
            )
        """)
        print("✓ Table: PRODUCTS_RAW")
        
        # Transactions table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS TRANSACTIONS_RAW (
                transaction_id VARCHAR(100),
                customer_id VARCHAR(100),
                transaction_date TIMESTAMP,
                year NUMBER,
                month NUMBER,
                day NUMBER,
                day_of_week VARCHAR(20),
                hour NUMBER,
                is_weekend BOOLEAN,
                num_items NUMBER,
                subtotal FLOAT,
                discount_pct FLOAT,
                discount_amount FLOAT,
                shipping_cost FLOAT,
                tax_amount FLOAT,
                total_amount FLOAT,
                status VARCHAR(50),
                payment_method VARCHAR(50),
                device_type VARCHAR(50),
                channel VARCHAR(50),
                customer_segment VARCHAR(50),
                revenue FLOAT,
                estimated_profit FLOAT,
                order_size VARCHAR(50),
                discount_category VARCHAR(50),
                is_discounted BOOLEAN,
                avg_item_value FLOAT
            )
        """)
        print("✓ Table: TRANSACTIONS_RAW")
        
        print("\n✅ All tables created!")
        return True
        
    except Exception as e:
        print(f"❌ Table creation failed: {e}")
        return False
def load_data(conn):
    """Load CSV data into Snowflake"""
    print("\n" + "="*60)
    print("Loading Data...")
    print("="*60)
    
    cursor = conn.cursor()
    cursor.execute("USE SCHEMA RAW")
    
    # Data files
    data_files = [
        ('data/raw/customers.csv', 'CUSTOMERS_RAW'),
        ('data/raw/products.csv', 'PRODUCTS_RAW'),
        ('data/raw/transactions.csv', 'TRANSACTIONS_RAW')
    ]
    
    for file_path, table_name in data_files:
        try:
            if not Path(file_path).exists():
                print(f"⚠️  {file_path} not found - skipping")
                continue
            
            # Read CSV
            df = pd.read_csv(file_path)
            print(f"\n📥 Loading {table_name}...")
            print(f"   Rows: {len(df):,}")
            
            # Truncate table
            cursor.execute(f"TRUNCATE TABLE {table_name}")
            
            # Use Snowflake's write_pandas (easier and faster)
            from snowflake.connector.pandas_tools import write_pandas
            
            success, nchunks, nrows, _ = write_pandas(
                conn=conn,
                df=df,
                table_name=table_name,
                schema='RAW',
                database='QUANTUM_DB'
            )
            
            if success:
                print(f"   ✅ Loaded {nrows:,} rows in {nchunks} chunks")
            else:
                print(f"   ❌ Load failed")
            
        except Exception as e:
            print(f"   ❌ Error loading {table_name}: {e}")
            import traceback
            traceback.print_exc()
    
    print("\n✅ Data loading complete!")
def verify_setup(conn):
    """Verify everything is set up correctly"""
    print("\n" + "="*60)
    print("Verifying Setup...")
    print("="*60)
    
    cursor = conn.cursor()
    
    try:
        # Show databases
        cursor.execute("SHOW DATABASES LIKE 'QUANTUM_DB'")
        print("\n✓ Database exists")
        
        # Show schemas
        cursor.execute("USE DATABASE QUANTUM_DB")
        cursor.execute("SHOW SCHEMAS")
        print("\n📊 Schemas:")
        for row in cursor:
            print(f"   - {row[1]}")
        
        # Show tables
        cursor.execute("USE SCHEMA RAW")
        cursor.execute("SHOW TABLES")
        print("\n📋 Tables in RAW schema:")
        for row in cursor:
            print(f"   - {row[1]}")
        
        # Row counts
        print("\n📊 Row Counts:")
        for table in ['CUSTOMERS_RAW', 'PRODUCTS_RAW', 'TRANSACTIONS_RAW']:
            try:
                cursor.execute(f"SELECT COUNT(*) FROM {table}")
                count = cursor.fetchone()[0]
                print(f"   - {table}: {count:,} rows")
            except:
                print(f"   - {table}: 0 rows (empty)")
        
        print("\n✅ Verification complete!")
        
    except Exception as e:
        print(f"❌ Verification failed: {e}")

def main():
    """Main execution"""
    print("\n" + "█"*60)
    print("   SNOWFLAKE SETUP - DIRECT SQL")
    print("   Quantum Pricing Engine")
    print("█"*60)
    
    # Connect
    conn = connect_snowflake()
    if not conn:
        return 1
    
    # Setup database
    if not setup_database(conn):
        return 1
    
    # Create tables
    if not create_tables(conn):
        return 1
    
    # Load data
    load_data(conn)
    
    # Verify
    verify_setup(conn)
    
    # Close
    conn.close()
    
    print("\n" + "🎉"*30)
    print("   ✅ SNOWFLAKE SETUP COMPLETE!")
    print("🎉"*30)
    
    print("\n🚀 Next Steps:")
    print("   1. Login to Snowflake: https://NKSSMFI-KK84996.snowflakecomputing.com")
    print("   2. Run queries to explore data")
    print("   3. Build transformations")
    
    return 0

if __name__ == "__main__":
    exit(main())