#!/usr/bin/env python3
"""
Dependency Verification Script
Checks if all required dependencies are installed and working
"""

import sys

def check_dependencies():
    """Check all required dependencies"""
    print("🔍 Verifying Cart Recovery Agent Dependencies...\n")
    
    dependencies = {
        'pandas': 'Data processing',
        'requests': 'HTTP requests',
        'dotenv': 'Environment variables',
    }
    
    all_ok = True
    
    for package, description in dependencies.items():
        try:
            if package == 'dotenv':
                import dotenv
                version = getattr(dotenv, '__version__', 'installed')
            else:
                module = __import__(package)
                version = getattr(module, '__version__', 'unknown')
            
            print(f"✅ {package:15} v{version:10} - {description}")
        except ImportError as e:
            print(f"❌ {package:15} MISSING    - {description}")
            all_ok = False
        except Exception as e:
            print(f"⚠️  {package:15} ERROR      - {description} ({str(e)})")
            all_ok = False
    
    # Check standard library modules
    print("\n📚 Checking Standard Library Modules...")
    stdlib_modules = [
        'asyncio', 'argparse', 'json', 're', 'datetime', 
        'urllib', 'pathlib', 'os', 'sys', 'smtplib', 'ssl', 'email'
    ]
    
    for module in stdlib_modules:
        try:
            __import__(module)
            print(f"✅ {module}")
        except ImportError:
            print(f"❌ {module} - MISSING (should be in standard library)")
            all_ok = False
    
    print("\n" + "="*60)
    if all_ok:
        print("🎉 All dependencies are installed and working!")
        print("✅ Your environment is ready to run the Cart Recovery Agent")
        return 0
    else:
        print("⚠️  Some dependencies are missing!")
        print("Run: pip install -r requirements.txt")
        return 1

if __name__ == "__main__":
    sys.exit(check_dependencies())
