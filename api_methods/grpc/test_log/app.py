from fastapi import FastAPI
import grpc

import log_pb2
import log_pb2_grpc


app = FastAPI()


@app.get("/logs/{service_name}")
def get_logs(service_name: str):
    logs = []

    with grpc.insecure_channel("127.0.0.1:50051") as channel:
        stub = log_pb2_grpc.LogServiceStub(channel)

        responses = stub.StreamLogs(
            log_pb2.LogRequest(service_name=service_name)
        )

        for response in responses:
            logs.append(response.message)

    return {
        "service": service_name,
        "logs": logs
    }