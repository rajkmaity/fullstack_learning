import grpc
from fastapi import FastAPI, HTTPException

from generated import order_pb2
from generated import order_pb2_grpc
from grpc_order_server import ORDERS


app = FastAPI(title="Order API Gateway")

@app.get("/orders/{order_id}")
def get_order(order_id: int):
    with grpc.insecure_channel("127.0.0.1:50051") as channel:
        stub = order_pb2_grpc.OrderServiceStub(channel)

        try:
            response = stub.GetOrder(
                order_pb2.OrderRequest(order_id=order_id)
            )
        except grpc.RpcError as error:
            raise HTTPException(
                status_code=500,
                detail={
                    "grpc_code": str(error.code()),
                    "grpc_details": error.details()
                }
            )

    return {
        "order_id": response.order_id,
        "customer_name": response.customer_name,
        "item": response.item,
        "amount": response.amount,
        "status": response.status
    }

@app.get("/orders/{order_id}/tracking")
def track_order(order_id: int):
    updates = []

    with grpc.insecure_channel("127.0.0.1:50051") as channel:
        stub = order_pb2_grpc.OrderServiceStub(channel)

        try:
            responses = stub.TrackOrder(
                order_pb2.OrderRequest(order_id=order_id)
            )

            for response in responses:
                updates.append({
                    "order_id": response.order_id,
                    "status": response.status,
                    "message": response.message
                })

        except grpc.RpcError as error:
            print("gRPC error code: {}".format(error.code()))
            print("gRPC error details: {}".format(error.details()))

            raise HTTPException(
                status_code=500,
                detail={
                    "grpc_code": str(error.code()),
                    "grpc_details": error.details()
                }
            )

    return {
        "order_id": order_id,
        "tracking_updates": updates
    }