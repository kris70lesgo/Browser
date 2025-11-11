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
import time
from urllib.parse import urlparse
from collections import defaultdict

# Load environment variables from .env file
load_dotenv()

# Add the parent directory to the path to import our existing modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from playwright_manager import PlaywrightManager
from browser_features import BrowserFeatures
from browser_customization import BrowserCustomization

app = Flask(__name__)
CORS(app)

# ============ SECURITY CONFIGURATION ============
# Whitelist of allowed domains for navigation
ALLOWED_DOMAINS = {
    'google.com',
    'github.com',
    'wikipedia.org',
    'stackoverflow.com',
    'python.org',
    'npm.js.org',
    'npmjs.com',
    'www.google.com',
    'www.github.com',
    'www.wikipedia.org',
    'www.stackoverflow.com',
    'www.python.org',
    'strip.com',
    'www.strip.com',
    'localhost',
    '127.0.0.1'
}

# Rate limiting: track requests per IP
request_timestamps = defaultdict(list)
MAX_REQUESTS_PER_MINUTE = 30  # Max 30 requests per minute
MAX_ACTIONS_PER_MINUTE = 10   # Max 10 actions per minute

# Action execution log
action_log = []
MAX_LOG_ENTRIES = 1000

def extract_domain(url):
    """Extract domain from URL"""
    try:
        parsed = urlparse(url if url.startswith('http') else f'https://{url}')
        domain = parsed.netloc or parsed.path.split('/')[0]
        # Remove www. prefix
        domain = domain.replace('www.', '')
        return domain
    except:
        return None

def is_domain_allowed(url):
    """Check if domain is in whitelist"""
    domain = extract_domain(url)
    if not domain:
        return False
    
    # Check exact match and without www
    for allowed in ALLOWED_DOMAINS:
        allowed_no_www = allowed.replace('www.', '')
        domain_no_www = domain.replace('www.', '')
        if domain_no_www == allowed_no_www:
            return True
    
    return False

def check_rate_limit(client_ip, endpoint='general'):
    """Check if client has exceeded rate limit"""
    now = time.time()
    one_minute_ago = now - 60
    
    # Clean old timestamps
    request_timestamps[client_ip] = [
        ts for ts in request_timestamps[client_ip]
        if ts > one_minute_ago
    ]
    
    limit = MAX_ACTIONS_PER_MINUTE if endpoint == 'actions' else MAX_REQUESTS_PER_MINUTE
    
    if len(request_timestamps[client_ip]) >= limit:
        return False, f"Rate limit exceeded. Max {limit} requests per minute."
    
    # Add current request
    request_timestamps[client_ip].append(now)
    return True, None

def log_action(action_type, params, status, client_ip):
    """Log AI action execution"""
    global action_log
    
    log_entry = {
        'timestamp': time.time(),
        'action': action_type,
        'params': params,
        'status': status,
        'client_ip': client_ip
    }
    
    action_log.append(log_entry)
    
    # Keep only last N entries
    if len(action_log) > MAX_LOG_ENTRIES:
        action_log = action_log[-MAX_LOG_ENTRIES:]
    
    print(f"📋 Action logged: {action_type} - {status}")

# ============ END SECURITY CONFIGURATION ============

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

@app.route('/api/ai-chat-with-actions', methods=['POST'])
def ai_chat_with_actions():
    """
    Enhanced AI chat that can generate and execute browser actions
    
    The AI can respond with:
    1. Text response
    2. Action to execute (open tab, search, etc.)
    
    Response format:
    {
        "success": True,
        "message": "User-facing response",
        "action": "search|navigate|go-back|go-forward|reload|none",
        "action_params": "parameter for the action",
        "full_response": "Full response from AI"
    }
    """
    try:
        data = request.json
        user_message = data.get('message', '')
        page_content = data.get('page_content', '')
        
        print(f"🤖 AI Chat with Actions Request")
        print(f"User Message: {user_message}")
        print(f"Page Content Length: {len(page_content)}")
        
        api_key = os.getenv('OPENROUTER_API_KEY')
        if not api_key:
            return jsonify({
                'success': False,
                'error': 'OPENROUTER_API_KEY not configured'
            }), 500
        
        # Enhanced system prompt that allows AI to suggest actions
        system_prompt = """You are an intelligent browser assistant that can:
1. Answer questions about the current webpage
2. Summarize content
3. Explain concepts
4. Suggest and execute browser actions (search, navigate, go back, reload, etc.)

NATURAL LANGUAGE UNDERSTANDING:
- "open [website]" → navigate to website (e.g., "open strip website" → navigate to strip.com)
- "go to [website]" → navigate to website
- "search for [topic]" → search on Google for topic
- "search [topic]" → search on Google for topic
- "go back" → go-back action
- "go forward" → go-forward action
- "back" → go-back action
- "forward" → go-forward action
- "reload" → reload action
- "refresh" → reload action
- "search" → search action (use params for search term)

When you want to execute an action, respond in this format:
ACTION: [search|navigate|go-back|go-forward|reload]
PARAMS: [parameter for the action]
RESPONSE: [Your explanation to the user]

Examples:
- To search: ACTION: search\\nPARAMS: machine learning tutorial\\nRESPONSE: Let me search for machine learning tutorials.
- To navigate: ACTION: navigate\\nPARAMS: github.com\\nRESPONSE: Taking you to GitHub.
- To go back: ACTION: go-back\\nRESPONSE: Going back to the previous page.
- Natural language "open strip": ACTION: navigate\\nPARAMS: strip.com\\nRESPONSE: Opening Strip official website.

If you're just answering a question, just provide your response normally without ACTION lines.

Always be helpful and clear. Base answers on the provided page content when possible.
Convert natural language commands to browser actions whenever possible."""

        # Build the messages
        messages = [
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": f"""Current webpage content:
{page_content[:2000]}

User request/question:
{user_message}

Respond according to the system instructions."""
            }
        ]
        
        # Call OpenRouter API
        print("🌐 Calling OpenRouter API for action-aware chat...")
        
        headers = {
            'Authorization': f'Bearer {api_key}',
            'HTTP-Referer': 'http://localhost:5000',
            'X-Title': 'Unified Browser AI Assistant'
        }
        
        payload = {
            'model': 'openai/gpt-3.5-turbo',
            'messages': messages,
            'temperature': 0.7,
            'max_tokens': 500
        }
        
        response = requests.post(
            'https://openrouter.ai/api/v1/chat/completions',
            headers=headers,
            data=json.dumps(payload),
            timeout=30
        )
        
        print(f"📡 API Response Status: {response.status_code}")
        
        if response.status_code != 200:
            error_response = response.json()
            error_detail = error_response.get('error', {}).get('message', 'Unknown error')
            print(f"❌ API Error: {error_detail}")
            return jsonify({
                'success': False,
                'error': f'API Error: {error_detail}'
            }), 500
        
        result = response.json()
        ai_response = result['choices'][0]['message']['content']
        
        # Parse AI response for actions
        action = None
        action_params = None
        user_response = ai_response
        
        print(f"📝 Full AI response:\n{ai_response}")
        
        # Check if response contains ACTION command
        if "ACTION:" in ai_response:
            lines = ai_response.split('\n')
            for i, line in enumerate(lines):
                if line.strip().startswith("ACTION:"):
                    action = line.replace("ACTION:", "").strip().lower()
                    print(f"🎬 Detected action: {action}")
                    
                elif line.strip().startswith("PARAMS:"):
                    action_params = line.replace("PARAMS:", "").strip()
                    print(f"📋 Action params: {action_params}")
                    
                elif line.strip().startswith("RESPONSE:"):
                    user_response = line.replace("RESPONSE:", "").strip()
                    print(f"💬 User response: {user_response}")
        
        print(f"✅ Chat with actions response prepared")
        
        return jsonify({
            'success': True,
            'message': user_response,
            'action': action,
            'action_params': action_params,
            'full_response': ai_response
        }), 200
        
    except Exception as e:
        print(f"❌ Exception in ai_chat_with_actions: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/ai-execute', methods=['POST'])
def ai_execute_command():
    """
    Execute AI-generated commands in the browser with security checks
    
    This endpoint receives commands from the AI and validates them.
    The actual execution happens on the frontend via IPC.
    
    Security features:
    - Domain whitelisting for navigation
    - Rate limiting per client
    - Action logging
    - Input validation
    
    Expected payload:
    {
        "action": "search|navigate|go-back|go-forward|reload",
        "params": "optional parameter for the action"
    }
    """
    try:
        # Get client IP for rate limiting
        client_ip = request.remote_addr or 'unknown'
        
        # Check rate limit
        allowed, rate_limit_msg = check_rate_limit(client_ip, endpoint='actions')
        if not allowed:
            print(f"⚠️ Rate limit exceeded for {client_ip}")
            log_action('unknown', '', 'rate_limit_exceeded', client_ip)
            return jsonify({
                'success': False,
                'error': rate_limit_msg
            }), 429  # Too Many Requests
        
        data = request.json
        action = data.get('action', '').lower()
        params = data.get('params', '')
        
        print(f"⚙️ AI Execute Command: {action}")
        
        # Validate action
        valid_actions = ['search', 'navigate', 'go-back', 'go-forward', 'reload']
        
        if action not in valid_actions:
            print(f"❌ Invalid action: {action}")
            log_action(action, params, 'invalid_action', client_ip)
            return jsonify({
                'success': False,
                'error': f'Invalid action. Valid actions: {valid_actions}'
            }), 400
        
        # Security check: validate domain for navigate action
        if action == 'navigate':
            if not is_domain_allowed(params):
                print(f"🚫 Domain not whitelisted: {params}")
                log_action(action, params, 'domain_not_whitelisted', client_ip)
                return jsonify({
                    'success': False,
                    'error': f'Domain not allowed: {extract_domain(params)}. Only whitelisted domains can be accessed.',
                    'allowed_domains': list(ALLOWED_DOMAINS)
                }), 403
        
        # Log the command
        print(f"✅ Executing action: {action} with params: {params}")
        log_action(action, params, 'executed', client_ip)
        
        # Return action confirmation (actual execution will happen on frontend)
        return jsonify({
            'success': True,
            'action': action,
            'params': params,
            'message': f'Browser will execute: {action}'
        }), 200
        
    except Exception as e:
        print(f"❌ Error in ai_execute: {str(e)}")
        log_action('unknown', '', f'error: {str(e)}', client_ip)
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/security-info', methods=['GET'])
def security_info():
    """Get security configuration and action log"""
    return jsonify({
        'success': True,
        'config': {
            'allowed_domains': list(ALLOWED_DOMAINS),
            'max_requests_per_minute': MAX_REQUESTS_PER_MINUTE,
            'max_actions_per_minute': MAX_ACTIONS_PER_MINUTE,
            'domain_whitelisting': 'enabled',
            'rate_limiting': 'enabled',
            'action_logging': 'enabled'
        },
        'recent_actions': action_log[-20:] if action_log else [],
        'total_actions_logged': len(action_log)
    }), 200

if __name__ == '__main__':
    print("Starting Unified Browser Backend...")
    print("Backend will be available at http://localhost:5000")
    print("🔒 Security features enabled:")
    print(f"   - Domain whitelisting: {len(ALLOWED_DOMAINS)} domains")
    print(f"   - Rate limiting: {MAX_REQUESTS_PER_MINUTE} requests/min")
    print(f"   - Action rate limit: {MAX_ACTIONS_PER_MINUTE} actions/min")
    app.run(host='0.0.0.0', port=5000, debug=True, threaded=True)