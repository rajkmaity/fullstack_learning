from fastapi import FastAPI, HTTPException
import grpc

import user_pb2
import user_pb2_grpc

CHANNEL_PATH = "127.0.0.1:50051"

app = FastAPI()


@app.get("/users/{user_id}")
def get_user(user_id: int):
    with grpc.insecure_channel(CHANNEL_PATH) as channel:
        stub = user_pb2_grpc.UserProfileServiceStub(channel)

        try:
            response = stub.GetUserProfile(
                user_pb2.UserProfileRequest(user_id=user_id)
            )
        except grpc.RpcError as error:
            if error.code() == grpc.StatusCode.NOT_FOUND:
                raise HTTPException(status_code=404, detail="User not found")

            raise HTTPException(status_code=500, detail="gRPC service error")

    return {
        "user_id": response.user_id,
        "name": response.name,
        "email": response.email,
        "role": response.role
    }

@app.get("/")
def hello():
    return {"Welcome to the gRPC with rest call."}