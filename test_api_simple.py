#!/usr/bin/env python3
import requests

api_key = 'sk-or-v19862f87bd4b15fa48f533648075f7718503a18a93829218904b39e3649e25ff0'

print("Testing with Bearer...")
response = requests.post(
    'https://openrouter.ai/api/v1/chat/completions',
    headers={
        'Authorization': f'Bearer {api_key}',
    },
    json={
        'model': 'auto',
        'messages': [{'role': 'user', 'content': 'Hi'}],
    },
    timeout=10
)

print(f'Status: {response.status_code}')
if response.status_code == 200:
    print("✅ SUCCESS with Bearer!")
    print(response.json()['choices'][0]['message']['content'])
else:
    print(f"Error: {response.json()}")
