import os
import sys
import time
from concurrent import futures

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common.predictor import Predictor

def compile_proto_if_needed():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    proto_dir = os.path.join(base_dir, "grpc")
    pb2_path = os.path.join(proto_dir, "router_pb2.py")
    
    if not os.path.exists(pb2_path):
        print("Compiling router.proto into Python gRPC code...")
        try:
            from grpc_tools import protoc
            protoc.main((
                "",
                f"-I{proto_dir}",
                f"--python_out={proto_dir}",
                f"--grpc_python_out={proto_dir}",
                os.path.join(proto_dir, "router.proto")
            ))
            print("Dynamic gRPC protoc compilation successful.")
        except Exception as e:
            print(f"Error compiling proto file: {e}")

compile_proto_if_needed()

try:
    import grpc
    import sys
    sys.path.append(os.path.dirname(os.path.abspath(__file__)))
    import router_pb2
    import router_pb2_grpc
    GRPC_AVAILABLE = True
except ImportError as e:
    GRPC_AVAILABLE = False
    print(f"[WARNING] grpcio or generated pb2 files not available: {e}. gRPC server disabled.")

if GRPC_AVAILABLE:
    class RouterServicer(router_pb2_grpc.RouterServiceServicer):
        def __init__(self, predictor):
            self.predictor = predictor

        def Predict(self, request, context):
            text = request.text
            if not text.strip():
                context.set_code(grpc.StatusCode.INVALID_ARGUMENT)
                context.set_details("Query text cannot be empty")
                return router_pb2.PredictionResponse()
                
            res = self.predictor.predict(text, protocol="grpc")
            
            return router_pb2.PredictionResponse(
                topic=res["topic"],
                topic_confidence=res["topic_confidence"],
                sub_topic=res["sub_topic"],
                sub_topic_confidence=res["sub_topic_confidence"],
                skill_req=res["skill_req"],
                skill_req_confidence=res["skill_req_confidence"],
                difficulty=res["difficulty"],
                mode_selection=res["mode_selection"],
                mode_selection_confidence=res["mode_selection_confidence"],
                confidence=res["confidence"],
                engine_type=res["engine_type"],
                inference_ms=res["inference_ms"]
            )

        def HealthCheck(self, request, context):
            return router_pb2.HealthResponse(
                status="ok",
                engine_type=self.predictor.engine_type
            )

def serve():
    if not GRPC_AVAILABLE:
        print("gRPC library unavailable. Exiting...")
        return

    engine_type = os.getenv("ENGINE_TYPE", "onnx_fp32")
    port = int(os.getenv("PORT", 50051))
    
    print(f"Starting gRPC server with ENGINE_TYPE={engine_type} on port {port}...")
    predictor = Predictor(engine_type=engine_type)
    
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    router_pb2_grpc.add_RouterServiceServicer_to_server(RouterServicer(predictor), server)
    server.add_insecure_port(f"[::]:{port}")
    
    server.start()
    print(f"🚀 gRPC Server active on port {port}!")
    try:
        server.wait_for_termination()
    except KeyboardInterrupt:
        server.stop(0)

if __name__ == "__main__":
    serve()
