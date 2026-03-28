'''
The simplest form — credentials are Base64-encoded and sent in the HTTP header. 
It's not encryption, just encoding, so always use it with HTTPS.

'''


import base64
from flask import Flask



# Encoding credentials
credentials = "user:password"
encoded = base64.b64encode(credentials.encode()).decode()
headers = {"Authorization": f"Basic {encoded}"}

print("===== =======")
print(f"Credential: {credentials}")
print(f"encoded value : {encoded}")
print(f"headers : {headers}")


app = Flask(__name__)


def check_basic_auth(auth_header):
    '''
    Check the header : input auth_header. Must be of "Basic ******"
    Decode the ***** part
    username, password
    check the username, against the password. Could be a db retrival.
    '''
    
    if not auth_header or not auth_header.startswith("Basic "):
        return None
    decoded = base64.b64decode(auth_header[6:]).decode()
    username, password = decoded.split(":", 1)
    return username if password == "secret" else None  # verify against DB in real use





print("--------START THE TEST ---------")

print("Test 1: Valid auth header with correct password")
valid_creds = base64.b64encode(b"user:secret").decode()
# print(f"valid_creds : {valid_creds}")
result = check_basic_auth(f"Basic {valid_creds}")
print(f"  Result: {result}")
print(f"  Expected: user")
print(f"  Pass: {result == 'user'}\n")

# Test 2: Valid auth header with incorrect password
print("Test 2: Valid auth header with incorrect password")
invalid_creds = base64.b64encode(b"user:wrongpass").decode()
result = check_basic_auth(f"Basic {invalid_creds}")
print(f"  Result: {result}")
print(f"  Expected: None")
print(f"  Pass: {result is None}\n")

# Test 3: Missing auth header
print("Test 3: Missing auth header (None)")
result = check_basic_auth(None)
print(f"  Result: {result}")
print(f"  Expected: None")
print(f"  Pass: {result is None}\n")

# Test 4: Malformed header (missing 'Basic ' prefix)
print("Test 4: Malformed header (missing 'Basic ' prefix)")
bad_header = base64.b64encode(b"user:secret").decode()
result = check_basic_auth(bad_header)
print(f"  Result: {result}")
print(f"  Expected: None")
print(f"  Pass: {result is None}\n")

# Test 5: Empty auth header string
print("Test 5: Empty auth header string")
result = check_basic_auth("")
print(f"  Result: {result}")
print(f"  Expected: None")
print(f"  Pass: {result is None}\n")

# Test 6: Credentials with multiple colons
print("Test 6: Credentials with multiple colons")
creds_multi = base64.b64encode(b"user:pass:word:secret").decode()
result = check_basic_auth(f"Basic {creds_multi}")
print(f"  Result: {result}")
print(f"  Expected: user")
print(f"  Pass: {result == 'user'}\n")




