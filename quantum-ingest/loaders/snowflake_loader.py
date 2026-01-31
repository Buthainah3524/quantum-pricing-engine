"""
=====================================================
SNOWFLAKE DATA LOADER
=====================================================
Author: Buthainah Elfakharany
Purpose: Load data from S3 to Snowflake Data Warehouse
=====================================================
"""

import snowflake.connector
from snowflake.connector import DictCursor
import pandas as pd
import os
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()


class SnowflakeLoader:
    """Load data to Snowflake Data Warehouse"""
    
    def __init__(
        self,
        account=None,
        user=None,
        password=None,
        warehouse=None,
        database=None,
        schema=None,
        role=None
    ):
        """
        Initialize Snowflake Loader
        
        Args:
            account: Snowflake account identifier
            user: Snowflake username
            password: Snowflake password
            warehouse: Warehouse name
            database: Database name
            schema: Schema name
            role: Role name
        """
        self.account = account or os.getenv('SNOWFLAKE_ACCOUNT')
        self.user = user or os.getenv('SNOWFLAKE_USER')
        self.password = password or os.getenv('SNOWFLAKE_PASSWORD')
        self.warehouse = warehouse or os.getenv('SNOWFLAKE_WAREHOUSE', 'QUANTUM_WH')
        self.database = database or os.getenv('SNOWFLAKE_DATABASE', 'QUANTUM_DB')
        self.schema = schema or os.getenv('SNOWFLAKE_SCHEMA_RAW', 'RAW')
        self.role = role or os.getenv('SNOWFLAKE_ROLE', 'ACCOUNTADMIN')
        
        self.conn = None
        self.cursor = None
        
        logger.info(f"SnowflakeLoader initialized for {self.database}.{self.schema}")
    
    def connect(self):
        """Establish connection to Snowflake"""
        try:
            if not all([self.account, self.user, self.password]):
                raise ValueError("Missing Snowflake credentials. Please configure .env file.")
            
            logger.info(f"Connecting to Snowflake account: {self.account}")
            
            self.conn = snowflake.connector.connect(
                account=self.account,
                user=self.user,
                password=self.password,
                warehouse=self.warehouse,
                database=self.database,
                schema=self.schema,
                role=self.role
            )
            
            self.cursor = self.conn.cursor(DictCursor)
            
            logger.info("✅ Connected to Snowflake successfully")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to connect to Snowflake: {e}")
            return False
    
    def disconnect(self):
        """Close Snowflake connection"""
        try:
            if self.cursor:
                self.cursor.close()
            if self.conn:
                self.conn.close()
            logger.info("Disconnected from Snowflake")
        except Exception as e:
            logger.error(f"Error disconnecting: {e}")
    
    def execute_query(self, query, params=None):
        """
        Execute a SQL query
        
        Args:
            query: SQL query string
            params: Query parameters
            
        Returns:
            Result of query execution
        """
        try:
            if not self.conn:
                self.connect()
            
            if params:
                self.cursor.execute(query, params)
            else:
                self.cursor.execute(query)
            
            return self.cursor.fetchall()
            
        except Exception as e:
            logger.error(f"❌ Query execution failed: {e}")
            logger.error(f"Query: {query}")
            return None
    
    def create_database_schema(self):
        """Create database and schemas if they don't exist"""
        try:
            logger.info("Creating database and schemas...")
            
            # Create database
            query = f"CREATE DATABASE IF NOT EXISTS {self.database}"
            self.execute_query(query)
            logger.info(f"✓ Database: {self.database}")
            
            # Use database
            self.execute_query(f"USE DATABASE {self.database}")
            
            # Create schemas
            schemas = ['RAW', 'STAGING', 'ANALYTICS', 'ML_FEATURES']
            for schema in schemas:
                query = f"CREATE SCHEMA IF NOT EXISTS {schema}"
                self.execute_query(query)
                logger.info(f"✓ Schema: {schema}")
            
            logger.info("✅ Database and schemas created successfully")
            return True
            
        except Exception as e:
            logger.error(f"❌ Error creating database/schemas: {e}")
            return False
    
    def create_table_from_dataframe(
        self,
        df,
        table_name,
        if_exists='fail'
    ):
        """
        Create table from pandas DataFrame
        
        Args:
            df: Pandas DataFrame
            table_name: Target table name
            if_exists: Action if table exists ('fail', 'replace', 'append')
            
        Returns:
            bool: True if successful
        """
        try:
            logger.info(f"Creating table {table_name} from DataFrame...")
            
            # Drop table if replace
            if if_exists == 'replace':
                self.execute_query(f"DROP TABLE IF EXISTS {table_name}")
            
            # Map pandas dtypes to Snowflake types
            type_mapping = {
                'int64': 'NUMBER',
                'float64': 'FLOAT',
                'object': 'VARCHAR',
                'bool': 'BOOLEAN',
                'datetime64[ns]': 'TIMESTAMP',
                'datetime64[ns, UTC]': 'TIMESTAMP'
            }
            
            # Build CREATE TABLE statement
            columns = []
            for col_name, dtype in df.dtypes.items():
                sf_type = type_mapping.get(str(dtype), 'VARCHAR')
                
                # Increase VARCHAR size for long strings
                if sf_type == 'VARCHAR':
                    max_len = df[col_name].astype(str).str.len().max()
                    size = min(max(max_len * 2, 100), 16777216)  # Max VARCHAR size
                    sf_type = f'VARCHAR({size})'
                
                columns.append(f"{col_name} {sf_type}")
            
            create_query = f"""
                CREATE TABLE IF NOT EXISTS {table_name} (
                    {', '.join(columns)}
                )
            """
            
            self.execute_query(create_query)
            logger.info(f"✅ Table {table_name} created with {len(columns)} columns")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Error creating table: {e}")
            return False
    
    def load_dataframe(
        self,
        df,
        table_name,
        if_exists='append',
        chunk_size=10000
    ):
        """
        Load pandas DataFrame to Snowflake table
        
        Args:
            df: Pandas DataFrame
            table_name: Target table name
            if_exists: Action if table exists ('fail', 'replace', 'append')
            chunk_size: Number of rows per batch
            
        Returns:
            bool: True if successful
        """
        try:
            logger.info(f"Loading {len(df):,} rows to {table_name}...")
            
            if not self.conn:
                self.connect()
            
            # Create table if doesn't exist
            table_exists = self.table_exists(table_name)
            
            if not table_exists:
                self.create_table_from_dataframe(df, table_name)
            elif if_exists == 'replace':
                self.execute_query(f"TRUNCATE TABLE {table_name}")
            
            # Insert data in chunks
            total_rows = len(df)
            rows_inserted = 0
            
            for start_idx in range(0, total_rows, chunk_size):
                end_idx = min(start_idx + chunk_size, total_rows)
                chunk = df.iloc[start_idx:end_idx]
                
                # Build INSERT statement
                columns = ', '.join(chunk.columns)
                placeholders = ', '.join(['%s'] * len(chunk.columns))
                
                insert_query = f"""
                    INSERT INTO {table_name} ({columns})
                    VALUES ({placeholders})
                """
                
                # Convert chunk to list of tuples
                values = [tuple(row) for row in chunk.values]
                
                # Execute batch insert
                self.cursor.executemany(insert_query, values)
                
                rows_inserted += len(chunk)
                logger.info(f"   Inserted {rows_inserted:,}/{total_rows:,} rows")
            
            self.conn.commit()
            logger.info(f"✅ Successfully loaded {rows_inserted:,} rows to {table_name}")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Error loading DataFrame: {e}")
            if self.conn:
                self.conn.rollback()
            return False
    
    def load_from_csv(
        self,
        csv_filepath,
        table_name,
        if_exists='append'
    ):
        """
        Load data from CSV file to Snowflake
        
        Args:
            csv_filepath: Path to CSV file
            table_name: Target table name
            if_exists: Action if table exists
            
        Returns:
            bool: True if successful
        """
        try:
            logger.info(f"Loading CSV file: {csv_filepath}")
            
            # Read CSV
            df = pd.read_csv(csv_filepath)
            logger.info(f"Read {len(df):,} rows from CSV")
            
            # Load to Snowflake
            return self.load_dataframe(df, table_name, if_exists=if_exists)
            
        except Exception as e:
            logger.error(f"❌ Error loading CSV: {e}")
            return False
    
    def table_exists(self, table_name):
        """Check if table exists"""
        try:
            query = f"""
                SELECT COUNT(*) as count
                FROM INFORMATION_SCHEMA.TABLES
                WHERE TABLE_SCHEMA = '{self.schema}'
                AND TABLE_NAME = '{table_name.upper()}'
            """
            result = self.execute_query(query)
            return result[0]['COUNT'] > 0 if result else False
            
        except Exception as e:
            logger.error(f"Error checking table existence: {e}")
            return False
    
    def get_row_count(self, table_name):
        """Get row count from table"""
        try:
            query = f"SELECT COUNT(*) as count FROM {table_name}"
            result = self.execute_query(query)
            return result[0]['COUNT'] if result else 0
            
        except Exception as e:
            logger.error(f"Error getting row count: {e}")
            return 0
    
    def load_customers(self, customers_df):
        """Load customers data"""
        return self.load_dataframe(
            customers_df,
            'CUSTOMERS_RAW',
            if_exists='replace'
        )
    
    def load_products(self, products_df):
        """Load products data"""
        return self.load_dataframe(
            products_df,
            'PRODUCTS_RAW',
            if_exists='replace'
        )
    
    def load_transactions(self, transactions_df):
        """Load transactions data"""
        return self.load_dataframe(
            transactions_df,
            'TRANSACTIONS_RAW',
            if_exists='append'
        )
    
    def execute_sql_file(self, sql_filepath):
        """
        Execute SQL statements from file
        
        Args:
            sql_filepath: Path to SQL file
            
        Returns:
            bool: True if successful
        """
        try:
            logger.info(f"Executing SQL file: {sql_filepath}")
            
            with open(sql_filepath, 'r') as f:
                sql_content = f.read()
            
            # Split by semicolon and execute each statement
            statements = [s.strip() for s in sql_content.split(';') if s.strip()]
            
            for statement in statements:
                self.execute_query(statement)
                logger.info(f"✓ Executed statement")
            
            logger.info(f"✅ Executed {len(statements)} statements")
            return True
            
        except Exception as e:
            logger.error(f"❌ Error executing SQL file: {e}")
            return False


def main():
    """Test Snowflake Loader"""
    print("\n" + "█"*60)
    print("   SNOWFLAKE DATA LOADER TEST")
    print("   Quantum Pricing Engine")
    print("█"*60)
    
    print(f"\n{'='*60}")
    print("Testing Snowflake Connection...")
    print(f"{'='*60}")
    
    # Check if credentials are configured
    if not os.getenv('SNOWFLAKE_ACCOUNT'):
        print("\n⚠️  Snowflake credentials not configured!")
        print("\nTo setup Snowflake:")
        print("1. Sign up at: https://signup.snowflake.com/")
        print("2. Choose AWS as cloud provider")
        print("3. Select region: us-east-1")
        print("4. Get your account identifier")
        print("5. Add credentials to .env file:")
        print("   SNOWFLAKE_ACCOUNT=your_account")
        print("   SNOWFLAKE_USER=your_username")
        print("   SNOWFLAKE_PASSWORD=your_password")
        print("\n" + "="*60 + "\n")
        return
    
    # Initialize loader
    loader = SnowflakeLoader()
    
    # Test connection
    print("\n1. Testing connection...")
    if not loader.connect():
        print("❌ Failed to connect to Snowflake")
        print("   Please check your credentials in .env file")
        return
    
    print("✅ Connected successfully!")
    
    # Test database/schema creation
    print("\n2. Creating database and schemas...")
    if loader.create_database_schema():
        print("✅ Database and schemas ready")
    
    # Test loading sample data
    print("\n3. Testing data load...")
    
    customer_file = 'data/raw/customers.csv'
    if Path(customer_file).exists():
        customers_df = pd.read_csv(customer_file)
        print(f"   Found customers data: {len(customers_df):,} rows")
        
        # Load sample (first 100 rows for testing)
        sample_df = customers_df.head(100)
        success = loader.load_customers(sample_df)
        
        if success:
            row_count = loader.get_row_count('CUSTOMERS_RAW')
            print(f"✅ Loaded {row_count:,} customers to Snowflake")
    else:
        print("   ⚠️  No sample data found")
        print("   Run generators first to create sample data")
    
    # Disconnect
    loader.disconnect()
    
    print(f"\n{'='*60}")
    print("✅ Snowflake Loader test complete!")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    main()