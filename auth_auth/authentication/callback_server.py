"""
Simple Flask server to handle OAuth callback.
"""

from flask import Flask, request, jsonify
from datetime import datetime

app = Flask(__name__)
callback_data = {}


@app.route('/callback', methods=['GET'])
def callback():
    """Handle OAuth callback from GitHub"""
    code = request.args.get('code')
    state = request.args.get('state')
    error = request.args.get('error')
    
    callback_data['code'] = code
    callback_data['state'] = state
    callback_data['error'] = error
    callback_data['timestamp'] = datetime.now().isoformat()
    callback_data['full_url'] = request.url
    
    print(f"\nCallback received:")
    print(f"  Code: {code[:30] if code else 'None'}...")
    print(f"  State: {state[:30] if state else 'None'}...")
    print(f"  Error: {error if error else 'None'}\n")
    
    if error:
        return f"Error: {error}", 400
    
    if not code:
        return "No authorization code received", 400
    
    return f"Authorization successful!\n\nCallback URL:\nhttp://localhost:8000/callback?code={code}&state={state}"


@app.route('/callback-data', methods=['GET'])
def get_callback_data():
    """Retrieve stored callback data"""
    return jsonify(callback_data) if callback_data else jsonify({"error": "No data"}), 404


@app.route('/health', methods=['GET'])
def health():
    """Health check"""
    return jsonify({"status": "ok", "timestamp": datetime.now().isoformat()})


if __name__ == '__main__':
    print("OAuth Callback Server Started")
    print("Listening at: http://localhost:8000")
    print("Callback endpoint: http://localhost:8000/callback\n")
    app.run(host='localhost', port=8000, debug=False)