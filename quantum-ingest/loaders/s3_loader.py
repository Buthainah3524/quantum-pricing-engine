"""
=====================================================
S3 DATA LOADER
=====================================================
Author: Buthainah Elfakharany
Purpose: Upload data to AWS S3 Data Lake
=====================================================
"""

import boto3
import os
import pandas as pd
from pathlib import Path
from datetime import datetime
from botocore.exceptions import ClientError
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


class S3Loader:
    """Load data to S3 Data Lake"""
    
    def __init__(
        self,
        bucket_name=None,
        region=None,
        aws_access_key_id=None,
        aws_secret_access_key=None
    ):
        """
        Initialize S3 Loader
        
        Args:
            bucket_name: S3 bucket name
            region: AWS region
            aws_access_key_id: AWS access key
            aws_secret_access_key: AWS secret key
        """
        self.bucket_name = bucket_name or os.getenv('S3_BUCKET_NAME')
        self.region = region or os.getenv('AWS_REGION', 'us-east-1')
        
        # Initialize S3 client
        self.s3_client = boto3.client(
            's3',
            region_name=self.region,
            aws_access_key_id=aws_access_key_id or os.getenv('AWS_ACCESS_KEY_ID'),
            aws_secret_access_key=aws_secret_access_key or os.getenv('AWS_SECRET_ACCESS_KEY')
        )
        
        logger.info(f"S3Loader initialized for bucket: {self.bucket_name}")
    
    def upload_file(
        self,
        local_filepath,
        s3_key,
        metadata=None
    ):
        """
        Upload a file to S3
        
        Args:
            local_filepath: Local file path
            s3_key: S3 object key (path in bucket)
            metadata: Optional metadata dictionary
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            logger.info(f"Uploading {local_filepath} to s3://{self.bucket_name}/{s3_key}")
            
            # Prepare extra args
            extra_args = {}
            if metadata:
                extra_args['Metadata'] = metadata
            
            # Upload file
            self.s3_client.upload_file(
                local_filepath,
                self.bucket_name,
                s3_key,
                ExtraArgs=extra_args
            )
            
            logger.info(f"✅ Successfully uploaded to S3")
            return True
            
        except FileNotFoundError:
            logger.error(f"❌ File not found: {local_filepath}")
            return False
            
        except ClientError as e:
            logger.error(f"❌ AWS Error: {e}")
            return False
            
        except Exception as e:
            logger.error(f"❌ Unexpected error: {e}")
            return False
    
    def upload_dataframe(
        self,
        df,
        s3_key,
        file_format='csv',
        **kwargs
    ):
        """
        Upload pandas DataFrame to S3
        
        Args:
            df: Pandas DataFrame
            s3_key: S3 object key
            file_format: File format (csv, parquet, json)
            **kwargs: Additional arguments for to_csv/to_parquet/to_json
            
        Returns:
            bool: True if successful
        """
        try:
            logger.info(f"Uploading DataFrame ({len(df):,} rows) to S3")
            
            # Create temporary file
            temp_dir = Path('temp')
            temp_dir.mkdir(exist_ok=True)
            
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            temp_file = temp_dir / f"temp_{timestamp}.{file_format}"
            
            # Save DataFrame to temporary file
            if file_format == 'csv':
                df.to_csv(temp_file, index=False, **kwargs)
            elif file_format == 'parquet':
                df.to_parquet(temp_file, index=False, **kwargs)
            elif file_format == 'json':
                df.to_json(temp_file, orient='records', lines=True, **kwargs)
            else:
                raise ValueError(f"Unsupported format: {file_format}")
            
            # Upload to S3
            success = self.upload_file(
                str(temp_file),
                s3_key,
                metadata={
                    'rows': str(len(df)),
                    'columns': str(len(df.columns)),
                    'format': file_format,
                    'upload_timestamp': datetime.now().isoformat()
                }
            )
            
            # Clean up temporary file
            temp_file.unlink()
            
            return success
            
        except Exception as e:
            logger.error(f"❌ Error uploading DataFrame: {e}")
            return False
    
    def upload_customers(self, customers_df, prefix='raw/customers/'):
        """Upload customers data to S3"""
        timestamp = datetime.now().strftime('%Y%m%d')
        s3_key = f"{prefix}customers_{timestamp}.csv"
        return self.upload_dataframe(customers_df, s3_key, file_format='csv')
    
    def upload_products(self, products_df, prefix='raw/products/'):
        """Upload products data to S3"""
        timestamp = datetime.now().strftime('%Y%m%d')
        s3_key = f"{prefix}products_{timestamp}.csv"
        return self.upload_dataframe(products_df, s3_key, file_format='csv')
    
    def upload_transactions(self, transactions_df, prefix='raw/transactions/'):
        """Upload transactions data to S3"""
        timestamp = datetime.now().strftime('%Y%m%d')
        s3_key = f"{prefix}transactions_{timestamp}.csv"
        return self.upload_dataframe(transactions_df, s3_key, file_format='csv')
    
    def list_objects(self, prefix=''):
        """
        List objects in S3 bucket
        
        Args:
            prefix: Prefix to filter objects
            
        Returns:
            list: List of object keys
        """
        try:
            response = self.s3_client.list_objects_v2(
                Bucket=self.bucket_name,
                Prefix=prefix
            )
            
            if 'Contents' in response:
                objects = [obj['Key'] for obj in response['Contents']]
                logger.info(f"Found {len(objects)} objects with prefix '{prefix}'")
                return objects
            else:
                logger.info(f"No objects found with prefix '{prefix}'")
                return []
                
        except ClientError as e:
            logger.error(f"❌ Error listing objects: {e}")
            return []
    
    def download_file(self, s3_key, local_filepath):
        """
        Download file from S3
        
        Args:
            s3_key: S3 object key
            local_filepath: Local file path to save
            
        Returns:
            bool: True if successful
        """
        try:
            logger.info(f"Downloading s3://{self.bucket_name}/{s3_key}")
            
            # Create directory if doesn't exist
            Path(local_filepath).parent.mkdir(parents=True, exist_ok=True)
            
            # Download file
            self.s3_client.download_file(
                self.bucket_name,
                s3_key,
                local_filepath
            )
            
            logger.info(f"✅ Downloaded to {local_filepath}")
            return True
            
        except ClientError as e:
            logger.error(f"❌ Error downloading file: {e}")
            return False
    
    def delete_object(self, s3_key):
        """
        Delete object from S3
        
        Args:
            s3_key: S3 object key
            
        Returns:
            bool: True if successful
        """
        try:
            logger.info(f"Deleting s3://{self.bucket_name}/{s3_key}")
            
            self.s3_client.delete_object(
                Bucket=self.bucket_name,
                Key=s3_key
            )
            
            logger.info(f"✅ Deleted successfully")
            return True
            
        except ClientError as e:
            logger.error(f"❌ Error deleting object: {e}")
            return False
    
    def get_object_metadata(self, s3_key):
        """
        Get object metadata from S3
        
        Args:
            s3_key: S3 object key
            
        Returns:
            dict: Object metadata
        """
        try:
            response = self.s3_client.head_object(
                Bucket=self.bucket_name,
                Key=s3_key
            )
            
            metadata = {
                'size': response['ContentLength'],
                'last_modified': response['LastModified'],
                'content_type': response.get('ContentType'),
                'metadata': response.get('Metadata', {})
            }
            
            return metadata
            
        except ClientError as e:
            logger.error(f"❌ Error getting metadata: {e}")
            return None


def main():
    """Test S3 Loader"""
    print("\n" + "█"*60)
    print("   S3 DATA LOADER TEST")
    print("   Quantum Pricing Engine")
    print("█"*60)
    
    # Initialize loader
    loader = S3Loader()
    
    print(f"\n{'='*60}")
    print("Testing S3 Operations...")
    print(f"{'='*60}")
    
    # Test 1: Check if bucket exists
    print("\n1. Checking bucket access...")
    try:
        loader.s3_client.head_bucket(Bucket=loader.bucket_name)
        print(f"✅ Bucket '{loader.bucket_name}' is accessible")
    except ClientError:
        print(f"❌ Bucket '{loader.bucket_name}' not found")
        print("   Run: python scripts/setup_aws.py to create it")
        return
    
    # Test 2: Upload sample data
    print("\n2. Testing file upload...")
    
    # Check if sample data exists
    customer_file = 'data/raw/customers.csv'
    if Path(customer_file).exists():
        customers_df = pd.read_csv(customer_file)
        print(f"   Found customers data: {len(customers_df):,} rows")
        
        success = loader.upload_customers(customers_df)
        if success:
            print("   ✅ Customers uploaded successfully")
        else:
            print("   ❌ Failed to upload customers")
    else:
        print(f"   ⚠️  {customer_file} not found")
        print("   Run generators first to create sample data")
    
    # Test 3: List objects
    print("\n3. Listing objects in bucket...")
    objects = loader.list_objects(prefix='raw/')
    if objects:
        print(f"   Found {len(objects)} objects:")
        for obj in objects[:5]:  # Show first 5
            print(f"   - {obj}")
        if len(objects) > 5:
            print(f"   ... and {len(objects) - 5} more")
    
    print(f"\n{'='*60}")
    print("✅ S3 Loader test complete!")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    main()