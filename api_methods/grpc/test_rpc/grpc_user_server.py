import grpc
from concurrent import futures

import user_pb2
import user_pb2_grpc


FAKE_USERS = {
    1: {
        "name": "Akasha Roy",
        "email": "akasha@example.com",
        "role": "Automation Engineer"
    },
    2: {
        "name": "Raj",
        "email": "raj@example.com",
        "role": "ML Engineer"
    }
}


class UserProfileServicer(user_pb2_grpc.UserProfileServiceServicer):
    
    def GetUserProfile(self, request, context):
        
        user = FAKE_USERS.get(request.user_id)
        
        if user is None:
            context.set_code(grpc.StatusCode.NOT_FOUND)
            context.set_details("User not found")
            return user_pb2.UserProfileResponse()
        
        return user_pb2.UserProfileResponse(
            user_id = request.user_id,
            name=user["name"],
            email=user["email"],
            role=user["role"]
        )
        
def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    
    user_pb2_grpc.add_UserProfileServiceServicer_to_server(
        UserProfileServicer(), ## add the class for user profile service
        server
    )
    
    server.add_insecure_port("[::]:50051")
    server.start()

    print("gRPC User Profile server running on port 50051")
    server.wait_for_termination()
    
if __name__ == "__main__":
    serve()




