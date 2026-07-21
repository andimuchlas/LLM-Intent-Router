from pydantic import BaseModel, Field
from typing import List, Optional

class QueryRequest(BaseModel):
    text: str = Field(..., description="Prompt pengguna yang akan diklasifikasikan", example="hitung 12 persen dari 1500 dong")

class PredictionResponse(BaseModel):
    topic: str
    topic_confidence: float
    sub_topic: List[str]
    sub_topic_confidence: float
    skill_req: List[str]
    skill_req_confidence: float
    difficulty: float
    mode_selection: str
    mode_selection_confidence: float
    confidence: float
    engine_type: str
    inference_ms: float
