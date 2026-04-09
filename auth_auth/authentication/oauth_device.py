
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

from typing import Dict, Optional
import requests
import os
import time
import sys
from dotenv import load_dotenv

class DeviceCodeGrant:
    
    def __init__(self, client_id: str, client_secret: str):
        
        self.client_id = client_id
        self.client_secret = client_secret
        self.device_authorization_url = "https://github.com/login/device/code"
        self.token_url = "https://github.com/login/oauth/access_token"
        self.api_base = "https://api.github.com"
    
    def request_device_code(self, scopes: list[str]) -> Dict[str, any]:
        """ Request a device code and user code. """
        
        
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
        
        
    def poll_for_approval(self, device_code: str, interval: int =5,
                          timeout: int = 900) -> Optional[Dict[str,any]]:
        
        
        """Poll the token endpoint until user approves or timeout. """
        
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
                
                
    def complete_device_flow(
        self,
        scopes: list[str],
        timeout: int = 900
    ) -> Optional[Dict[str, any]]:
        """ Complete device code flow from start to finish. """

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
    

load_dotenv()


print("DEVICE CODE GRANT (Smart TVs, CLI Tools)")
# Initialize grant
client_id = os.getenv("GITHUB_CLIENT_ID")
client_secret = os.getenv("GITHUB_CLIENT_SECRET")
    
if not all([client_id, client_secret]):
    print("❌ Missing environment variables!")
    print("   Please check your .env file for:")
    print("   - GITHUB_CLIENT_ID")
    print("   - GITHUB_CLIENT_SECRET")
    sys.exit()
    
grant = DeviceCodeGrant(client_id, client_secret)
print(f"✓ Initialized DeviceCodeGrant")
print(f"  Client ID: {client_id}\n")
    
# Request device code
print("STEP 1: Request Device Code")
print("-" * 70)
scopes = ["repo", "gist"]
try:
    device_response = grant.request_device_code(scopes)
    print(f"✓ Device code requested!")
    print(f"  Device Code: {device_response.get('device_code', 'N/A')[:30]}...")
    print(f"  User Code: {device_response.get('user_code')}")
    print(f"  Verification URI: {device_response.get('verification_uri')}")
    print(f"  Expires In: {device_response.get('expires_in')} seconds")
    print(f"  Poll Interval: {device_response.get('interval')} seconds\n")
    
    # Poll for approval
    print("STEP 2: Poll for User Approval")
    print("-" * 70)
    print(f"📱 User should:")
    print(f"   1. Visit: {device_response.get('verification_uri')}")
    print(f"   2. Enter code: {device_response.get('user_code')}\n")
        
    user_choice = input("Start polling for approval? (y/n): ").strip().lower()
        
    if user_choice == 'y':
        print(f"\n⏳ Polling for approval... (waiting up to 15 minutes)")
        print(f"   Checking every {device_response.get('interval')} seconds\n")
        
        token = grant.poll_for_approval(
            device_response["device_code"],
            interval=device_response["interval"],
            timeout=900  # 15 minutes
        )
        
        if token:
            print(f"\n✓ User approved!")
            print(f"  Access Token: {token.get('access_token', 'N/A')[:30]}...")
            print(f"  Token Type: {token.get('token_type', 'N/A')}")
            print(f"  Scope: {token.get('scope', 'N/A')}")
        else:
            print(f"\n❌ Polling timed out - user did not approve in time")
    else:
        print("⊘ Skipped polling\n")
    
except Exception as e:
    print(f"❌ Error: {e}")
    
    
''''
┌─────────────────────────────────────────────────────────────┐
│ STEP 1: Request Device Code                                 │
├─────────────────────────────────────────────────────────────┤
│ Device calls: request_device_code(scopes)                    │
│ ↓                                                             │
│ POST to GitHub: /login/device/code                           │
│ with: client_id + scopes                                     │
│ ↓                                                             │
│ GitHub returns:                                              │
│  - device_code (unique identifier for this device)           │
│  - user_code (short code user enters, e.g., "WDJB-MJHT")    │
│  - verification_uri (where user goes to approve)             │
│  - expires_in (how long codes are valid)                     │
│  - interval (how often to poll)                              │
└─────────────────────────────────────────────────────────────┘
                          ↓
                    User sees on device:
                    "Visit: https://github.com/login/device"
                    "Enter code: WDJB-MJHT"
                          ↓
┌─────────────────────────────────────────────────────────────┐
│ STEP 2: User Approves on Another Device                      │
├─────────────────────────────────────────────────────────────┤
│ User opens phone/browser                                     │
│ ↓                                                             │
│ Visits: verification_uri                                     │
│ ↓                                                             │
│ Enters: user_code (WDJB-MJHT)                                │
│ ↓                                                             │
│ Clicks "Authorize"                                           │
│ ↓                                                             │
│ GitHub marks device_code as approved                         │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│ STEP 3: Device Polls for Approval                            │
├─────────────────────────────────────────────────────────────┤
│ Device calls: poll_for_approval(device_code)                 │
│ ↓                                                             │
│ While (elapsed_time < timeout):                              │
│   POST to GitHub: /login/oauth/access_token                  │
│   with: client_id + client_secret + device_code              │
│   ↓                                                           │
│   Response status code:                                      │
│   ├─ 200 → ✓ User approved! Return token                    │
│   ├─ 428 → ⏳ Pending... wait interval, then retry           │
│   ├─ 401 → ✗ Device code expired, stop                      │
│   └─ Other → Error, wait and retry                           │
└─────────────────────────────────────────────────────────────┘
                          ↓
                    ✓ Token received!
                    Device now has access_token

'''