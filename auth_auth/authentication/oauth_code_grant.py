# ============================================================================
# 1. AUTHORIZATION CODE GRANT (Most Secure - Web & Mobile Apps)
# ============================================================================
'''
User → Step 1: get_authorization_url()
        ↓
    User visits GitHub login page and grants permission
        ↓
Step 2: exchange_code_for_token()
        ↓
Step 3: get_user_info()
        ↓
    Application has access token + refresh token
        ↓
    (Optional) refresh_access_token() when token expires
        ↓
    (Optional) revoke_token() to logout
    
    
    
1. Your app calls: grant.get_authorization_url()
   → Returns: https://github.com/login/oauth/authorize?...&redirect_uri=http://localhost:8000/callback

2. Your app prints this URL for user to visit

3. User opens URL in browser → GitHub login page

4. User logs in & clicks "Authorize"

5. GitHub redirects: http://localhost:8000/callback?code=ABC123&state=XYZ789
   ↓
   Flask server receives & stores in callback_data

6. Your app retrieves code from callback_data

7. Your app exchanges code for token: grant.exchange_code_for_token()

8. Your app now has access token → Can fetch user info!

'''

from typing import Tuple, Dict
from requests_oauthlib import OAuth2Session
from dotenv import load_dotenv
import os
import sys
import requests
from requests.auth import HTTPBasicAuth


load_dotenv()

AUTHORIZATION_URL = "https://github.com/login/oauth/authorize"
TOKEN_URL = "https://github.com/login/oauth/access_token"
API_BASE =  "https://api.github.com"


if os.getenv('OAUTHLIB_INSECURE_TRANSPORT') == '1':
    os.environ['OAUTHLIB_INSECURE_TRANSPORT'] = '1'


class AuthorizationCodeGrant:
    """
    User facing application.
    User logs in directly with the provider and grants permission.
    """
    
    
    def __init__(self, client_id: str, client_secret: str, redirect_uri: str):
        
        self.client_id = client_id
        self.client_secret = client_secret
        self.redirect_uri = redirect_uri
        self.authorization_url = AUTHORIZATION_URL
        self.token_url = TOKEN_URL
        self.api_base = API_BASE
        self.state = None
        
        
    def get_authorization_url(self, scopes: list[str]) -> Tuple[str, str]:
        """
        Generate the authorization url for the user to visit.
        
        """
        
        oauth = OAuth2Session(self.client_id, 
                              redirect_uri=self.redirect_uri, 
                              scope=scopes)
        auth_url, state = oauth.authorization_url(self.authorization_url)
        self.state = state
        return auth_url, state
        
    
    def exchange_code_for_token(self, auth_response_url, state) -> Dict[str, any]:
        
        """Exchange authorization code for access token."""
        
        if state != self.state:
            raise ValueError("State mismatch - possible CSRF attack!")
        
        oauth = OAuth2Session(
            self.client_id,
            state= state,
            redirect_uri=self.redirect_uri
        )
        
        token = oauth.fetch_token(
            self.token_url,
            authorization_response=auth_response_url,
            client_secret= self.client_secret
        )
        
        return token
    
    
    def get_user_info(self, token: Dict[str, any])-> Dict[str,any]:
        """ Use token to fetch protected user resources. """
        
        oauth = OAuth2Session(self.client_id, token=token)
        response = oauth.get(f"{self.api_base}/user")
        response.raise_for_status()
        return response.json()
    
    
    def refresh_access_token(self, refresh_token: str) -> Dict[str, any]:
        """Refresh expired access token using refresh token."""
        
    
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
    
    
## ==========

print("Test the authorization code grant")
client_id = os.getenv("GITHUB_CLIENT_ID")
client_secret = os.getenv("GITHUB_CLIENT_SECRET")
redirect_uri = os.getenv("GITHUB_REDIRECT_URI")

if not all([client_id, client_secret, redirect_uri]):
    print("❌ Missing environment variables!")
    print("   Please check your .env file for:")
    print("   - GITHUB_CLIENT_ID")
    print("   - GITHUB_CLIENT_SECRET")
    print("   - GITHUB_REDIRECT_URI")
    sys.exit()
print("Id, screts and uri loaded")
print(f" Redirect URI : {redirect_uri}")

grant = AuthorizationCodeGrant(client_id, client_secret, redirect_uri)

print("Authorization Code Grant initialized")

print("STEP 1:")
scopes = ["user", "repo", "gist"]
auth_url, state = grant.get_authorization_url(scopes)

print(f"Visit this Auth URL : {auth_url}")
print(f"State : {state}")


print("STEP 2: Exchange Code for Token")
print("="*70)
print("1. Visit the URL above in your browser")
print("2. Login to GitHub if prompted")
print("3. Click 'Authorize' button")
print("4. You'll be redirected - COPY THE FULL URL from address bar")
print("5. The URL should look like:")
print("   http://localhost:8000/callback?code=gho_xxxxx&state=xxxxx\n")

callback_url = input("Paste the FULL callback URL here: ").strip()

if callback_url:
    try:
        # Validate callback URL format
        if "code=" not in callback_url:
            raise ValueError(
                "❌ Invalid callback URL!\n"
                "   Missing 'code' parameter.\n"
                "   URL must include: ?code=...&state=...\n"
                "   Example: http://localhost:8000/callback?code=gho_xxx&state=xxx"
            )
        if "state=" not in callback_url:
            raise ValueError(
                "❌ Invalid callback URL!\n"
                "   Missing 'state' parameter.\n"
                "   URL must include: ?code=...&state=...\n"
                "   Example: http://localhost:8000/callback?code=gho_xxx&state=xxx"
            )
        
        # Exchange code for token
        token = grant.exchange_code_for_token(callback_url, state)
        
        print("\n✓ Token exchange successful!")
        print(f"  Access Token: {token.get('access_token', 'N/A')[:40]}...")
        print(f"  Token Type: {token.get('token_type', 'N/A')}")
        print(f"  Scope: {token.get('scope', 'N/A')}\n")
        
        # STEP 3: Fetch user info
        print("="*70)
        print("STEP 3: Fetch User Information")
        print("="*70)
        
        user_info = grant.get_user_info(token)
        print(f"✓ User info retrieved!")
        print(f"  Login: {user_info.get('login')}")
        print(f"  Name: {user_info.get('name', 'N/A')}")
        print(f"  Email: {user_info.get('email', 'N/A')}")
        print(f"  Public Repos: {user_info.get('public_repos', 'N/A')}")
        print(f"  Followers: {user_info.get('followers', 'N/A')}")
        print(f"  Location: {user_info.get('location', 'N/A')}\n")
        
        # STEP 4: Test refresh token (if available)
        print("="*70)
        print("STEP 4: Refresh Access Token (Optional)")
        print("="*70)
        
        if token.get('refresh_token'):
            try:
                refresh_token = token.get('refresh_token')
                new_token = grant.refresh_access_token(refresh_token)
                print(f"✓ Token refreshed successfully!")
                print(f"  New Access Token: {new_token.get('access_token', 'N/A')[:40]}...")
                print(f"  Expires In: {new_token.get('expires_in', 'N/A')} seconds\n")
                token = new_token  # Update token for next step
            except Exception as e:
                print(f"⊘ Token refresh not available: {e}\n")
        else:
            print("⊘ No refresh token available (GitHub doesn't provide refresh tokens by default)\n")
        
        # STEP 5: Test revoke token
        print("="*70)
        print("STEP 5: Revoke Access Token (Logout)")
        print("="*70)
        
        revoke_choice = input("Do you want to revoke (logout) this token? (yes/no): ").strip().lower()
        
        if revoke_choice in ['yes', 'y']:
            try:
                access_token = token.get('access_token')
                
                if revoke_choice in ['yes', 'y']:
                    revoked = grant.revoke_token(access_token)
                    
                    if revoked:
                        print(f"✓ Token revoked successfully!")
                        print(f"  Access token has been invalidated")
                        print(f"  User is now logged out\n")
                    else:
                        print(f"⊘ Token revocation may have failed")
                        print(f"  Check GitHub settings to verify\n")
                        
            except Exception as e:
                print(f"❌ Error revoking token: {e}\n")
        else:
            print("⊘ Token revocation skipped\n")
        
        # Summary
        print("="*70)
        print("OAUTH FLOW COMPLETE")
        print("="*70)
        print("✓ Authorization successful")
        print("✓ Token exchange completed")
        print("✓ User information retrieved")
        if token.get('refresh_token'):
            print("✓ Token refresh tested")
        print("✓ Token revocation tested")
        print("\nOAuth 2.0 Authorization Code Grant flow demonstration complete!\n")
        
    except ValueError as e:
        print(f"❌ Error: {e}")
    except Exception as e:
        print(f"❌ Token exchange failed: {e}")
        print("   Make sure you pasted the FULL callback URL with code and state parameters")
else:
    print("⊘ Skipped token exchange")
    