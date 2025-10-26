#!/usr/bin/env python3
"""
Quick setup validation script for Unified Browser AI
Checks for required dependencies and environment variables
"""

import subprocess
import sys
import os
from pathlib import Path

def check_command_exists(cmd):
    """Check if a command exists in system PATH"""
    try:
        subprocess.run(['where' if sys.platform == 'win32' else 'which', cmd], 
                      capture_output=True, check=True)
        return True
    except subprocess.CalledProcessError:
        return False

def check_file_exists(path):
    """Check if a file exists"""
    return Path(path).exists()

def check_env_variable(var_name):
    """Check if environment variable is set"""
    return os.environ.get(var_name) is not None

def main():
    print("=" * 60)
    print("🔍 Unified Browser Setup Validation")
    print("=" * 60)
    print()

    checks_passed = 0
    checks_total = 0

    # Check 1: Python
    print("1️⃣  Checking Python...")
    checks_total += 1
    if check_command_exists('python'):
        try:
            result = subprocess.run(['python', '--version'], capture_output=True, text=True)
            version = result.stdout.strip()
            print(f"   ✅ {version}")
            checks_passed += 1
        except:
            print("   ❌ Python found but version check failed")
    else:
        print("   ❌ Python not found. Install from https://python.org")

    # Check 2: Node.js
    print("2️⃣  Checking Node.js...")
    checks_total += 1
    if check_command_exists('node'):
        try:
            result = subprocess.run(['node', '--version'], capture_output=True, text=True)
            version = result.stdout.strip()
            print(f"   ✅ {version}")
            checks_passed += 1
        except:
            print("   ❌ Node.js found but version check failed")
    else:
        print("   ❌ Node.js not found. Install from https://nodejs.org")

    # Check 3: Backend requirements
    print("3️⃣  Checking Python backend requirements...")
    checks_total += 1
    backend_req_file = Path('backend/requirements.txt')
    if backend_req_file.exists():
        print("   ✅ requirements.txt found")
        checks_passed += 1
    else:
        print("   ❌ backend/requirements.txt not found")

    # Check 4: Flask installed
    print("4️⃣  Checking Flask installation...")
    checks_total += 1
    try:
        import flask
        print(f"   ✅ Flask {flask.__version__}")
        checks_passed += 1
    except ImportError:
        print("   ❌ Flask not installed. Run: pip install flask")

    # Check 5: Flask-CORS installed
    print("5️⃣  Checking Flask-CORS installation...")
    checks_total += 1
    try:
        import flask_cors
        print("   ✅ Flask-CORS installed")
        checks_passed += 1
    except ImportError:
        print("   ❌ Flask-CORS not installed. Run: pip install flask-cors")

    # Check 6: Requests library
    print("6️⃣  Checking Requests library...")
    checks_total += 1
    try:
        import requests
        print(f"   ✅ Requests {requests.__version__}")
        checks_passed += 1
    except ImportError:
        print("   ❌ Requests not installed. Run: pip install requests")

    # Check 7: OpenRouter API Key
    print("7️⃣  Checking OpenRouter API Key...")
    checks_total += 1
    if check_env_variable('OPENROUTER_API_KEY'):
        api_key = os.environ.get('OPENROUTER_API_KEY')
        masked_key = api_key[:10] + '*' * (len(api_key) - 10)
        print(f"   ✅ API Key set: {masked_key}")
        checks_passed += 1
    else:
        print("   ⚠️  OPENROUTER_API_KEY not set (AI features won't work)")
        print("      Set it: setx OPENROUTER_API_KEY 'your-key-here'")
        print("      Get a free key at: https://openrouter.ai")

    # Check 8: package.json
    print("8️⃣  Checking Node.js package.json...")
    checks_total += 1
    if check_file_exists('package.json'):
        print("   ✅ package.json found")
        checks_passed += 1
    else:
        print("   ❌ package.json not found")

    # Check 9: node_modules
    print("9️⃣  Checking node_modules...")
    checks_total += 1
    if check_file_exists('node_modules'):
        print("   ✅ node_modules installed")
        checks_passed += 1
    else:
        print("   ⚠️  node_modules not found. Run: npm install")

    # Check 10: Backend server file
    print("🔟 Checking backend server...")
    checks_total += 1
    if check_file_exists('backend/server.py'):
        print("   ✅ backend/server.py found")
        checks_passed += 1
    else:
        print("   ❌ backend/server.py not found")

    # Check 11: AI Chat HTML
    print("1️⃣1️⃣  Checking AI Chat UI...")
    checks_total += 1
    if check_file_exists('electron/renderer/ai-chat.html'):
        print("   ✅ ai-chat.html found")
        checks_passed += 1
    else:
        print("   ❌ ai-chat.html not found")

    print()
    print("=" * 60)
    print(f"📊 Results: {checks_passed}/{checks_total} checks passed")
    print("=" * 60)
    print()

    if checks_passed == checks_total:
        print("✨ All checks passed! Ready to run the browser.")
        print()
        print("Start the browser with:")
        print("   python start_unified_browser.py")
        return 0
    else:
        missing = checks_total - checks_passed
        print(f"⚠️  {missing} check(s) need attention.")
        print()
        print("Quick fix:")
        print("   1. pip install -r backend/requirements.txt")
        print("   2. npm install")
        print("   3. Set OPENROUTER_API_KEY environment variable")
        return 1

if __name__ == '__main__':
    sys.exit(main())
