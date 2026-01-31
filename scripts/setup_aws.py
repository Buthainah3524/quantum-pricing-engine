"""
=====================================================
AWS INFRASTRUCTURE SETUP SCRIPT
=====================================================
Author: Buthainah Elfakharany
Purpose: Automated AWS infrastructure provisioning
=====================================================
"""

import boto3
import os
from dotenv import load_dotenv
from botocore.exceptions import ClientError

# Load environment variables
load_dotenv()

# AWS Configuration
AWS_REGION = os.getenv('AWS_REGION', 'us-east-1')
S3_BUCKET_NAME = os.getenv('S3_BUCKET_NAME', 'quantum-pricing-data-dev')

def create_s3_bucket():
    """Create S3 bucket for data lake"""
    print(f"\n{'='*60}")
    print("Creating S3 Bucket...")
    print(f"{'='*60}")
    
    try:
        s3_client = boto3.client('s3', region_name=AWS_REGION)
        
        # Check if bucket exists
        try:
            s3_client.head_bucket(Bucket=S3_BUCKET_NAME)
            print(f"✓ Bucket '{S3_BUCKET_NAME}' already exists")
            return True
        except ClientError:
            pass
        
        # Create bucket
        if AWS_REGION == 'us-east-1':
            s3_client.create_bucket(Bucket=S3_BUCKET_NAME)
        else:
            s3_client.create_bucket(
                Bucket=S3_BUCKET_NAME,
                CreateBucketConfiguration={'LocationConstraint': AWS_REGION}
            )
        
        print(f"✅ Created S3 bucket: {S3_BUCKET_NAME}")
        
        # Enable versioning
        s3_client.put_bucket_versioning(
            Bucket=S3_BUCKET_NAME,
            VersioningConfiguration={'Status': 'Enabled'}
        )
        print("✓ Enabled versioning")
        
        # Add tags
        s3_client.put_bucket_tagging(
            Bucket=S3_BUCKET_NAME,
            Tagging={
                'TagSet': [
                    {'Key': 'Project', 'Value': 'quantum-pricing-engine'},
                    {'Key': 'Environment', 'Value': 'development'},
                    {'Key': 'Owner', 'Value': 'Buthainah'},
                ]
            }
        )
        print("✓ Added tags")
        
        return True
        
    except ClientError as e:
        print(f"❌ Error creating bucket: {e}")
        return False

def create_s3_folders():
    """Create folder structure in S3"""
    print(f"\n{'='*60}")
    print("Creating S3 Folder Structure...")
    print(f"{'='*60}")
    
    folders = [
        'raw/competitor_prices/',
        'raw/transactions/',
        'raw/customer_events/',
        'raw/product_catalog/',
        'raw/customers/',
        'raw/products/',
        'processed/cleaned_prices/',
        'processed/enriched_transactions/',
        'processed/customer_360/',
        'processed/analytics/pricing/',
        'processed/analytics/customer/',
        'processed/analytics/revenue/',
        'models/',
        'archive/',
        'logs/',
        'temp/',
    ]
    
    try:
        s3_client = boto3.client('s3', region_name=AWS_REGION)
        
        for folder in folders:
            s3_client.put_object(
                Bucket=S3_BUCKET_NAME,
                Key=folder
            )
            print(f"✓ Created: {folder}")
        
        print(f"\n✅ Created {len(folders)} folders in S3")
        return True
        
    except ClientError as e:
        print(f"❌ Error creating folders: {e}")
        return False

def verify_aws_credentials():
    """Verify AWS credentials work"""
    print(f"\n{'='*60}")
    print("Verifying AWS Credentials...")
    print(f"{'='*60}")
    
    try:
        sts = boto3.client('sts')
        identity = sts.get_caller_identity()
        
        print(f"✓ Account ID: {identity['Account']}")
        print(f"✓ User ARN: {identity['Arn']}")
        print(f"✓ Region: {AWS_REGION}")
        print("✅ AWS credentials verified!")
        return True
        
    except Exception as e:
        print(f"❌ AWS credentials error: {e}")
        return False

def main():
    """Main setup function"""
    print("\n" + "█"*60)
    print("   AWS INFRASTRUCTURE SETUP")
    print("   Quantum Pricing Engine")
    print("█"*60)
    
    # Step 1: Verify credentials
    if not verify_aws_credentials():
        print("\n❌ Please configure AWS credentials first!")
        return 1
    
    # Step 2: Create S3 bucket
    if not create_s3_bucket():
        return 1
    
    # Step 3: Create folder structure
    if not create_s3_folders():
        return 1
    
    print("\n" + "🎉"*30)
    print("   ✅ AWS SETUP COMPLETE!")
    print("🎉"*30 + "\n")
    
    print(f"Next steps:")
    print(f"1. Check S3 bucket: https://s3.console.aws.amazon.com/s3/buckets/{S3_BUCKET_NAME}")
    print(f"2. Upload data: python scripts/upload_to_s3.py")
    print(f"3. Setup Snowflake account")
    
    return 0

if __name__ == "__main__":
    exit(main())