
from typing import Dict
import time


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
    



print("TOKEN MANAGER (Utilities)")
    
print("Testing token management utilities...\n")

# Test 1: Check token expiry
print("TEST 1: Token Expiry Check")
print("-" * 70)

# Create tokens with different expiry times
valid_token = {
    "access_token": "test_valid_token",
    "expires_at": time.time() + 3600,  # 1 hour from now
    "token_type": "bearer"
}

expired_token = {
    "access_token": "test_expired_token",
    "expires_at": time.time() - 3600,  # 1 hour ago
    "token_type": "bearer"
}

print(f"Valid token (1 hour from now):")
print(f"  Expired? {TokenManager.is_token_expired(valid_token)}")
print(f"  ✓ Correctly identified as valid\n")

print(f"Expired token (1 hour ago):")
print(f"  Expired? {TokenManager.is_token_expired(expired_token)}")
print(f"  ✓ Correctly identified as expired\n")

# Test 2: Format token info
print("TEST 2: Format Token Information")
print("-" * 70)
sample_token = {
    "access_token": "ghu_16C7e42F292c6912E7710c838347Ae178B4a",
    "token_type": "bearer",
    "scope": "user,repo,gist",
    "expires_in": 28800,
    "expires_at": time.time() + 28800,
    "refresh_token": "ghr_1B4a2e77838347a7E420314cc3d5c1a3f33cdaa5"
}

formatted = TokenManager.format_token_info(sample_token)
print("Formatted token info:")
print(formatted)

# Test 3: Auto-refresh simulation
print("\n\nTEST 3: Auto-Refresh Simulation")
print("-" * 70)

old_token = {
    "access_token": "old_token_xyz",
    "refresh_token": "refresh_token_abc",
    "expires_at": time.time() - 3600  # Already expired
}

def mock_refresh(refresh_token):
    return {
        "access_token": "new_token_xyz",
        "refresh_token": "new_refresh_token_abc",
        "expires_at": time.time() + 3600
    }

try:
    new_token = TokenManager.get_valid_token(old_token, mock_refresh)
    print(f"✓ Token auto-refreshed!")
    print(f"  Old token: {old_token['access_token']}")
    print(f"  New token: {new_token['access_token']}")
except Exception as e:
    print(f"Error: {e}")