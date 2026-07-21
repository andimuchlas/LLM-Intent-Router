import os
import sys
from fastapi import FastAPI

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common.predictor import Predictor
from rest.routes import create_router

engine_type = os.getenv("ENGINE_TYPE", "onnx_fp32")
print(f"Starting REST FastAPI service with ENGINE_TYPE={engine_type}...")

predictor = Predictor(engine_type=engine_type)

app = FastAPI(
    title="LLM Router REST API",
    description="High-performance REST API for LLM Intent & Difficulty Router",
    version="2.0.0"
)

app.include_router(create_router(predictor))

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
