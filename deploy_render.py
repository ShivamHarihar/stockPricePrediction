#!/usr/bin/env python3
"""
Render Deployment Helper Script
This script helps prepare the project for Render deployment
"""

import os
import sys
import subprocess
import json
from pathlib import Path

def check_requirements():
    """Check if all required files exist"""
    required_files = [
        'requirements.txt',
        'app.py',
        'train_model.py',
        'streamlit_app.py',
        'Procfile',
        'runtime.txt'
    ]
    
    missing_files = []
    for file in required_files:
        if not os.path.exists(file):
            missing_files.append(file)
    
    if missing_files:
        print(f"❌ Missing required files: {', '.join(missing_files)}")
        return False
    
    print("✅ All required files present")
    return True

def check_git_status():
    """Check git status and provide deployment instructions"""
    try:
        # Check if we're in a git repository
        result = subprocess.run(['git', 'status', '--porcelain'], 
                              capture_output=True, text=True)
        
        if result.returncode != 0:
            print("❌ Not in a git repository")
            print("Please initialize git and commit your files:")
            print("  git init")
            print("  git add .")
            print("  git commit -m 'Initial commit'")
            return False
        
        # Check for uncommitted changes
        if result.stdout.strip():
            print("⚠️  You have uncommitted changes:")
            print(result.stdout)
            print("Please commit your changes before deploying:")
            print("  git add .")
            print("  git commit -m 'Prepare for deployment'")
            return False
        
        print("✅ Git repository is clean")
        return True
        
    except FileNotFoundError:
        print("❌ Git not found. Please install git first.")
        return False

def create_render_config():
    """Create render.yaml configuration"""
    config = {
        'services': [
            {
                'type': 'web',
                'name': 'stock-predictor-api',
                'env': 'python',
                'plan': 'free',
                'buildCommand': 'pip install -r requirements.txt && python train_model.py --symbol AAPL --period 2y',
                'startCommand': 'gunicorn --bind 0.0.0.0:$PORT app:app',
                'envVars': [
                    {'key': 'FLASK_ENV', 'value': 'production'},
                    {'key': 'SECRET_KEY', 'generateValue': True},
                    {'key': 'PORT', 'value': '10000'},
                    {'key': 'PYTHON_VERSION', 'value': '3.10.0'},
                    {'key': 'MODEL_PATH', 'value': 'models/lstm_model.h5'},
                    {'key': 'SCALER_PATH', 'value': 'models/scaler.pkl'},
                    {'key': 'FEATURE_SCALER_PATH', 'value': 'models/feature_scaler.pkl'},
                    {'key': 'LOG_LEVEL', 'value': 'INFO'}
                ]
            }
        ]
    }
    
    with open('render.yaml', 'w') as f:
        import yaml
        yaml.dump(config, f, default_flow_style=False)
    
    print("✅ Created render.yaml configuration")

def show_deployment_instructions():
    """Show step-by-step deployment instructions"""
    print("\n" + "="*60)
    print("🚀 RENDER DEPLOYMENT INSTRUCTIONS")
    print("="*60)
    
    print("\n1. 📤 Push to GitHub:")
    print("   git remote add origin <your-github-repo-url>")
    print("   git push -u origin main")
    
    print("\n2. 🌐 Go to Render:")
    print("   https://render.com")
    print("   Sign up/Login with GitHub")
    
    print("\n3. 🔧 Create Web Service:")
    print("   - Click 'New +' → 'Web Service'")
    print("   - Connect your GitHub repository")
    print("   - Select this repository")
    
    print("\n4. ⚙️  Configure Service:")
    print("   - Name: stock-predictor-api")
    print("   - Environment: Python 3")
    print("   - Build Command: pip install -r requirements.txt && python train_model.py --symbol AAPL --period 2y")
    print("   - Start Command: gunicorn --bind 0.0.0.0:$PORT app:app")
    
    print("\n5. 🔑 Environment Variables:")
    print("   - FLASK_ENV: production")
    print("   - SECRET_KEY: (generate random string)")
    print("   - PORT: 10000")
    print("   - MODEL_PATH: models/lstm_model.h5")
    print("   - SCALER_PATH: models/scaler.pkl")
    print("   - FEATURE_SCALER_PATH: models/feature_scaler.pkl")
    print("   - LOG_LEVEL: INFO")
    
    print("\n6. 🚀 Deploy:")
    print("   - Click 'Create Web Service'")
    print("   - Wait for build to complete (10-15 minutes)")
    print("   - Your API will be available at: https://your-app-name.onrender.com")
    
    print("\n7. 🧪 Test Your Deployment:")
    print("   curl https://your-app-name.onrender.com/api/health")
    
    print("\n" + "="*60)
    print("📚 For detailed instructions, see RENDER_DEPLOYMENT.md")
    print("="*60)

def main():
    """Main deployment preparation function"""
    print("🚀 Preparing Stock Price Prediction System for Render Deployment")
    print("="*70)
    
    # Check requirements
    if not check_requirements():
        sys.exit(1)
    
    # Check git status
    if not check_git_status():
        print("\n⚠️  Please fix git issues before deploying")
        sys.exit(1)
    
    # Create render configuration
    try:
        create_render_config()
    except ImportError:
        print("⚠️  PyYAML not installed. Creating basic render.yaml...")
        # Create basic render.yaml without yaml library
        with open('render.yaml', 'w') as f:
            f.write("""services:
  - type: web
    name: stock-predictor-api
    env: python
    plan: free
    buildCommand: pip install -r requirements.txt && python train_model.py --symbol AAPL --period 2y
    startCommand: gunicorn --bind 0.0.0.0:$PORT app:app
    envVars:
      - key: FLASK_ENV
        value: production
      - key: SECRET_KEY
        generateValue: true
      - key: PORT
        value: 10000
""")
        print("✅ Created basic render.yaml configuration")
    
    # Show deployment instructions
    show_deployment_instructions()
    
    print("\n✅ Deployment preparation complete!")
    print("📝 Next steps:")
    print("   1. Push your code to GitHub")
    print("   2. Follow the deployment instructions above")
    print("   3. Wait for Render to build and deploy your app")

if __name__ == "__main__":
    main()







