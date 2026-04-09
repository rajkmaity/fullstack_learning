from typing import Dict
import requests
from requests.auth import HTTPBasicAuth
from requests_oauthlib import OAuth2Session
import os
from datetime import datetime, timedelta, timezone
import jwt
from dotenv import load_dotenv
import sys
import base64

class ClientCredentialsGrant:
    """
    Grant for server-to-server communication.
    No user involved - application authenticates directly with provider.
    """
    
    
    def __init__(self, client_id: str, client_secret: str):
        
        self.client_id = client_id 
        self.client_secret = client_secret
        self.api_base = "https://api.github.com"

    @staticmethod
    def get_github_app_token(app_id: str, private_key_path: str = None) -> str:
        """
        GitHub-specific: Get JWT for GitHub App authentication.
        Reads private key from PEM file or environment variable."""
        
        private_key = None
        
        # Try to read from file first
        if private_key_path:
            private_key_path = os.path.expanduser(private_key_path)
            if os.path.exists(private_key_path):
                with open(private_key_path, 'r') as f:
                    private_key = f.read()
                print(f"  ℹ Reading key from file: {private_key_path}")
        
        # Fall back to environment variable
        if not private_key:
            private_key = os.getenv("GITHUB_PRIVATE_KEY")
            if private_key:
                print(f"  ℹ Reading key from GITHUB_PRIVATE_KEY env var")
                # Handle escaped newlines in environment variable
                if "\\n" in private_key:
                    private_key = private_key.replace("\\n", "\n")
        
        if not private_key:
            raise ValueError("No private key found. Provide private_key_path or set GITHUB_PRIVATE_KEY env var")
        
        # Remove quotes if present
        private_key = private_key.strip('"').strip("'")

        # JWT expires in 10 minutes
        now = datetime.now(timezone.utc)
        payload = {
            "iat": int(now.timestamp()),
            "exp": int((now + timedelta(minutes=10)).timestamp()),
            "iss": app_id
        }

        token = jwt.encode(payload, private_key, algorithm="RS256")
        return token
        

load_dotenv()

print("CLIENT CREDENTIALS GRANT (Machine-to-Machine)")
print("=" * 70)
    
client_id = os.getenv("GITHUB_CLIENT_ID")
client_secret = os.getenv("GITHUB_CLIENT_SECRET")
app_id = os.getenv("GITHUB_APP_ID")
    
if not all([client_id, client_secret, app_id]):
    print("❌ Missing environment variables!")
    print("   Please check your .env file for:")
    print("   - GITHUB_CLIENT_ID")
    print("   - GITHUB_CLIENT_SECRET")
    print("   - GITHUB_APP_ID")
    sys.exit()
    
grant = ClientCredentialsGrant(client_id, client_secret)
print(f"✓ Initialized ClientCredentialsGrant")
print(f"  Client ID: {client_id}\n")

# Test GitHub App JWT token
print("STEP 1: GitHub App JWT Token")
print("-" * 70)

try:
    # Try to read from .pem file first
    pem_file = "raj-oauth-test.2026-03-31.private-key.pem"
    jwt_token = ClientCredentialsGrant.get_github_app_token(app_id, private_key_path=pem_file)
    print(f"✓ GitHub App JWT generated!")
    print(f"  JWT Token: {jwt_token[:50]}...")
        
    # Decode and show payload
    parts = jwt_token.split('.')
    if len(parts) == 3:
        payload = parts[1]
        payload += '=' * (4 - len(payload) % 4)
        decoded = base64.urlsafe_b64decode(payload)
        print(f"  Payload: {decoded.decode()}")
        
    # Verify token by fetching app info
    print("\nSTEP 2: Verify Token Works")
    print("-" * 70)
    response = requests.get(
        "https://api.github.com/app",
        headers={"Authorization": f"Bearer {jwt_token}", "Accept": "application/vnd.github+json"}
    )
    if response.status_code == 200:
        app_info = response.json()
        print(f"✓ Token verified!")
        print(f"  App Name: {app_info.get('name')}")
        print(f"  App ID: {app_info.get('id')}")
        print(f"  Owner: {app_info.get('owner', {}).get('login')}")
    else:
        print(f"⚠ Token verification failed: {response.status_code}")
        print(f"  Response: {response.json()}")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
    
    
    