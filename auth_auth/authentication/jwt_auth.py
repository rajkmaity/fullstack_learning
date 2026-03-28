'''
A signed, self-contained token that carries claims (user ID, roles, expiry). 
The server doesn't need to store session state — 
it just verifies the signature.
'''

import jwt
import datetime
import os
import time


# Only known to the server.
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-minimum-32-bytes-long-for-sha256")


# Generate a JWT token
# So the payload + secret is the token
# using the algorithm HS256 

def create_token(user_id: str) -> str:
    payload = {
        "user_id": user_id,
        "exp": datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(seconds=1),
        "iat": datetime.datetime.now(datetime.timezone.utc),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm="HS256")


# Verify and decode a token
def verify_token(token: str) -> dict | None:
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
    except jwt.ExpiredSignatureError:
        print("Token has expired")
    except jwt.InvalidTokenError:
        print("Invalid token")
    return None



print("=== JWT Token Test ===")
## Client asks the server to create the token
## Server creates and sends it back
token = create_token("user_123")
print(f"✓ Token created: {token[:20]}...")

## Client sends the token in every requests.
## Server verifies it.
data = verify_token(token)
print(f"✓ Token decoded: {data}")
print(f"✓ User ID: {data.get('user_id')}")

print("Provide invalid token")
_ = verify_token("xx")

print("Sleep and wait for the jwt to timeout")
time.sleep(5)

data = verify_token(token)
    