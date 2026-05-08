import time
import grpc
from concurrent import futures

from generated import order_pb2
from generated import order_pb2_grpc


ORDERS = {
    101: {
        "customer_name": "Akasha",
        "item": "Laptop Stand",
        "amount": 49.99,
        "status": "CONFIRMED"
    },
    102: {
        "customer_name": "Raj",
        "item": "Mechanical Keyboard",
        "amount": 129.50,
        "status": "PACKING"
    }
}


class OrderService(order_pb2_grpc.OrderServiceServicer):

    def GetOrder(self, request, context):
        order = ORDERS.get(request.order_id)

        if order is None:
            context.set_code(grpc.StatusCode.NOT_FOUND)
            context.set_details("Order not found")
            return order_pb2.OrderResponse()

        return order_pb2.OrderResponse(
            order_id=request.order_id,
            customer_name=order["customer_name"],
            item=order["item"],
            amount=order["amount"],
            status=order["status"]
        )

    def TrackOrder(self, request, context):
        if request.order_id not in ORDERS:
            context.set_code(grpc.StatusCode.NOT_FOUND)
            context.set_details("Order not found")
            return

        statuses = [
            ("CONFIRMED", "Order has been confirmed"),
            ("PACKING", "Warehouse is packing your item"),
            ("SHIPPED", "Order has been shipped"),
            ("OUT_FOR_DELIVERY", "Courier is out for delivery"),
            ("DELIVERED", "Order has been delivered")
        ]

        for status, message in statuses:
            yield order_pb2.OrderStatus(
                order_id=request.order_id,
                status=status,
                message=message
            )
            time.sleep(1)


def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))

    order_pb2_grpc.add_OrderServiceServicer_to_server(
        OrderService(),
        server
    )

    server.add_insecure_port("[::]:50051")
    server.start()

    print("gRPC Order Service running on port 50051")

    server.wait_for_termination()


if __name__ == "__main__":
    serve()