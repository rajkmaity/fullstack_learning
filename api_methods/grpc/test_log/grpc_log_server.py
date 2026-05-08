import time
import grpc
from concurrent import futures

import log_pb2
import log_pb2_grpc


class LogService(log_pb2_grpc.LogServiceServicer):

    def StreamLogs(self, request, context):
        for index in range(1, 6):
            yield log_pb2.LogLine(
                message="[{}] log line {} from {}".format(
                    request.service_name,
                    index,
                    request.service_name
                )
            )
            time.sleep(1)


def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))

    log_pb2_grpc.add_LogServiceServicer_to_server(
        LogService(),
        server
    )

    server.add_insecure_port("[::]:50051")
    server.start()

    print("gRPC log server running on port 50051")

    server.wait_for_termination()


if __name__ == "__main__":
    serve()