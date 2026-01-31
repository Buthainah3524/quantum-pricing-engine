"""
=====================================================
QUANTUM PRICING ENGINE - SETUP TESTS
=====================================================
Author: Buthainah Elfakharany
Purpose: Verify that the development environment is correctly configured
Last Updated: January 2026
=====================================================
"""

import sys
import os
from pathlib import Path
import importlib

def test_python_version():
    """Test that Python version is 3.12 or higher"""
    print("\n" + "="*60)
    print("Testing Python Version...")
    print("="*60)
    
    python_version = sys.version_info
    required_major = 3
    required_minor = 12
    
    print(f"✓ Python Version: {python_version.major}.{python_version.minor}.{python_version.micro}")
    
    assert python_version.major >= required_major, f"Python {required_major}+ required"
    assert python_version.minor >= required_minor, f"Python {required_major}.{required_minor}+ required"
    
    print("✅ Python version check PASSED")


def test_critical_imports():
    """Test that critical packages can be imported"""
    print("\n" + "="*60)
    print("Testing Critical Package Imports...")
    print("="*60)
    
    critical_packages = {
        'boto3': 'AWS SDK',
        'pandas': 'Data Processing',
        'numpy': 'Numerical Computing',
        'yaml': 'YAML Parser',
        'dotenv': 'Environment Variables',
        'requests': 'HTTP Library',
        'bs4': 'BeautifulSoup (Web Scraping)',
    }
    
    failed_imports = []
    
    for package_name, description in critical_packages.items():
        try:
            importlib.import_module(package_name)
            print(f"✓ {package_name:20} ({description})")
        except ImportError as e:
            failed_imports.append(f"{package_name}: {str(e)}")
            print(f"✗ {package_name:20} ({description}) - FAILED")
    
    if failed_imports:
        print("\n❌ Failed Imports:")
        for fail in failed_imports:
            print(f"   - {fail}")
        assert False, f"Failed to import {len(failed_imports)} critical packages"
    
    print("\n✅ All critical packages imported successfully")


def test_optional_imports():
    """Test optional packages (won't fail if missing)"""
    print("\n" + "="*60)
    print("Testing Optional Package Imports...")
    print("="*60)
    
    optional_packages = {
        'snowflake.connector': 'Snowflake Connector',
        'fastapi': 'FastAPI Framework',
        'sklearn': 'Scikit-learn (ML)',
        'xgboost': 'XGBoost (ML)',
        'pytest': 'Testing Framework',
    }
    
    for package_name, description in optional_packages.items():
        try:
            importlib.import_module(package_name)
            print(f"✓ {package_name:30} ({description})")
        except ImportError:
            print(f"⚠ {package_name:30} ({description}) - Not installed (optional)")
    
    print("\n✅ Optional packages check completed")


def test_project_structure():
    """Verify that project directory structure exists"""
    print("\n" + "="*60)
    print("Testing Project Structure...")
    print("="*60)
    
    required_dirs = [
        "quantum-ingest",
        "quantum-transform",
        "quantum-brain",
        "quantum-api",
        "quantum-insights",
        "infrastructure",
        "tests",
        "notebooks",
        "docs",
        "data",
    ]
    
    missing_dirs = []
    
    for dir_name in required_dirs:
        dir_path = Path(dir_name)
        if dir_path.exists():
            print(f"✓ {dir_name}/")
        else:
            missing_dirs.append(dir_name)
            print(f"✗ {dir_name}/ - MISSING")
    
    if missing_dirs:
        print(f"\n❌ Missing directories: {', '.join(missing_dirs)}")
        assert False, f"Project structure incomplete: {len(missing_dirs)} directories missing"
    
    print("\n✅ Project structure verified")


def test_configuration_files():
    """Verify that configuration files exist"""
    print("\n" + "="*60)
    print("Testing Configuration Files...")
    print("="*60)
    
    required_files = [
        "README.md",
        ".env",
        ".env.template",
        ".gitignore",
        "requirements.txt",
        "quantum-ingest/config/config.yaml",
    ]
    
    missing_files = []
    
    for file_name in required_files:
        file_path = Path(file_name)
        if file_path.exists():
            size = file_path.stat().st_size
            print(f"✓ {file_name:45} ({size:,} bytes)")
        else:
            missing_files.append(file_name)
            print(f"✗ {file_name:45} - MISSING")
    
    if missing_files:
        print(f"\n❌ Missing files: {', '.join(missing_files)}")
        assert False, f"Configuration incomplete: {len(missing_files)} files missing"
    
    print("\n✅ All configuration files present")


def test_environment_variables():
    """Test that environment variables are loaded"""
    print("\n" + "="*60)
    print("Testing Environment Variables...")
    print("="*60)
    
    try:
        from dotenv import load_dotenv
        load_dotenv()
        
        critical_env_vars = [
            'AWS_ACCESS_KEY_ID',
            'AWS_SECRET_ACCESS_KEY',
            'AWS_REGION',
            'PROJECT_NAME',
        ]
        
        missing_vars = []
        
        for var_name in critical_env_vars:
            value = os.getenv(var_name)
            if value:
                # Mask sensitive values
                if 'SECRET' in var_name or 'PASSWORD' in var_name or 'KEY' in var_name:
                    display_value = value[:4] + "*" * (len(value) - 8) + value[-4:] if len(value) > 8 else "****"
                else:
                    display_value = value
                print(f"✓ {var_name:30} = {display_value}")
            else:
                missing_vars.append(var_name)
                print(f"✗ {var_name:30} - NOT SET")
        
        if missing_vars:
            print(f"\n⚠️  Warning: {len(missing_vars)} environment variables not set")
            print("   This is okay for initial setup, but required for AWS operations")
        else:
            print("\n✅ All critical environment variables set")
            
    except Exception as e:
        print(f"⚠️  Could not load .env file: {e}")
        print("   This is okay for initial setup")


def test_aws_credentials():
    """Test AWS credentials (if available)"""
    print("\n" + "="*60)
    print("Testing AWS Credentials...")
    print("="*60)
    
    try:
        import boto3
        from botocore.exceptions import ClientError, NoCredentialsError
        
        try:
            sts = boto3.client('sts')
            identity = sts.get_caller_identity()
            
            print(f"✓ AWS Account ID: {identity['Account']}")
            print(f"✓ AWS User ARN: {identity['Arn']}")
            print("\n✅ AWS credentials are valid and working")
            
        except NoCredentialsError:
            print("⚠️  No AWS credentials found")
            print("   Run: aws configure")
            
        except ClientError as e:
            print(f"⚠️  AWS credentials error: {e}")
            
    except ImportError:
        print("⚠️  boto3 not installed - skipping AWS test")


def test_data_directories():
    """Verify data directories exist"""
    print("\n" + "="*60)
    print("Testing Data Directories...")
    print("="*60)
    
    data_dirs = [
        "data/raw",
        "data/processed",
        "data/external",
    ]
    
    for dir_path in data_dirs:
        path = Path(dir_path)
        if path.exists():
            print(f"✓ {dir_path}/")
        else:
            print(f"⚠️  {dir_path}/ - Creating...")
            path.mkdir(parents=True, exist_ok=True)
            print(f"✓ {dir_path}/ - Created")
    
    print("\n✅ Data directories ready")


def print_summary():
    """Print setup summary"""
    print("\n" + "="*60)
    print("SETUP VERIFICATION SUMMARY")
    print("="*60)
    print("🎯 Project: Quantum Pricing Engine")
    print("👩‍💻 Author: Buthainah Elfakharany")
    print("📁 Location:", os.getcwd())
    print("🐍 Python:", f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")
    print("="*60)


def main():
    """Run all tests"""
    print("\n")
    print("█" * 60)
    print("   QUANTUM PRICING ENGINE - SETUP VERIFICATION")
    print("█" * 60)
    
    try:
        test_python_version()
        test_critical_imports()
        test_optional_imports()
        test_project_structure()
        test_configuration_files()
        test_environment_variables()
        test_aws_credentials()
        test_data_directories()
        
        print_summary()
        
        print("\n" + "🎉" * 30)
        print("   ✅ ALL SETUP TESTS PASSED!")
        print("   🚀 Ready to start development!")
        print("🎉" * 30 + "\n")
        
        return 0
        
    except AssertionError as e:
        print("\n" + "❌" * 30)
        print(f"   ❌ SETUP TEST FAILED: {e}")
        print("   Please fix the issues above and run again")
        print("❌" * 30 + "\n")
        return 1
        
    except Exception as e:
        print("\n" + "❌" * 30)
        print(f"   ❌ UNEXPECTED ERROR: {e}")
        print("❌" * 30 + "\n")
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)