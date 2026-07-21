import os
import sys
from fastapi import APIRouter, HTTPException, Response
from fastapi.responses import JSONResponse

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common.schema import QueryRequest, PredictionResponse
from common.metrics import get_prometheus_metrics

def create_router(predictor):
    router = APIRouter()

    @router.post("/predict", response_model=PredictionResponse)
    async def predict_endpoint(request: QueryRequest):
        if not request.text.strip():
            raise HTTPException(status_code=400, detail="Query text cannot be empty")
        try:
            res = predictor.predict(request.text, protocol="rest")
            return JSONResponse(content=res)
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    @router.get("/health")
    async def health_check():
        return {"status": "ok"}

    @router.get("/ready")
    async def readiness_check():
        return {"status": "ready", "engine_type": predictor.engine_type}

    @router.get("/metrics")
    async def metrics_endpoint():
        content, content_type = get_prometheus_metrics()
        return Response(content=content, media_type=content_type)

    @router.get("/version")
    async def version_info():
        return {
            "engine": predictor.engine_type,
            "load_time_sec": predictor.load_duration
        }

    return router
