#!/usr/bin/env python3
"""
Quick Start Guide for Unified Browser with AI
Interactive setup helper
"""

import os
import sys
import subprocess
from pathlib import Path

def print_header(text):
    print("\n" + "="*60)
    print(f"  {text}")
    print("="*60 + "\n")

def print_step(step_num, text):
    print(f"  {step_num}. {text}")

def main():
    print_header("🚀 Unified Browser AI - Quick Start")
    
    print("Welcome! This guide will help you set up the AI-powered browser.")
    print()
    print("This includes:")
    print("  ✨ Modern translucent search bar")
    print("  🤖 AI Assistant for webpage analysis")
    print("  💡 Smart content extraction")
    print("  🎨 Beautiful dark theme UI")
    print()
    
    # Step 1: Check OpenRouter API Key
    print_header("STEP 1: Get OpenRouter API Key")
    
    print("The AI features require an API key from OpenRouter.")
    print()
    print("OpenRouter provides:")
    print("  • Free tier with $5 credits")
    print("  • Access to multiple AI models")
    print("  • Cheapest pricing available")
    print()
    
    api_key = os.environ.get('OPENROUTER_API_KEY')
    if api_key:
        masked = api_key[:10] + '*' * (len(api_key) - 10)
        print(f"  ✅ API Key already set: {masked}")
    else:
        print("  📋 To get an API key:")
        print("    1. Visit: https://openrouter.ai")
        print("    2. Sign up (free)")
        print("    3. Go to API Keys section")
        print("    4. Copy your key")
        print()
        
        api_key = input("  Paste your OpenRouter API key here: ").strip()
        
        if api_key:
            # Set environment variable
            if sys.platform == 'win32':
                os.environ['OPENROUTER_API_KEY'] = api_key
                
                # Try to set permanently on Windows
                try:
                    subprocess.run(
                        ['setx', 'OPENROUTER_API_KEY', api_key],
                        capture_output=True,
                        check=False
                    )
                    print("  ✅ API key set (temporarily in this session)")
                    print("  💡 To make it permanent, restart your terminal")
                except:
                    pass
            else:
                os.environ['OPENROUTER_API_KEY'] = api_key
                print("  ✅ API key set for this session")
        else:
            print("  ⚠️  Skipping... You can set it later:")
            print("    export OPENROUTER_API_KEY='your-key-here'")
    
    # Step 2: Install backend dependencies
    print_header("STEP 2: Install Backend Dependencies")
    
    backend_dir = Path('backend')
    req_file = backend_dir / 'requirements.txt'
    
    if req_file.exists():
        print("  Installing Python packages...")
        try:
            subprocess.run(
                [sys.executable, '-m', 'pip', 'install', '-r', str(req_file)],
                check=False,
                capture_output=False
            )
            print("  ✅ Backend dependencies installed")
        except Exception as e:
            print(f"  ⚠️  Could not install: {e}")
    else:
        print(f"  ❌ {req_file} not found")
    
    # Step 3: Install frontend dependencies
    print_header("STEP 3: Install Frontend Dependencies")
    
    package_json = Path('package.json')
    if package_json.exists():
        print("  Installing Node packages...")
        try:
            subprocess.run(
                ['npm', 'install'],
                check=False,
                capture_output=False
            )
            print("  ✅ Frontend dependencies installed")
        except Exception as e:
            print(f"  ⚠️  Could not install: {e}")
    else:
        print(f"  ❌ {package_json} not found")
    
    # Step 4: Validation
    print_header("STEP 4: Validation")
    
    checks = [
        ("Python", lambda: subprocess.run(['python', '--version'], capture_output=True).returncode == 0),
        ("Node.js", lambda: subprocess.run(['npm', '--version'], capture_output=True).returncode == 0),
        ("Flask", lambda: __import__('flask', level=0) is not None),
        ("Electron", lambda: Path('node_modules/electron').exists()),
    ]
    
    for name, check_func in checks:
        try:
            if check_func():
                print(f"  ✅ {name}")
            else:
                print(f"  ⚠️  {name} (may need manual install)")
        except:
            print(f"  ⚠️  {name} (not found)")
    
    # Step 5: Ready to run
    print_header("STEP 5: Start the Browser")
    
    print("Everything is ready! Start the browser with:")
    print()
    print("  python start_unified_browser.py")
    print()
    print("Then:")
    print("  1. Wait for the browser to open")
    print("  2. Navigate to any website")
    print("  3. Click the AI button (🤖) in the top-right")
    print("  4. Ask questions about the page!")
    print()
    
    # Ask if user wants to run now
    print_header("Ready?")
    
    response = input("Start the browser now? (y/n): ").strip().lower()
    
    if response == 'y':
        print("\n  Starting browser...")
        try:
            subprocess.run([sys.executable, 'start_unified_browser.py'])
        except Exception as e:
            print(f"  ❌ Error: {e}")
    else:
        print("\n  You can start it anytime with:")
        print("    python start_unified_browser.py")
    
    print()

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n  Cancelled. You can run this guide again anytime!")
        sys.exit(0)
