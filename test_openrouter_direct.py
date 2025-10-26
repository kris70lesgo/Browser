#!/usr/bin/env python3
"""
Direct OpenRouter API Test - Verify API key works
"""

import os
import json
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

api_key = os.environ.get('OPENROUTER_API_KEY')

if not api_key:
    print("❌ No API key found!")
    exit(1)

print(f"Testing with API key: {api_key[:20]}...")
print()

# Test 1: Direct simple request
print("Test 1: Simple direct request to OpenRouter")
print("-" * 60)

response = requests.post(
    url="https://openrouter.ai/api/v1/chat/completions",
    headers={
        "Authorization": f"Bearer {api_key}",
        "HTTP-Referer": "http://localhost:5000",
        "X-Title": "Test",
    },
    data=json.dumps({
        "model": "auto",
        "messages": [
            {
                "role": "user",
                "content": "Say 'Hello' only."
            }
        ]
    })
)

print(f"Status Code: {response.status_code}")
print(f"Response:")
print(json.dumps(response.json(), indent=2))
print()

# Test 2: Check API key validity
print("Test 2: Get API key info")
print("-" * 60)

response = requests.get(
    url="https://openrouter.ai/api/v1/auth/key",
    headers={
        "Authorization": f"Bearer {api_key}",
    }
)

print(f"Status Code: {response.status_code}")
print(f"Response:")
print(json.dumps(response.json(), indent=2))
