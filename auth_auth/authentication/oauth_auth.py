'''
A delegation framework that lets users grant third-party 
apps access to their resources without sharing passwords. 
Used by "Login with Google/GitHub" flows.
'''


# Using the 'requests-oauthlib' library for OAuth2
# pip install requests-oauthlib

from requests_oauthlib import OAuth2Session

CLIENT_ID = "your-client-id"
CLIENT_SECRET = "your-client-secret"
REDIRECT_URI = "https://yourapp.com/callback"
AUTHORIZATION_URL = "https://github.com/login/oauth/authorize"
TOKEN_URL = "https://github.com/login/oauth/access_token"

# Step 1: Direct user to provider's authorization page
oauth = OAuth2Session(CLIENT_ID, redirect_uri=REDIRECT_URI, scope=["read:user"])
auth_url, state = oauth.authorization_url(AUTHORIZATION_URL)
print("Visit:", auth_url)

# Step 2: Exchange the authorization code for an access token
# (after user is redirected back with a 'code' in the URL)
def exchange_code_for_token(auth_response_url: str) -> dict:
    oauth = OAuth2Session(CLIENT_ID, state=state, redirect_uri=REDIRECT_URI)
    token = oauth.fetch_token(
        TOKEN_URL,
        authorization_response=auth_response_url,
        client_secret=CLIENT_SECRET
    )
    return token

# Step 3: Use the token to access protected resources
def get_github_user(token: dict) -> dict:
    oauth = OAuth2Session(CLIENT_ID, token=token)
    response = oauth.get("https://api.github.com/user")
    return response.json()




## ====




'''
Complete OAuth 2.0 Grant Type Implementations
- Authorization Code Grant (Web & Mobile Apps)
- Client Credentials Grant (Machine-to-Machine)
- Device Code Grant (Smart TVs, CLI tools)
'''

import os
import time
from typing import Dict, Optional, Tuple
from requests_oauthlib import OAuth2Session
from requests.auth import HTTPBasicAuth
import requests
from dotenv import load_dotenv

load_dotenv()

# ============================================================================
# 1. AUTHORIZATION CODE GRANT (Most Secure - Web & Mobile Apps)
# ============================================================================

class AuthorizationCodeGrant:
    """
    Most secure flow for user-facing applications.
    User logs in directly with the provider and grants permission.
    """
    
    def __init__(self, client_id: str, client_secret: str, redirect_uri: str):
        self.client_id = client_id
        self.client_secret = client_secret
        self.redirect_uri = redirect_uri
        self.authorization_url = "https://github.com/login/oauth/authorize"
        self.token_url = "https://github.com/login/oauth/access_token"
        self.api_base = "https://api.github.com"
        self.state = None
    
    def get_authorization_url(self, scopes: list[str]) -> Tuple[str, str]:
        """
        Step 1: Generate authorization URL for user to visit.
        
        Args:
            scopes: List of permissions to request
            
        Returns:
            Tuple of (authorization_url, state)
        """
        oauth = OAuth2Session(
            self.client_id,
            redirect_uri=self.redirect_uri,
            scope=scopes
        )
        auth_url, state = oauth.authorization_url(self.authorization_url)
        self.state = state  # Store for later verification
        return auth_url, state
    
    def exchange_code_for_token(
        self,
        auth_response_url: str,
        state: str
    ) -> Dict[str, any]:
        """
        Step 2: Exchange authorization code for access token.
        
        Args:
            auth_response_url: The callback URL with 'code' parameter
            state: State value from Step 1 (for CSRF protection)
            
        Returns:
            Token dictionary with access_token, refresh_token, expires_in
        """
        # Verify state matches to prevent CSRF attacks
        if state != self.state:
            raise ValueError("State mismatch - possible CSRF attack!")
        
        oauth = OAuth2Session(
            self.client_id,
            state=state,
            redirect_uri=self.redirect_uri
        )
        
        token = oauth.fetch_token(
            self.token_url,
            authorization_response=auth_response_url,
            client_secret=self.client_secret
        )
        
        return token
    
    def get_user_info(self, token: Dict[str, any]) -> Dict[str, any]:
        """Step 3: Use token to fetch protected user resources."""
        oauth = OAuth2Session(self.client_id, token=token)
        response = oauth.get(f"{self.api_base}/user")
        response.raise_for_status()
        return response.json()
    
    def refresh_access_token(self, refresh_token: str) -> Dict[str, any]:
        """
        Refresh expired access token using refresh token.
        
        Args:
            refresh_token: The refresh token from previous exchange
            
        Returns:
            New token dictionary
        """
        oauth = OAuth2Session(self.client_id)
        new_token = oauth.refresh_token(
            self.token_url,
            refresh_token=refresh_token,
            client_id=self.client_id,
            client_secret=self.client_secret
        )
        return new_token
    
    def revoke_token(self, token: str) -> bool:
        """Revoke an access token."""
        try:
            response = requests.post(
                f"https://github.com/applications/{self.client_id}/token",
                data={"access_token": token},
                auth=HTTPBasicAuth(self.client_id, self.client_secret)
            )
            return response.status_code == 204
        except Exception as e:
            print(f"Error revoking token: {e}")
            return False


# ============================================================================
# 2. CLIENT CREDENTIALS GRANT (Machine-to-Machine)
# ============================================================================

class ClientCredentialsGrant:
    """
    Grant for server-to-server communication.
    No user involved - application authenticates directly with provider.
    
    Use case: Scheduled jobs, microservice-to-microservice calls,
    backend integrations with external APIs.
    """
    
    def __init__(self, client_id: str, client_secret: str):
        self.client_id = client_id
        self.client_secret = client_secret
        self.token_url = "https://github.com/login/oauth/access_token"
        self.api_base = "https://api.github.com"
    
    def get_access_token(self, scopes: list[str]) -> Dict[str, any]:
        """
        Step 1: Request access token directly using client credentials.
        No user interaction required.
        
        Args:
            scopes: List of permissions to request
            
        Returns:
            Token dictionary (typically only access_token, no refresh_token)
        """
        oauth = OAuth2Session(
            self.client_id,
            scope=scopes
        )
        
        token = oauth.fetch_token(
            self.token_url,
            client_id=self.client_id,
            client_secret=self.client_secret,
            # Note: GitHub doesn't fully support Client Credentials
            # This example is for illustrative purposes
        )
        
        return token
    
    def get_application_info(self, token: Dict[str, any]) -> Dict[str, any]:
        """Fetch application information using client credentials token."""
        oauth = OAuth2Session(self.client_id, token=token)
        response = oauth.get(f"{self.api_base}/app")
        response.raise_for_status()
        return response.json()
    
    @staticmethod
    def get_github_app_token(app_id: str, private_key: str) -> str:
        """
        GitHub-specific: Get JWT for GitHub App authentication.
        
        Args:
            app_id: GitHub App ID
            private_key: Private key from GitHub App settings
            
        Returns:
            JWT token for server-to-server communication
        """
        import jwt
        from datetime import datetime, timedelta
        
        # JWT expires in 10 minutes
        now = datetime.utcnow()
        payload = {
            "iat": int(now.timestamp()),
            "exp": int((now + timedelta(minutes=10)).timestamp()),
            "iss": app_id
        }
        
        token = jwt.encode(payload, private_key, algorithm="RS256")
        return token


# ============================================================================
# 3. DEVICE CODE GRANT (Smart TVs, CLI Tools)
# ============================================================================

class DeviceCodeGrant:
    """
    Grant for devices without a browser or input capability.
    User approves access on a separate device.
    
    Use case: Smart TVs, IoT devices, CLI tools, Raspberry Pi.
    
    Flow:
    1. Device requests a device code
    2. User visits a website on another device and enters the code
    3. Device polls for approval status
    4. Once approved, device receives access token
    """
    
    def __init__(self, client_id: str, client_secret: str):
        self.client_id = client_id
        self.client_secret = client_secret
        self.device_authorization_url = "https://github.com/login/device/code"
        self.token_url = "https://github.com/login/oauth/access_token"
        self.api_base = "https://api.github.com"
    
    def request_device_code(self, scopes: list[str]) -> Dict[str, any]:
        """
        Step 1: Request a device code and user code.
        
        Returns:
            {
                "device_code": "3584d83530557fdd...",
                "user_code": "WDJB-MJHT",
                "verification_uri": "https://github.com/login/device",
                "expires_in": 900,
                "interval": 5
            }
        """
        response = requests.post(
            self.device_authorization_url,
            data={
                "client_id": self.client_id,
                "scope": " ".join(scopes)
            },
            headers={"Accept": "application/json"}
        )
        response.raise_for_status()
        return response.json()
    
    def poll_for_approval(
        self,
        device_code: str,
        interval: int = 5,
        timeout: int = 900
    ) -> Optional[Dict[str, any]]:
        """
        Step 2: Poll the token endpoint until user approves or timeout.
        
        Args:
            device_code: Device code from Step 1
            interval: Seconds between polls (respects server's interval)
            timeout: Total seconds to wait before giving up
            
        Returns:
            Token dictionary if approved, None if timed out
        """
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            try:
                response = requests.post(
                    self.token_url,
                    data={
                        "client_id": self.client_id,
                        "client_secret": self.client_secret,
                        "device_code": device_code,
                        "grant_type": "urn:ietf:params:oauth:grant-type:device_code"
                    },
                    headers={"Accept": "application/json"}
                )
                
                if response.status_code == 200:
                    # User approved!
                    return response.json()
                
                elif response.status_code == 428:
                    # Authorization pending - continue polling
                    time.sleep(interval)
                    continue
                
                elif response.status_code == 401:
                    # Device code expired
                    raise ValueError("Device code expired")
                
                else:
                    response.raise_for_status()
            
            except requests.exceptions.RequestException as e:
                print(f"Poll error: {e}")
                time.sleep(interval)
        
        # Timeout reached
        return None
    
    def complete_device_flow(
        self,
        scopes: list[str],
        timeout: int = 900
    ) -> Optional[Dict[str, any]]:
        """
        Complete device code flow from start to finish.
        
        Args:
            scopes: List of permissions
            timeout: Total time to wait for user approval
            
        Returns:
            Token dictionary if successful, None if timed out
        """
        # Step 1: Request device code
        device_response = self.request_device_code(scopes)
        print(f"Visit: {device_response['verification_uri']}")
        print(f"Enter code: {device_response['user_code']}")
        
        # Step 2: Poll for approval
        token = self.poll_for_approval(
            device_response["device_code"],
            interval=device_response["interval"],
            timeout=timeout
        )
        
        return token


# ============================================================================
# 4. REFRESH TOKEN MANAGEMENT
# ============================================================================

class TokenManager:
    """
    Utility class for managing token lifecycle.
    Handles token refresh, expiry checking, and storage.
    """
    
    @staticmethod
    def is_token_expired(token: Dict[str, any]) -> bool:
        """Check if access token has expired."""
        if "expires_at" not in token:
            return False
        
        # Add 60 second buffer to refresh before actual expiry
        return time.time() >= (token["expires_at"] - 60)
    
    @staticmethod
    def get_valid_token(
        token: Dict[str, any],
        refresh_callback: callable
    ) -> Dict[str, any]:
        """
        Return a valid token, refreshing if necessary.
        
        Args:
            token: Current token dictionary
            refresh_callback: Function that takes refresh_token and returns new token
            
        Returns:
            Valid token (either original or refreshed)
        """
        if TokenManager.is_token_expired(token):
            print("Token expired, refreshing...")
            if "refresh_token" in token:
                token = refresh_callback(token["refresh_token"])
            else:
                raise ValueError("No refresh token available")
        
        return token
    
    @staticmethod
    def format_token_info(token: Dict[str, any]) -> str:
        """Pretty-print token information."""
        import json
        from datetime import datetime
        
        display = {
            "access_token": token.get("access_token", "N/A")[:20] + "...",
            "token_type": token.get("token_type", "N/A"),
            "scope": token.get("scope", "N/A"),
            "expires_in": token.get("expires_in", "N/A"),
        }
        
        if "expires_at" in token:
            expires_at = datetime.fromtimestamp(token["expires_at"])
            display["expires_at"] = expires_at.isoformat()
        
        return json.dumps(display, indent=2)

