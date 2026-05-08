##  How to set up rpc

Input: user_id
Output: user_id, name, email, role
Function: GetUserProfile()



python -m grpc_tools.protoc \
  -I. \
  --python_out=. \
  --grpc_python_out=. \
  user.proto



## The flow is 

FastAPI (app.py)
    ↓
UserProfileRequest()        ← user_pb2
    ↓
stub.GetUserProfile()       ← user_pb2_grpc
    ↓
(network)
    ↓
grpc server receives
    ↓
GetUserProfile() runs       ← your implementation
    ↓
UserProfileResponse()       ← user_pb2
    ↓
(network back)
    ↓
FastAPI returns JSON

## How to run

python grpc_user_server.py

uvicorn app:app --reload