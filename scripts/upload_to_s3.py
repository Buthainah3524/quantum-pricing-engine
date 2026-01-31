"""
=====================================================
UPLOAD ALL DATA TO S3
=====================================================
Purpose: Upload generated data to S3 Data Lake
=====================================================
"""

import sys
from pathlib import Path
import pandas as pd

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from quantum_ingest.loaders.s3_loader import S3Loader


def main():
    """Upload all data to S3"""
    print("\n" + "█"*60)
    print("   UPLOAD DATA TO S3")
    print("   Quantum Pricing Engine")
    print("█"*60)
    
    # Initialize S3 Loader
    print(f"\n{'='*60}")
    print("Initializing S3 Loader...")
    print(f"{'='*60}")
    
    loader = S3Loader()
    
    # Check bucket access
    print(f"\nBucket: {loader.bucket_name}")
    print(f"Region: {loader.region}")
    
    try:
        loader.s3_client.head_bucket(Bucket=loader.bucket_name)
        print("✅ Bucket is accessible")
    except Exception as e:
        print(f"❌ Cannot access bucket: {e}")
        print("\nPlease run: python scripts/setup_aws.py")
        return False
    
    # Files to upload
    files_to_upload = [
        {
            'local': 'data/raw/customers.csv',
            'type': 'customers',
            'prefix': 'raw/customers/'
        },
        {
            'local': 'data/raw/products.csv',
            'type': 'products',
            'prefix': 'raw/products/'
        },
        {
            'local': 'data/raw/transactions.csv',
            'type': 'transactions',
            'prefix': 'raw/transactions/'
        }
    ]
    
    # Upload each file
    print(f"\n{'='*60}")
    print("Uploading Files to S3...")
    print(f"{'='*60}")
    
    upload_results = []
    
    for file_info in files_to_upload:
        local_path = Path(file_info['local'])
        
        if not local_path.exists():
            print(f"\n⚠️  {local_path} not found - skipping")
            continue
        
        print(f"\n📤 Uploading {file_info['type']}...")
        
        # Read dataframe
        df = pd.read_csv(local_path)
        print(f"   Rows: {len(df):,}")
        print(f"   Size: {local_path.stat().st_size / 1024 / 1024:.2f} MB")
        
        # Upload
        if file_info['type'] == 'customers':
            success = loader.upload_customers(df, prefix=file_info['prefix'])
        elif file_info['type'] == 'products':
            success = loader.upload_products(df, prefix=file_info['prefix'])
        elif file_info['type'] == 'transactions':
            success = loader.upload_transactions(df, prefix=file_info['prefix'])
        
        if success:
            print(f"   ✅ Uploaded successfully")
            upload_results.append({
                'type': file_info['type'],
                'rows': len(df),
                'status': 'success'
            })
        else:
            print(f"   ❌ Upload failed")
            upload_results.append({
                'type': file_info['type'],
                'status': 'failed'
            })
    
    # Summary
    print(f"\n{'='*60}")
    print("UPLOAD SUMMARY")
    print(f"{'='*60}")
    
    successful = [r for r in upload_results if r['status'] == 'success']
    failed = [r for r in upload_results if r['status'] == 'failed']
    
    print(f"\n✅ Successful: {len(successful)}")
    for result in successful:
        print(f"   - {result['type']}: {result.get('rows', 0):,} rows")
    
    if failed:
        print(f"\n❌ Failed: {len(failed)}")
        for result in failed:
            print(f"   - {result['type']}")
    
    # List uploaded objects
    print(f"\n{'='*60}")
    print("S3 Objects:")
    print(f"{'='*60}")
    
    objects = loader.list_objects(prefix='raw/')
    if objects:
        print(f"\nFound {len(objects)} objects in S3:")
        for obj in objects:
            print(f"   ✓ s3://{loader.bucket_name}/{obj}")
    
    print(f"\n{'='*60}")
    if len(successful) == len(upload_results):
        print("🎉 ALL FILES UPLOADED SUCCESSFULLY!")
    else:
        print("⚠️  SOME UPLOADS FAILED")
    print(f"{'='*60}\n")
    
    return len(successful) == len(upload_results)


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)