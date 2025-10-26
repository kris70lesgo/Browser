#!/usr/bin/env python3
"""
Complete API Test - Comprehensive verification
"""

import os
import sys
import requests
import json
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

print("=" * 70)
print("🧪 COMPREHENSIVE API TEST")
print("=" * 70)
print()

# Test 1: Check API key
print("1️⃣  Checking API Key...")
api_key = os.environ.get('OPENROUTER_API_KEY')
if api_key:
    masked_key = api_key[:10] + '*' * (len(api_key) - 20) + api_key[-10:]
    print(f"   ✅ API Key loaded: {masked_key}")
    print(f"   Length: {len(api_key)} characters")
else:
    print("   ❌ API Key NOT found in environment")
    print("   Make sure .env file exists and contains OPENROUTER_API_KEY")
    sys.exit(1)

print()

# Test 2: Check backend health
print("2️⃣  Checking Backend Health...")
try:
    response = requests.get("http://localhost:5000/api/health", timeout=5)
    if response.status_code == 200:
        print(f"   ✅ Backend is running")
        print(f"   Response: {response.json()}")
    else:
        print(f"   ❌ Backend returned status {response.status_code}")
except requests.exceptions.ConnectionError:
    print("   ❌ Cannot connect to backend at localhost:5000")
    print("   Make sure Flask backend is running!")
    print()
    print("   To start backend, run in another terminal:")
    print("   python start_unified_browser.py")
    sys.exit(1)

print()

# Test 3: Test AI Chat API
print("3️⃣  Testing AI Chat API...")
print()

test_request = {
    "message": "Summarize this content in 2 bullet points",
    "pageContent": "Python is a high-level, interpreted programming language known for its simplicity and readability. It supports multiple programming paradigms and has a comprehensive standard library. Python is widely used in web development, data science, artificial intelligence, and automation.",
    "hasScreenshot": False
}

print(f"   📤 Sending request:")
print(f"      Message: {test_request['message']}")
print(f"      Content length: {len(test_request['pageContent'])} characters")
print()

try:
    response = requests.post(
        "http://localhost:5000/api/ai-chat",
        json=test_request,
        timeout=30,
        headers={"Content-Type": "application/json"}
    )
    
    print(f"   📥 Response Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"   ✅ Success!")
        print()
        print(f"   Response from AI:")
        print(f"   " + "-" * 65)
        if isinstance(data, dict) and 'response' in data:
            # Pretty print the response
            response_text = data['response']
            # Split into lines and indent
            for line in response_text.split('\n'):
                print(f"   {line}")
        else:
            print(f"   {data}")
        print(f"   " + "-" * 65)
    else:
        print(f"   ❌ Error: {response.status_code}")
        try:
            print(f"   Response: {response.json()}")
        except:
            print(f"   Response: {response.text}")
        
except requests.exceptions.Timeout:
    print(f"   ❌ Request timed out (> 30 seconds)")
    print(f"   This usually means the API is taking too long")
except requests.exceptions.ConnectionError as e:
    print(f"   ❌ Connection error: {e}")
except Exception as e:
    print(f"   ❌ Error: {e}")
    import traceback
    traceback.print_exc()

print()
print("=" * 70)
print("✅ TEST COMPLETE")
print("=" * 70)
