from flask import Flask, request, jsonify
from flask_cors import CORS
import asyncio
import threading
import sys
import os
import json
import requests
import base64
from io import BytesIO
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Add the parent directory to the path to import our existing modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from playwright_manager import PlaywrightManager
from browser_features import BrowserFeatures
from browser_customization import BrowserCustomization

app = Flask(__name__)
CORS(app)

class BrowserBackend:
    def __init__(self):
        self.playwright_manager = None
        self.browser_features = None
        self.browser_customization = None
        self.current_page_info = {
            'url': '',
            'title': '',
            'can_go_back': False,
            'can_go_forward': False
        }
        
        # Initialize components in a separate thread
        self.init_thread = threading.Thread(target=self._initialize_async_components)
        self.init_thread.daemon = True
        self.init_thread.start()
    
    def _initialize_async_components(self):
        """Initialize async components in a separate thread"""
        try:
            # Initialize PlaywrightManager
            print("Initializing PlaywrightManager...")
            self.playwright_manager = PlaywrightManager()
            
            # Start the PlaywrightManager (this is synchronous but launches in background thread)
            self.playwright_manager.start(wait_timeout=15.0)
            print("✅ PlaywrightManager started successfully")
            
            # Initialize other components
            self.browser_features = BrowserFeatures(None)
            self.browser_customization = BrowserCustomization(None)
            
            print("✅ Backend components initialized successfully")
        except Exception as e:
            print(f"❌ Error initializing backend: {e}")
            import traceback
            traceback.print_exc()
            # Initialize with None values so we can handle gracefully
            self.playwright_manager = None
            self.browser_features = None
            self.browser_customization = None
    
    def run_async(self, coro):
        """Helper to run async functions from sync context"""
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
        
        return loop.run_until_complete(coro)

# Global backend instance
backend = BrowserBackend()

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'backend_ready': backend.playwright_manager is not None
    })

@app.route('/api/navigate', methods=['POST'])
def navigate():
    """Navigate to a URL"""
    try:
        data = request.get_json()
        url = data.get('url', '')
        
        if not url:
            return jsonify({'success': False, 'error': 'URL is required'})
        
        if not backend.playwright_manager:
            return jsonify({'success': False, 'error': 'Backend not ready'})
        
        # Navigate using playwright manager (synchronous call, handles async internally)
        backend.playwright_manager.navigate(url)
        
        # Get screenshot after navigation
        screenshot = backend.playwright_manager.get_page_screenshot()
        
        # Get current URL and title
        current_url = backend.playwright_manager.get_current_url()
        title = backend.playwright_manager.get_title()
        
        # Update current page info
        backend.current_page_info = {
            'url': current_url,
            'title': title,
            'can_go_back': True,
            'can_go_forward': False
        }
        
        return jsonify({
            'success': True,
            'url': current_url,
            'title': title,
            'screenshot': screenshot
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/back', methods=['POST'])
def go_back():
    """Go back in browser history"""
    try:
        if not backend.playwright_manager:
            return jsonify({'success': False, 'error': 'Backend not ready'})
        
        backend.playwright_manager.go_back()
        screenshot = backend.playwright_manager.get_page_screenshot()
        current_url = backend.playwright_manager.get_current_url()
        title = backend.playwright_manager.get_title()
        
        return jsonify({
            'success': True,
            'url': current_url,
            'title': title,
            'screenshot': screenshot
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/forward', methods=['POST'])
def go_forward():
    """Go forward in browser history"""
    try:
        if not backend.playwright_manager:
            return jsonify({'success': False, 'error': 'Backend not ready'})
        
        backend.playwright_manager.go_forward()
        screenshot = backend.playwright_manager.get_page_screenshot()
        current_url = backend.playwright_manager.get_current_url()
        title = backend.playwright_manager.get_title()
        
        return jsonify({
            'success': True,
            'url': current_url,
            'title': title,
            'screenshot': screenshot
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/refresh', methods=['POST'])
def refresh():
    """Refresh current page"""
    try:
        if not backend.playwright_manager:
            return jsonify({'success': False, 'error': 'Backend not ready'})
        
        backend.playwright_manager.reload()
        screenshot = backend.playwright_manager.get_page_screenshot()
        current_url = backend.playwright_manager.get_current_url()
        title = backend.playwright_manager.get_title()
        
        return jsonify({
            'success': True,
            'url': current_url,
            'title': title,
            'screenshot': screenshot
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/page-info', methods=['GET'])
def get_page_info():
    """Get current page information"""
    try:
        if not backend.playwright_manager:
            return jsonify({'success': False, 'error': 'Backend not ready'})
        
        # Get fresh page info
        result = backend.run_async(backend.playwright_manager.get_current_page_info())
        return jsonify({'success': True, **result})
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/screenshot', methods=['GET'])
def get_screenshot():
    """Get current page screenshot"""
    try:
        if not backend.playwright_manager:
            return jsonify({'success': False, 'error': 'Backend not ready'})
        
        screenshot = backend.playwright_manager.get_page_screenshot()
        return jsonify({
            'success': True,
            'screenshot': screenshot
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/bookmarks', methods=['GET', 'POST'])
def handle_bookmarks():
    """Handle bookmark operations"""
    try:
        if not backend.browser_features:
            return jsonify({'success': False, 'error': 'Backend not ready'})
        
        if request.method == 'GET':
            bookmarks = backend.browser_features.get_bookmarks()
            return jsonify({'success': True, 'bookmarks': bookmarks})
        
        elif request.method == 'POST':
            data = request.get_json()
            url = data.get('url', '')
            title = data.get('title', '')
            
            if not url:
                return jsonify({'success': False, 'error': 'URL is required'})
            
            backend.browser_features.add_bookmark(url, title)
            return jsonify({'success': True, 'message': 'Bookmark added'})
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/history', methods=['GET'])
def get_history():
    """Get browser history"""
    try:
        if not backend.browser_features:
            return jsonify({'success': False, 'error': 'Backend not ready'})
        
        history = backend.browser_features.get_history()
        return jsonify({'success': True, 'history': history})
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/inject-css', methods=['POST'])
def inject_css():
    """Inject custom CSS"""
    try:
        if not backend.browser_customization or not backend.playwright_manager:
            return jsonify({'success': False, 'error': 'Backend not ready'})
        
        data = request.get_json()
        css = data.get('css', '')
        
        if not css:
            return jsonify({'success': False, 'error': 'CSS is required'})
        
        # Inject CSS using playwright manager
        result = backend.run_async(
            backend.browser_customization.inject_custom_css(
                backend.playwright_manager.page, css
            )
        )
        
        return jsonify({'success': True, 'message': 'CSS injected'})
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/inject-js', methods=['POST'])
def inject_js():
    """Inject custom JavaScript"""
    try:
        if not backend.browser_customization or not backend.playwright_manager:
            return jsonify({'success': False, 'error': 'Backend not ready'})
        
        data = request.get_json()
        js = data.get('js', '')
        
        if not js:
            return jsonify({'success': False, 'error': 'JavaScript is required'})
        
        # Inject JS using playwright manager
        result = backend.run_async(
            backend.browser_customization.inject_custom_js(
                backend.playwright_manager.page, js
            )
        )
        
        return jsonify({'success': True, 'message': 'JavaScript injected'})
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/toggle-ad-blocker', methods=['POST'])
def toggle_ad_blocker():
    """Toggle ad blocker"""
    try:
        if not backend.browser_customization:
            return jsonify({'success': False, 'error': 'Backend not ready'})
        
        data = request.get_json()
        enabled = data.get('enabled', True)
        
        backend.browser_customization.toggle_ad_blocker(enabled)
        return jsonify({
            'success': True, 
            'message': f'Ad blocker {"enabled" if enabled else "disabled"}'
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/ai-chat', methods=['POST'])
def ai_chat():
    """AI Chat endpoint - analyzes webpage content using OpenRouter API"""
    try:
        data = request.get_json()
        user_message = data.get('message', '')
        page_content = data.get('pageContent', '')
        
        print(f"📨 AI Chat Request received:")
        print(f"   Message: {user_message[:50]}...")
        print(f"   Content length: {len(page_content)} chars")
        
        if not user_message:
            return jsonify({'success': False, 'error': 'Message is required'})
        
        # Check for OpenRouter API key
        api_key = os.environ.get('OPENROUTER_API_KEY')
        print(f"🔑 API Key check: {'Found' if api_key else 'NOT FOUND'}")
        
        if not api_key:
            return jsonify({
                'success': False, 
                'error': 'OPENROUTER_API_KEY environment variable not set'
            })
        
        # Prepare the prompt with page context
        system_prompt = """You are an intelligent assistant that analyzes webpages.
Your role is to:
- Summarize content clearly and concisely
- Explain complex topics in simple terms
- Extract key information
- Answer questions based on the provided page content

Always base your response on the provided page content. If you cannot answer from the content, say so.
Keep responses focused and well-structured."""

        user_prompt = f"""Page Content:
{page_content}

User Question: {user_message}

Provide a helpful, focused response based on the page content above."""

        # Call OpenRouter API
        print("🌐 Calling OpenRouter API...")
        print(f"API Key (first 20 chars): {api_key[:20]}...")
        
        headers = {
            'Authorization': f'Bearer {api_key}',
            'HTTP-Referer': 'http://localhost:5000',
            'X-Title': 'Unified Browser AI Assistant'
        }
        
        print(f"Headers being sent: {headers}")
        
        payload = {
            'model': 'openai/gpt-3.5-turbo',  # Changed from 'auto' to valid model
            'messages': [
                {'role': 'system', 'content': system_prompt},
                {'role': 'user', 'content': user_prompt}
            ],
            'temperature': 0.7,
            'max_tokens': 1000
        }
        
        response = requests.post(
            'https://openrouter.ai/api/v1/chat/completions',
            headers=headers,
            data=json.dumps(payload),
            timeout=30
        )
        
        print(f"📡 API Response Status: {response.status_code}")
        print(f"📡 Full Response: {response.text[:500]}")
        
        if response.status_code != 200:
            error_response = response.json()
            error_detail = error_response.get('error', {}).get('message', 'Unknown error')
            print(f"❌ API Error: {error_detail}")
            return jsonify({
                'success': False,
                'error': f'API Error: {error_detail}'
            })
        
        result = response.json()
        ai_response = result['choices'][0]['message']['content']
        print(f"✅ Response received: {ai_response[:50]}...")
        
        return jsonify({
            'success': True,
            'response': ai_response
        })
        
    except Exception as e:
        print(f"❌ Exception: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)})

if __name__ == '__main__':
    print("Starting Unified Browser Backend...")
    print("Backend will be available at http://localhost:5000")
    app.run(host='0.0.0.0', port=5000, debug=True, threaded=True)