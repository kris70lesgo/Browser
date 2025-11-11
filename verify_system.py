#!/usr/bin/env python3
"""
🤖 AGENTIC BROWSER - SYSTEM VERIFICATION SCRIPT

This script verifies that all components of the agentic browser system are working:
1. Backend is running
2. API endpoints respond
3. Frontend files exist
4. Configuration is correct
"""

import os
import json
import requests
import sys
from pathlib import Path

# Colors for terminal output
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'

def print_success(msg):
    print(f"{Colors.GREEN}✅ {msg}{Colors.END}")

def print_error(msg):
    print(f"{Colors.RED}❌ {msg}{Colors.END}")

def print_warning(msg):
    print(f"{Colors.YELLOW}⚠️  {msg}{Colors.END}")

def print_info(msg):
    print(f"{Colors.BLUE}ℹ️  {msg}{Colors.END}")

def print_header(msg):
    print(f"\n{Colors.BLUE}{'='*60}{Colors.END}")
    print(f"{Colors.BLUE}{msg}{Colors.END}")
    print(f"{Colors.BLUE}{'='*60}{Colors.END}\n")

def check_file_exists(filepath, description):
    """Check if a file exists"""
    if os.path.exists(filepath):
        size = os.path.getsize(filepath)
        print_success(f"{description} - {size} bytes")
        return True
    else:
        print_error(f"{description} - NOT FOUND")
        return False

def check_backend_api(endpoint, method='GET', data=None):
    """Check if backend API endpoint responds"""
    try:
        url = f'http://localhost:5000{endpoint}'
        if method == 'GET':
            response = requests.get(url, timeout=2)
        else:
            response = requests.post(url, json=data, timeout=2)
        
        if response.status_code == 200:
            print_success(f"API {endpoint} - Status {response.status_code}")
            return True
        else:
            print_warning(f"API {endpoint} - Status {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print_error(f"API {endpoint} - Backend not running on port 5000")
        return False
    except Exception as e:
        print_error(f"API {endpoint} - {str(e)}")
        return False

def check_backend_running():
    """Check if backend is running"""
    try:
        response = requests.get('http://localhost:5000/health', timeout=2)
        if response.status_code == 200:
            print_success("Backend running on http://localhost:5000")
            return True
    except:
        pass
    
    try:
        response = requests.get('http://localhost:5000/api/security-info', timeout=2)
        if response.status_code == 200:
            print_success("Backend running on http://localhost:5000 (via security-info)")
            return True
    except:
        pass
    
    print_error("Backend NOT running - Start with: python start_unified_browser.py")
    return False

def check_domain_whitelist():
    """Check if strip.com is whitelisted"""
    try:
        response = requests.get('http://localhost:5000/api/security-info', timeout=2)
        data = response.json()
        
        if 'allowed_domains' in data:
            domains = data['allowed_domains']
            if 'strip.com' in domains:
                print_success(f"strip.com whitelisted (total: {len(domains)} domains)")
                return True
            else:
                print_warning(f"strip.com NOT in whitelist (total: {len(domains)} domains)")
                print(f"   Whitelisted: {sorted(domains)[:5]}... (showing first 5)")
                return False
        else:
            print_warning("Could not read whitelist from security-info")
            return False
    except Exception as e:
        print_error(f"Could not check whitelist - {str(e)}")
        return False

def check_file_content(filepath, search_string, description):
    """Check if file contains specific string"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            if search_string in content:
                print_success(f"{description}")
                return True
            else:
                print_error(f"{description} - NOT FOUND in file")
                return False
    except Exception as e:
        print_error(f"{description} - Could not read file: {str(e)}")
        return False

def main():
    print_header("🤖 AGENTIC BROWSER - SYSTEM VERIFICATION")
    
    # Get base path
    base_path = Path(__file__).parent
    
    # Track results
    all_checks = []
    
    # ========== FRONTEND FILES ==========
    print_header("1️⃣  FRONTEND FILES")
    
    checks = [
        check_file_exists(
            os.path.join(base_path, 'electron/components/ai-agent.js'),
            "AI Agent class"
        ),
        check_file_exists(
            os.path.join(base_path, 'electron/renderer/ai-chat.html'),
            "AI Chat UI"
        ),
        check_file_exists(
            os.path.join(base_path, 'electron/components/hamburger-menu.js'),
            "Hamburger Menu"
        ),
        check_file_exists(
            os.path.join(base_path, 'electron/renderer/index.html'),
            "Main Renderer"
        ),
    ]
    all_checks.extend(checks)
    
    # ========== AI AGENT INTEGRATION ==========
    print_header("2️⃣  AI AGENT INTEGRATION")
    
    checks = [
        check_file_content(
            os.path.join(base_path, 'electron/renderer/index.html'),
            'ai-agent.js',
            "AI Agent loaded in index.html"
        ),
        check_file_content(
            os.path.join(base_path, 'electron/renderer/index.html'),
            'hamburger-menu.js',
            "Hamburger Menu loaded in index.html"
        ),
    ]
    all_checks.extend(checks)
    
    # ========== BACKEND FILES ==========
    print_header("3️⃣  BACKEND FILES")
    
    checks = [
        check_file_exists(
            os.path.join(base_path, 'backend/server.py'),
            "Backend server"
        ),
    ]
    all_checks.extend(checks)
    
    # ========== BACKEND CONFIGURATION ==========
    print_header("4️⃣  BACKEND CONFIGURATION")
    
    checks = [
        check_file_content(
            os.path.join(base_path, 'backend/server.py'),
            "strip.com",
            "strip.com in ALLOWED_DOMAINS"
        ),
        check_file_content(
            os.path.join(base_path, 'backend/server.py'),
            "open strip website",
            "Natural language examples in system prompt"
        ),
        check_file_content(
            os.path.join(base_path, 'backend/server.py'),
            'ACTION: navigate',
            "ACTION format in system prompt"
        ),
    ]
    all_checks.extend(checks)
    
    # ========== BACKEND API ==========
    print_header("5️⃣  BACKEND API")
    
    backend_running = check_backend_running()
    all_checks.append(backend_running)
    
    if backend_running:
        checks = [
            check_backend_api('/api/security-info'),
            check_domain_whitelist(),
            check_backend_api(
                '/api/ai-chat-with-actions',
                method='POST',
                data={
                    'message': 'test',
                    'page_content': 'test'
                }
            ),
        ]
        all_checks.extend(checks)
    else:
        print_warning("Skipping API tests - backend not running")
    
    # ========== DOCUMENTATION ==========
    print_header("6️⃣  DOCUMENTATION")
    
    checks = [
        check_file_exists(
            os.path.join(base_path, 'AGENTIC_QUICK_START.md'),
            "Quick start guide"
        ),
        check_file_exists(
            os.path.join(base_path, 'SYSTEM_STATUS.md'),
            "System status documentation"
        ),
        check_file_exists(
            os.path.join(base_path, 'AI_BROWSER_CONTROL_FEATURE.md'),
            "AI feature documentation"
        ),
    ]
    all_checks.extend(checks)
    
    # ========== SUMMARY ==========
    print_header("📊 VERIFICATION SUMMARY")
    
    passed = sum(1 for c in all_checks if c)
    total = len(all_checks)
    
    print(f"Results: {passed}/{total} checks passed\n")
    
    if passed == total:
        print_success("🎉 ALL SYSTEMS GO!")
        print(f"\n{Colors.GREEN}Your agentic browser is ready to use!{Colors.END}")
        print(f"\nNext steps:")
        print(f"1. Run: python start_unified_browser.py")
        print(f"2. Click 🤖 AI Chat button")
        print(f"3. Type: open strip website")
        print(f"4. Watch it execute! ✨\n")
        return 0
    else:
        print_warning(f"{total - passed} checks failed")
        print(f"\n{Colors.YELLOW}Please fix the issues above and run again.{Colors.END}\n")
        
        if not backend_running:
            print(f"{Colors.YELLOW}CRITICAL: Backend not running!{Colors.END}")
            print(f"Start it with: python start_unified_browser.py\n")
        
        return 1

if __name__ == '__main__':
    sys.exit(main())
