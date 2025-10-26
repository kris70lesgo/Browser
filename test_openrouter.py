#!/usr/bin/env python3
"""
Test script to verify API key loading and OpenRouter API connectivity
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv
import requests

print("🔍 Testing API Key Loading and OpenRouter Connectivity\n")

# Load .env file
env_file = Path(".env")
if env_file.exists():
    print(f"✅ Found .env file")
    load_dotenv()
else:
    print(f"❌ .env file not found")

# Check API key
api_key = os.environ.get('OPENROUTER_API_KEY')
if api_key:
    masked_key = api_key[:10] + '*' * (len(api_key) - 10)
    print(f"✅ API Key loaded: {masked_key}\n")
else:
    print(f"❌ API Key not found in environment\n")
    sys.exit(1)

# Test OpenRouter connectivity
print("Testing OpenRouter API connectivity...\n")

try:
    response = requests.post(
        'https://openrouter.ai/api/v1/chat/completions',
        headers={
            'Authorization': f'{api_key}',
            'HTTP-Referer': 'http://localhost:5000',
            'X-Title': 'Unified Browser AI Assistant'
        },
        json={
            'model': 'auto',
            'messages': [
                {'role': 'user', 'content': 'Say "Hello from OpenRouter!" in exactly one word responses only.'}
            ],
            'temperature': 0.7,
            'max_tokens': 100
        },
        timeout=10
    )
    
    print(f"Response Status: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ OpenRouter API is working!\n")
        print(f"Response:")
        print(f"  Model used: {result.get('model', 'Unknown')}")
        print(f"  Message: {result['choices'][0]['message']['content']}")
        print(f"  Tokens used: {result.get('usage', {})}")
        sys.exit(0)
    else:
        print(f"❌ API Error: {response.status_code}")
        print(f"Response: {response.text}")
        sys.exit(1)
        
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
