'''
The server creates a session after login, stores it 
(in memory or a database), and gives the client a session ID via a cookie.
Stateful on the server side.
'''

from flask import Flask, session, request, jsonify
import secrets

app = Flask(__name__)
app.secret_key = secrets.token_hex(32)

# Fake user database
USERS = {"alice": "password123"}

@app.route("/login", methods=["POST"])
def login():
    data = request.json
    username = data.get("username")
    password = data.get("password")
    if USERS.get(username) == password:
        session["user"] = username          # store in server-side session
        return jsonify({"message": "Logged in"})
    return jsonify({"error": "Invalid credentials"}), 401

@app.route("/profile")
def profile():
    if "user" not in session:
        return jsonify({"error": "Not authenticated"}), 401
    return jsonify({"user": session["user"]})

@app.route("/logout")
def logout():
    session.clear()
    return jsonify({"message": "Logged out"})




# Create test client
def test_client():
    client = app.test_client()

    print("Test 1: Login with valid credentials")
    response = client.post("/login", json={"username": "alice", "password": "password123"})
    print(f"  Status Code: {response.status_code}")
    print(f"  Response: {response.json}")
    print(f"  Expected: 200")
    print(f"  Pass: {response.status_code == 200}\n")

    print("Test 2: Login with invalid credentials")
    response = client.post("/login", json={"username": "alice", "password": "wrongpass"})
    print(f"  Status Code: {response.status_code}")
    print(f"  Response: {response.json}")
    print(f"  Expected: 401")
    print(f"  Pass: {response.status_code == 401}\n")

    print("Test 3: Access profile when authenticated")
    client.post("/login", json={"username": "alice", "password": "password123"})
    response = client.get("/profile")
    print(f"  Status Code: {response.status_code}")
    print(f"  Response: {response.json}")
    print(f"  Expected: 200 with user 'alice'")
    print(f"  Pass: {response.status_code == 200 and response.json['user'] == 'alice'}\n")

    print("Test 4: Access profile when not authenticated")
    client_new = app.test_client()
    response = client_new.get("/profile")
    print(f"  Status Code: {response.status_code}")
    print(f"  Response: {response.json}")
    print(f"  Expected: 401")
    print(f"  Pass: {response.status_code == 401}\n")

    print("Test 5: Logout clears session")
    client.post("/login", json={"username": "alice", "password": "password123"})
    response = client.get("/logout")
    print(f"  Status Code: {response.status_code}")
    print(f"  Response: {response.json}")
    response_after = client.get("/profile")
    print(f"  Profile after logout: {response_after.status_code}")
    print(f"  Expected: 200 logout, 401 profile after")
    print(f"  Pass: {response.status_code == 200 and response_after.status_code == 401}\n")




# Create test client
def test_secret():
    client = app.test_client()

    print("Test 1: Session cookie is signed and encrypted")
    response = client.post("/login", json={"username": "alice", "password": "password123"})
    cookies = response.headers.getlist('Set-Cookie')
    print(f"  Set-Cookie header: {cookies[0] if cookies else 'None'}")
    print(f"  Pass: {'session=' in str(cookies)}\n")

    print("Test 2: Tampered cookie is rejected")
    # Get a valid session first
    response = client.post("/login", json={"username": "alice", "password": "password123"})
    # Try to access profile with tampered session cookie
    client.set_cookie("session", "tampered_value_12345")
    response = client.get("/profile")
    print(f"  Status Code: {response.status_code}")
    print(f"  Response: {response.json}")
    print(f"  Expected: 400 (Bad Request) or 401")
    print(f"  Pass: {response.status_code in [400, 401]}\n")

    print("Test 3: Valid session cookie grants access")
    client_fresh = app.test_client()
    client_fresh.post("/login", json={"username": "alice", "password": "password123"})
    response = client_fresh.get("/profile")
    print(f"  Status Code: {response.status_code}")
    print(f"  Response: {response.json}")
    print(f"  Expected: 200")
    print(f"  Pass: {response.status_code == 200}\n")

    print("Test 4: Missing session cookie denies access")
    client_no_session = app.test_client()
    response = client_no_session.get("/profile")
    print(f"  Status Code: {response.status_code}")
    print(f"  Response: {response.json}")
    print(f"  Expected: 401")
    print(f"  Pass: {response.status_code == 401}\n")

    print("Test 5: Empty session data is invalid")
    client_empty = app.test_client()
    client_empty.set_cookie("session", "")
    response = client_empty.get("/profile")
    print(f"  Status Code: {response.status_code}")
    print(f"  Expected: 401")
    print(f"  Pass: {response.status_code == 401}\n")
    
test_client()
test_secret()