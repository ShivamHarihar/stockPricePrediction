#!/usr/bin/env python3
"""
Deployment Test Script
Tests the application components before deployment
"""

import os
import sys
import importlib
import traceback
from pathlib import Path

def test_imports():
    """Test if all required modules can be imported"""
    print("🧪 Testing imports...")
    
    required_modules = [
        'flask',
        'tensorflow',
        'pandas',
        'numpy',
        'yfinance',
        'ta',
        'sklearn',
        'plotly',
        'streamlit'
    ]
    
    failed_imports = []
    
    for module in required_modules:
        try:
            importlib.import_module(module)
            print(f"  ✅ {module}")
        except ImportError as e:
            print(f"  ❌ {module}: {e}")
            failed_imports.append(module)
    
    if failed_imports:
        print(f"\n❌ Failed to import: {', '.join(failed_imports)}")
        print("Please install missing dependencies:")
        print("pip install -r requirements.txt")
        return False
    
    print("✅ All imports successful")
    return True

def test_utils_modules():
    """Test if utility modules can be imported"""
    print("\n🧪 Testing utility modules...")
    
    utils_dir = Path('utils')
    if not utils_dir.exists():
        print("❌ utils directory not found")
        return False
    
    # Add utils to path
    sys.path.insert(0, str(utils_dir))
    
    utility_modules = [
        'data_fetcher',
        'feature_engineering', 
        'model_builder'
    ]
    
    failed_modules = []
    
    for module in utility_modules:
        try:
            importlib.import_module(module)
            print(f"  ✅ {module}")
        except ImportError as e:
            print(f"  ❌ {module}: {e}")
            failed_modules.append(module)
        except Exception as e:
            print(f"  ⚠️  {module}: {e}")
    
    if failed_modules:
        print(f"\n❌ Failed to import utility modules: {', '.join(failed_modules)}")
        return False
    
    print("✅ All utility modules imported successfully")
    return True

def test_flask_app():
    """Test if Flask app can be created"""
    print("\n🧪 Testing Flask app...")
    
    try:
        # Import Flask app
        from app import app
        
        # Test app creation
        with app.test_client() as client:
            # Test health endpoint
            response = client.get('/api/health')
            if response.status_code == 200:
                print("  ✅ Flask app created successfully")
                print("  ✅ Health endpoint working")
                return True
            else:
                print(f"  ❌ Health endpoint returned status {response.status_code}")
                return False
                
    except Exception as e:
        print(f"  ❌ Flask app test failed: {e}")
        traceback.print_exc()
        return False

def test_streamlit_app():
    """Test if Streamlit app can be imported"""
    print("\n🧪 Testing Streamlit app...")
    
    try:
        # Try to import streamlit app
        import streamlit_app
        print("  ✅ Streamlit app imported successfully")
        return True
        
    except Exception as e:
        print(f"  ❌ Streamlit app test failed: {e}")
        traceback.print_exc()
        return False

def test_file_structure():
    """Test if all required files exist"""
    print("\n🧪 Testing file structure...")
    
    required_files = [
        'app.py',
        'train_model.py',
        'streamlit_app.py',
        'requirements.txt',
        'Procfile',
        'runtime.txt',
        'render.yaml'
    ]
    
    missing_files = []
    
    for file in required_files:
        if os.path.exists(file):
            print(f"  ✅ {file}")
        else:
            print(f"  ❌ {file}")
            missing_files.append(file)
    
    if missing_files:
        print(f"\n❌ Missing files: {', '.join(missing_files)}")
        return False
    
    print("✅ All required files present")
    return True

def test_directories():
    """Test if required directories exist or can be created"""
    print("\n🧪 Testing directories...")
    
    required_dirs = [
        'data',
        'models', 
        'logs',
        'templates',
        'static/css',
        'static/js',
        'utils'
    ]
    
    for dir_path in required_dirs:
        if os.path.exists(dir_path):
            print(f"  ✅ {dir_path}")
        else:
            try:
                os.makedirs(dir_path, exist_ok=True)
                print(f"  ✅ {dir_path} (created)")
            except Exception as e:
                print(f"  ❌ {dir_path}: {e}")
                return False
    
    print("✅ All directories ready")
    return True

def test_environment():
    """Test environment setup"""
    print("\n🧪 Testing environment...")
    
    # Check Python version
    python_version = sys.version_info
    if python_version >= (3, 8):
        print(f"  ✅ Python version: {python_version.major}.{python_version.minor}.{python_version.micro}")
    else:
        print(f"  ❌ Python version too old: {python_version.major}.{python_version.minor}.{python_version.micro}")
        print("  Required: Python 3.8+")
        return False
    
    # Check if we're in the right directory
    if os.path.exists('app.py') and os.path.exists('requirements.txt'):
        print("  ✅ In correct project directory")
    else:
        print("  ❌ Not in project directory")
        return False
    
    print("✅ Environment ready")
    return True

def main():
    """Run all deployment tests"""
    print("🚀 Stock Price Prediction System - Deployment Test")
    print("="*60)
    
    tests = [
        test_environment,
        test_file_structure,
        test_directories,
        test_imports,
        test_utils_modules,
        test_flask_app,
        test_streamlit_app
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
            else:
                print(f"\n❌ Test failed: {test.__name__}")
        except Exception as e:
            print(f"\n❌ Test error in {test.__name__}: {e}")
            traceback.print_exc()
    
    print("\n" + "="*60)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Ready for deployment.")
        print("\n📝 Next steps:")
        print("1. Run: python deploy_render.py")
        print("2. Follow deployment instructions")
        print("3. Deploy to Render!")
        return True
    else:
        print("❌ Some tests failed. Please fix issues before deploying.")
        print("\n🔧 Common fixes:")
        print("- Install dependencies: pip install -r requirements.txt")
        print("- Check file structure")
        print("- Verify Python version (3.8+)")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)







