# MODEL CAPABILITIES METADATA MATRIX
# Restricted to the user's specific 43 models with updated cost indices.

MODEL_CAPABILITIES = {
    "claude-haiku-4.5": {
        "vision": True,
        "image_generation": False,
        "web_search": False,
        "code_execution": False,
        "document_parse": True,
        "max_difficulty": "MEDIUM",
        "cost_index": 1.00,
        "optimal_execution_modes": ["DIRECT_ANSWER", "DIRECT", "TOOL_ASSISTED"]
    },
    "claude-opus-4.6": {
        "vision": True,
        "image_generation": False,
        "web_search": False,
        "code_execution": False,
        "document_parse": True,
        "max_difficulty": "EXPERT",
        "cost_index": 5.00,
        "optimal_execution_modes": ["REASONING", "AGENTIC", "MULTI_STEP"]
    },
    "claude-opus-4.7": {
        "vision": True,
        "image_generation": False,
        "web_search": False,
        "code_execution": False,
        "document_parse": True,
        "max_difficulty": "EXPERT",
        "cost_index": 5.00,
        "optimal_execution_modes": ["REASONING", "AGENTIC", "MULTI_STEP"]
    },
    "claude-opus-4.8": {
        "vision": True,
        "image_generation": False,
        "web_search": False,
        "code_execution": False,
        "document_parse": True,
        "max_difficulty": "EXPERT",
        "cost_index": 5.00,
        "optimal_execution_modes": ["REASONING", "AGENTIC", "MULTI_STEP"]
    },
    "claude-sonnet-4.6": {
        "vision": True,
        "image_generation": False,
        "web_search": False,
        "code_execution": False,
        "document_parse": True,
        "max_difficulty": "HARD",
        "cost_index": 3.00,
        "optimal_execution_modes": ["REASONING", "AGENTIC", "MULTI_STEP"]
    },
    "deepseek-v3.2": {
        "vision": False,
        "image_generation": False,
        "web_search": False,
        "code_execution": False,
        "document_parse": False,
        "max_difficulty": "HARD",
        "cost_index": 0.28,
        "optimal_execution_modes": ["REASONING", "AGENTIC", "MULTI_STEP"]
    },
    "deepseek-v4-flash": {
        "vision": True,
        "image_generation": False,
        "web_search": True,
        "code_execution": True,
        "document_parse": True,
        "max_difficulty": "MEDIUM",
        "cost_index": 0.14,
        "optimal_execution_modes": ["DIRECT_ANSWER", "DIRECT", "TOOL_ASSISTED"]
    },
    "deepseek-v4-pro": {
        "vision": True,
        "image_generation": False,
        "web_search": True,
        "code_execution": True,
        "document_parse": True,
        "max_difficulty": "EXPERT",
        "cost_index": 0.43,
        "optimal_execution_modes": ["REASONING", "AGENTIC", "MULTI_STEP"]
    },
    "gemini-2.5-flash": {
        "vision": True,
        "image_generation": True,
        "web_search": True,
        "code_execution": True,
        "document_parse": True,
        "max_difficulty": "MEDIUM",
        "cost_index": 0.30,
        "optimal_execution_modes": ["DIRECT_ANSWER", "DIRECT", "TOOL_ASSISTED"]
    },
    "gemini-2.5-flash-lite": {
        "vision": True,
        "image_generation": False,
        "web_search": True,
        "code_execution": False,
        "document_parse": True,
        "max_difficulty": "EASY",
        "cost_index": 0.10,
        "optimal_execution_modes": ["DIRECT_ANSWER", "DIRECT"]
    },
    "gemini-2.5-pro": {
        "vision": True,
        "image_generation": True,
        "web_search": True,
        "code_execution": True,
        "document_parse": True,
        "max_difficulty": "EXPERT",
        "cost_index": 1.25,
        "optimal_execution_modes": ["REASONING", "AGENTIC", "MULTI_STEP"]
    },
    "gemini-3-flash-preview": {
        "vision": True,
        "image_generation": True,
        "web_search": True,
        "code_execution": True,
        "document_parse": True,
        "max_difficulty": "MEDIUM",
        "cost_index": 0.50,
        "optimal_execution_modes": ["DIRECT_ANSWER", "DIRECT", "TOOL_ASSISTED"]
    },
    "gemini-3.1-flash-lite": {
        "vision": True,
        "image_generation": False,
        "web_search": True,
        "code_execution": False,
        "document_parse": True,
        "max_difficulty": "EASY",
        "cost_index": 0.25,
        "optimal_execution_modes": ["DIRECT_ANSWER", "DIRECT"]
    },
    "gemini-3.1-pro-preview": {
        "vision": True,
        "image_generation": True,
        "web_search": True,
        "code_execution": True,
        "document_parse": True,
        "max_difficulty": "EXPERT",
        "cost_index": 2.00,
        "optimal_execution_modes": ["REASONING", "AGENTIC", "MULTI_STEP"]
    },
    "gemini-3.5-flash": {
        "vision": True,
        "image_generation": True,
        "web_search": True,
        "code_execution": True,
        "document_parse": True,
        "max_difficulty": "HARD",
        "cost_index": 1.50,
        "optimal_execution_modes": ["DIRECT_ANSWER", "DIRECT", "REASONING", "TOOL_ASSISTED"]
    },
    "gemini-embedding-001": {
        "vision": False,
        "image_generation": False,
        "web_search": False,
        "code_execution": False,
        "document_parse": False,
        "max_difficulty": "TRIVIAL",
        "cost_index": 0.15,
        "optimal_execution_modes": ["DIRECT_ANSWER", "DIRECT"]
    },
    "glm-4.7": {
        "vision": False,
        "image_generation": False,
        "web_search": False,
        "code_execution": False,
        "document_parse": False,
        "max_difficulty": "MEDIUM",
        "cost_index": 0.60,
        "optimal_execution_modes": ["DIRECT_ANSWER", "DIRECT", "TOOL_ASSISTED"]
    },
    "glm-5": {
        "vision": False,
        "image_generation": False,
        "web_search": False,
        "code_execution": False,
        "document_parse": False,
        "max_difficulty": "HARD",
        "cost_index": 0.10,
        "optimal_execution_modes": ["REASONING", "AGENTIC", "MULTI_STEP"]
    },
    "glm-5-turbo": {
        "vision": False,
        "image_generation": False,
        "web_search": False,
        "code_execution": False,
        "document_parse": False,
        "max_difficulty": "MEDIUM",
        "cost_index": 0.10,
        "optimal_execution_modes": ["DIRECT_ANSWER", "DIRECT", "TOOL_ASSISTED"]
    },
    "gpt-4.1": {
        "vision": False,
        "image_generation": False,
        "web_search": False,
        "code_execution": False,
        "document_parse": False,
        "max_difficulty": "HARD",
        "cost_index": 2.00,
        "optimal_execution_modes": ["REASONING", "AGENTIC", "MULTI_STEP"]
    },
    "gpt-4.1-mini": {
        "vision": False,
        "image_generation": False,
        "web_search": False,
        "code_execution": False,
        "document_parse": False,
        "max_difficulty": "MEDIUM",
        "cost_index": 0.40,
        "optimal_execution_modes": ["DIRECT_ANSWER", "DIRECT", "TOOL_ASSISTED"]
    },
    "gpt-4.1-nano": {
        "vision": False,
        "image_generation": False,
        "web_search": False,
        "code_execution": False,
        "document_parse": False,
        "max_difficulty": "EASY",
        "cost_index": 0.10,
        "optimal_execution_modes": ["DIRECT_ANSWER", "DIRECT"]
    },
    "gpt-4o": {
        "vision": True,
        "image_generation": True,
        "web_search": False,
        "code_execution": False,
        "document_parse": True,
        "max_difficulty": "HARD",
        "cost_index": 2.50,
        "optimal_execution_modes": ["DIRECT_ANSWER", "DIRECT", "REASONING", "TOOL_ASSISTED"]
    },
    "gpt-4o-mini": {
        "vision": True,
        "image_generation": True,
        "web_search": False,
        "code_execution": False,
        "document_parse": True,
        "max_difficulty": "MEDIUM",
        "cost_index": 0.15,
        "optimal_execution_modes": ["DIRECT_ANSWER", "DIRECT", "TOOL_ASSISTED"]
    },
    "gpt-5": {
        "vision": True,
        "image_generation": True,
        "web_search": True,
        "code_execution": True,
        "document_parse": True,
        "max_difficulty": "EXPERT",
        "cost_index": 1.25,
        "optimal_execution_modes": ["REASONING", "AGENTIC", "MULTI_STEP"]
    },
    "gpt-5-mini": {
        "vision": True,
        "image_generation": True,
        "web_search": True,
        "code_execution": True,
        "document_parse": True,
        "max_difficulty": "MEDIUM",
        "cost_index": 0.25,
        "optimal_execution_modes": ["DIRECT_ANSWER", "DIRECT", "TOOL_ASSISTED"]
    },
    "gpt-5-nano": {
        "vision": True,
        "image_generation": True,
        "web_search": True,
        "code_execution": True,
        "document_parse": True,
        "max_difficulty": "EASY",
        "cost_index": 0.05,
        "optimal_execution_modes": ["DIRECT_ANSWER", "DIRECT"]
    },
    "gpt-5.1": {
        "vision": True,
        "image_generation": True,
        "web_search": True,
        "code_execution": True,
        "document_parse": True,
        "max_difficulty": "EXPERT",
        "cost_index": 1.25,
        "optimal_execution_modes": ["REASONING", "AGENTIC", "MULTI_STEP"]
    },
    "gpt-5.1-codex": {
        "vision": True,
        "image_generation": True,
        "web_search": True,
        "code_execution": True,
        "document_parse": True,
        "max_difficulty": "EXPERT",
        "cost_index": 1.25,
        "optimal_execution_modes": ["REASONING", "AGENTIC", "MULTI_STEP"]
    },
    "gpt-5.1-codex-mini": {
        "vision": True,
        "image_generation": True,
        "web_search": True,
        "code_execution": True,
        "document_parse": True,
        "max_difficulty": "MEDIUM",
        "cost_index": 0.25,
        "optimal_execution_modes": ["DIRECT_ANSWER", "DIRECT", "TOOL_ASSISTED"]
    },
    "gpt-5.2": {
        "vision": True,
        "image_generation": True,
        "web_search": True,
        "code_execution": True,
        "document_parse": True,
        "max_difficulty": "EXPERT",
        "cost_index": 1.75,
        "optimal_execution_modes": ["REASONING", "AGENTIC", "MULTI_STEP"]
    },
    "gpt-5.2-codex": {
        "vision": True,
        "image_generation": True,
        "web_search": True,
        "code_execution": True,
        "document_parse": True,
        "max_difficulty": "EXPERT",
        "cost_index": 1.75,
        "optimal_execution_modes": ["REASONING", "AGENTIC", "MULTI_STEP"]
    },
    "gpt-5.3-codex": {
        "vision": True,
        "image_generation": True,
        "web_search": True,
        "code_execution": True,
        "document_parse": True,
        "max_difficulty": "EXPERT",
        "cost_index": 1.75,
        "optimal_execution_modes": ["REASONING", "AGENTIC", "MULTI_STEP"]
    },
    "gpt-5.4": {
        "vision": True,
        "image_generation": True,
        "web_search": True,
        "code_execution": True,
        "document_parse": True,
        "max_difficulty": "EXPERT",
        "cost_index": 2.50,
        "optimal_execution_modes": ["REASONING", "AGENTIC", "MULTI_STEP"]
    },
    "gpt-5.4-mini": {
        "vision": True,
        "image_generation": True,
        "web_search": True,
        "code_execution": True,
        "document_parse": True,
        "max_difficulty": "MEDIUM",
        "cost_index": 0.75,
        "optimal_execution_modes": ["DIRECT_ANSWER", "DIRECT", "TOOL_ASSISTED"]
    },
    "gpt-5.4-nano": {
        "vision": True,
        "image_generation": True,
        "web_search": True,
        "code_execution": True,
        "document_parse": True,
        "max_difficulty": "EASY",
        "cost_index": 0.20,
        "optimal_execution_modes": ["DIRECT_ANSWER", "DIRECT"]
    },
    "mimo-v2.5": {
        "vision": False,
        "image_generation": False,
        "web_search": False,
        "code_execution": False,
        "document_parse": False,
        "max_difficulty": "MEDIUM",
        "cost_index": 0.14,
        "optimal_execution_modes": ["DIRECT_ANSWER", "DIRECT"]
    },
    "mimo-v2.5-pro": {
        "vision": False,
        "image_generation": False,
        "web_search": False,
        "code_execution": False,
        "document_parse": False,
        "max_difficulty": "HARD",
        "cost_index": 0.43,
        "optimal_execution_modes": ["REASONING", "AGENTIC", "MULTI_STEP"]
    },
    "MiniMax-M2.7-highspeed": {
        "vision": False,
        "image_generation": False,
        "web_search": False,
        "code_execution": False,
        "document_parse": False,
        "max_difficulty": "EASY",
        "cost_index": 0.02,
        "optimal_execution_modes": ["DIRECT_ANSWER", "DIRECT"]
    },
    "MiniMax-M3": {
        "vision": False,
        "image_generation": False,
        "web_search": False,
        "code_execution": False,
        "document_parse": False,
        "max_difficulty": "MEDIUM",
        "cost_index": 0.30,
        "optimal_execution_modes": ["DIRECT_ANSWER", "DIRECT", "TOOL_ASSISTED"]
    },
    "qwen3.6-flash": {
        "vision": False,
        "image_generation": False,
        "web_search": False,
        "code_execution": False,
        "document_parse": False,
        "max_difficulty": "EASY",
        "cost_index": 0.13,
        "optimal_execution_modes": ["DIRECT_ANSWER", "DIRECT"]
    },
    "qwen3.6-plus": {
        "vision": False,
        "image_generation": False,
        "web_search": False,
        "code_execution": False,
        "document_parse": False,
        "max_difficulty": "MEDIUM",
        "cost_index": 0.25,
        "optimal_execution_modes": ["DIRECT_ANSWER", "DIRECT", "TOOL_ASSISTED"]
    },
    "qwen3.7-max": {
        "vision": True,
        "image_generation": True,
        "web_search": True,
        "code_execution": True,
        "document_parse": True,
        "max_difficulty": "EXPERT",
        "cost_index": 1.25,
        "optimal_execution_modes": ["REASONING", "AGENTIC", "MULTI_STEP"]
    }
}

# EXPLICIT MODEL TASK AFFINITY MATRIX
# Grounded in benchmarks (SWE-Bench, GPQA, AIME, Arena Elo) for all 43 models.

MODEL_TASK_AFFINITY = {
    "claude-haiku-4.5": {
        "CODING": 0.7, "MATH": 0.6, "RESEARCH": 0.65, "DECISION_SUPPORT": 0.65, "GENERAL_QA": 0.75,
        "CREATIVE": 0.75, "DOCUMENT": 0.75, "DATA_ANALYSIS": 0.6, "PLANNING": 0.65, "AGENT_TASK": 0.6,
        "WEB_SEARCH": 0.0, "IMAGE_GENERATION": 0.0, "UNCERTAIN": 0.5, "MULTI_INTENT": 0.5
    },
    "claude-opus-4.6": {
        "CODING": 1.0, "MATH": 0.85, "RESEARCH": 0.95, "DECISION_SUPPORT": 0.95, "GENERAL_QA": 0.9,
        "CREATIVE": 0.95, "DOCUMENT": 0.95, "DATA_ANALYSIS": 0.85, "PLANNING": 0.95, "AGENT_TASK": 0.95,
        "WEB_SEARCH": 0.0, "IMAGE_GENERATION": 0.0, "UNCERTAIN": 0.5, "MULTI_INTENT": 0.8
    },
    "claude-opus-4.7": {
        "CODING": 1.0, "MATH": 0.85, "RESEARCH": 0.95, "DECISION_SUPPORT": 0.95, "GENERAL_QA": 0.9,
        "CREATIVE": 0.95, "DOCUMENT": 0.95, "DATA_ANALYSIS": 0.85, "PLANNING": 0.95, "AGENT_TASK": 0.95,
        "WEB_SEARCH": 0.0, "IMAGE_GENERATION": 0.0, "UNCERTAIN": 0.5, "MULTI_INTENT": 0.8
    },
    "claude-opus-4.8": {
        "CODING": 1.0, "MATH": 0.85, "RESEARCH": 0.95, "DECISION_SUPPORT": 0.95, "GENERAL_QA": 0.9,
        "CREATIVE": 0.95, "DOCUMENT": 0.95, "DATA_ANALYSIS": 0.85, "PLANNING": 0.95, "AGENT_TASK": 0.95,
        "WEB_SEARCH": 0.0, "IMAGE_GENERATION": 0.0, "UNCERTAIN": 0.5, "MULTI_INTENT": 0.8
    },
    "claude-sonnet-4.6": {
        "CODING": 0.9, "MATH": 0.75, "RESEARCH": 0.85, "DECISION_SUPPORT": 0.85, "GENERAL_QA": 0.85,
        "CREATIVE": 0.9, "DOCUMENT": 0.9, "DATA_ANALYSIS": 0.8, "PLANNING": 0.85, "AGENT_TASK": 0.85,
        "WEB_SEARCH": 0.0, "IMAGE_GENERATION": 0.0, "UNCERTAIN": 0.5, "MULTI_INTENT": 0.8
    },
    "deepseek-v3.2": {
        "CODING": 0.9, "MATH": 0.85, "RESEARCH": 0.7, "DECISION_SUPPORT": 0.75, "GENERAL_QA": 0.7,
        "CREATIVE": 0.4, "DOCUMENT": 0.6, "DATA_ANALYSIS": 0.8, "PLANNING": 0.75, "AGENT_TASK": 0.65,
        "WEB_SEARCH": 0.0, "IMAGE_GENERATION": 0.0, "UNCERTAIN": 0.5, "MULTI_INTENT": 0.8
    },
    "deepseek-v4-flash": {
        "CODING": 0.65, "MATH": 0.6, "RESEARCH": 0.7, "DECISION_SUPPORT": 0.65, "GENERAL_QA": 0.7,
        "CREATIVE": 0.65, "DOCUMENT": 0.65, "DATA_ANALYSIS": 0.65, "PLANNING": 0.6, "AGENT_TASK": 0.6,
        "WEB_SEARCH": 1.0, "IMAGE_GENERATION": 0.0, "UNCERTAIN": 0.5, "MULTI_INTENT": 0.5
    },
    "deepseek-v4-pro": {
        "CODING": 0.9, "MATH": 0.85, "RESEARCH": 0.7, "DECISION_SUPPORT": 0.75, "GENERAL_QA": 0.7,
        "CREATIVE": 0.4, "DOCUMENT": 0.6, "DATA_ANALYSIS": 0.8, "PLANNING": 0.75, "AGENT_TASK": 0.65,
        "WEB_SEARCH": 1.0, "IMAGE_GENERATION": 0.0, "UNCERTAIN": 0.5, "MULTI_INTENT": 0.8
    },
    "gemini-2.5-flash": {
        "CODING": 0.65, "MATH": 0.6, "RESEARCH": 0.7, "DECISION_SUPPORT": 0.65, "GENERAL_QA": 0.7,
        "CREATIVE": 0.65, "DOCUMENT": 0.65, "DATA_ANALYSIS": 0.65, "PLANNING": 0.6, "AGENT_TASK": 0.6,
        "WEB_SEARCH": 1.0, "IMAGE_GENERATION": 0.9, "UNCERTAIN": 0.5, "MULTI_INTENT": 0.5
    },
    "gemini-2.5-flash-lite": {
        "CODING": 0.45, "MATH": 0.4, "RESEARCH": 0.5, "DECISION_SUPPORT": 0.45, "GENERAL_QA": 0.55,
        "CREATIVE": 0.5, "DOCUMENT": 0.5, "DATA_ANALYSIS": 0.45, "PLANNING": 0.4, "AGENT_TASK": 0.4,
        "WEB_SEARCH": 1.0, "IMAGE_GENERATION": 0.0, "UNCERTAIN": 0.5, "MULTI_INTENT": 0.5
    },
    "gemini-2.5-pro": {
        "CODING": 0.85, "MATH": 0.85, "RESEARCH": 0.95, "DECISION_SUPPORT": 0.85, "GENERAL_QA": 0.9,
        "CREATIVE": 0.85, "DOCUMENT": 0.85, "DATA_ANALYSIS": 0.9, "PLANNING": 0.85, "AGENT_TASK": 0.85,
        "WEB_SEARCH": 1.0, "IMAGE_GENERATION": 0.9, "UNCERTAIN": 0.5, "MULTI_INTENT": 0.8
    },
    "gemini-3-flash-preview": {
        "CODING": 0.65, "MATH": 0.6, "RESEARCH": 0.7, "DECISION_SUPPORT": 0.65, "GENERAL_QA": 0.7,
        "CREATIVE": 0.65, "DOCUMENT": 0.65, "DATA_ANALYSIS": 0.65, "PLANNING": 0.6, "AGENT_TASK": 0.6,
        "WEB_SEARCH": 1.0, "IMAGE_GENERATION": 0.9, "UNCERTAIN": 0.5, "MULTI_INTENT": 0.5
    },
    "gemini-3.1-flash-lite": {
        "CODING": 0.45, "MATH": 0.4, "RESEARCH": 0.5, "DECISION_SUPPORT": 0.45, "GENERAL_QA": 0.55,
        "CREATIVE": 0.5, "DOCUMENT": 0.5, "DATA_ANALYSIS": 0.45, "PLANNING": 0.4, "AGENT_TASK": 0.4,
        "WEB_SEARCH": 1.0, "IMAGE_GENERATION": 0.0, "UNCERTAIN": 0.5, "MULTI_INTENT": 0.5
    },
    "gemini-3.1-pro-preview": {
        "CODING": 0.85, "MATH": 0.85, "RESEARCH": 0.95, "DECISION_SUPPORT": 0.85, "GENERAL_QA": 0.9,
        "CREATIVE": 0.85, "DOCUMENT": 0.85, "DATA_ANALYSIS": 0.9, "PLANNING": 0.85, "AGENT_TASK": 0.85,
        "WEB_SEARCH": 1.0, "IMAGE_GENERATION": 0.9, "UNCERTAIN": 0.5, "MULTI_INTENT": 0.8
    },
    "gemini-3.5-flash": {
        "CODING": 0.65, "MATH": 0.6, "RESEARCH": 0.7, "DECISION_SUPPORT": 0.65, "GENERAL_QA": 0.7,
        "CREATIVE": 0.65, "DOCUMENT": 0.65, "DATA_ANALYSIS": 0.65, "PLANNING": 0.6, "AGENT_TASK": 0.6,
        "WEB_SEARCH": 1.0, "IMAGE_GENERATION": 0.9, "UNCERTAIN": 0.5, "MULTI_INTENT": 0.5
    },
    "gemini-embedding-001": {
        "CODING": 0.05, "MATH": 0.05, "RESEARCH": 0.05, "DECISION_SUPPORT": 0.05, "GENERAL_QA": 0.05,
        "CREATIVE": 0.05, "DOCUMENT": 0.05, "DATA_ANALYSIS": 0.05, "PLANNING": 0.05, "AGENT_TASK": 0.05,
        "WEB_SEARCH": 0.0, "IMAGE_GENERATION": 0.0, "UNCERTAIN": 0.5, "MULTI_INTENT": 0.5
    },
    "glm-4.7": {
        "CODING": 0.65, "MATH": 0.6, "RESEARCH": 0.7, "DECISION_SUPPORT": 0.65, "GENERAL_QA": 0.7,
        "CREATIVE": 0.65, "DOCUMENT": 0.65, "DATA_ANALYSIS": 0.65, "PLANNING": 0.6, "AGENT_TASK": 0.6,
        "WEB_SEARCH": 0.0, "IMAGE_GENERATION": 0.0, "UNCERTAIN": 0.5, "MULTI_INTENT": 0.5
    },
    "glm-5": {
        "CODING": 0.9, "MATH": 0.85, "RESEARCH": 0.7, "DECISION_SUPPORT": 0.75, "GENERAL_QA": 0.7,
        "CREATIVE": 0.4, "DOCUMENT": 0.6, "DATA_ANALYSIS": 0.8, "PLANNING": 0.75, "AGENT_TASK": 0.65,
        "WEB_SEARCH": 0.0, "IMAGE_GENERATION": 0.0, "UNCERTAIN": 0.5, "MULTI_INTENT": 0.8
    },
    "glm-5-turbo": {
        "CODING": 0.65, "MATH": 0.6, "RESEARCH": 0.7, "DECISION_SUPPORT": 0.65, "GENERAL_QA": 0.7,
        "CREATIVE": 0.65, "DOCUMENT": 0.65, "DATA_ANALYSIS": 0.65, "PLANNING": 0.6, "AGENT_TASK": 0.6,
        "WEB_SEARCH": 0.0, "IMAGE_GENERATION": 0.0, "UNCERTAIN": 0.5, "MULTI_INTENT": 0.5
    },
    "gpt-4.1": {
        "CODING": 0.8, "MATH": 0.8, "RESEARCH": 0.75, "DECISION_SUPPORT": 0.75, "GENERAL_QA": 0.8,
        "CREATIVE": 0.75, "DOCUMENT": 0.75, "DATA_ANALYSIS": 0.75, "PLANNING": 0.75, "AGENT_TASK": 0.7,
        "WEB_SEARCH": 0.0, "IMAGE_GENERATION": 0.0, "UNCERTAIN": 0.5, "MULTI_INTENT": 0.8
    },
    "gpt-4.1-mini": {
        "CODING": 0.55, "MATH": 0.5, "RESEARCH": 0.55, "DECISION_SUPPORT": 0.55, "GENERAL_QA": 0.65,
        "CREATIVE": 0.6, "DOCUMENT": 0.6, "DATA_ANALYSIS": 0.55, "PLANNING": 0.55, "AGENT_TASK": 0.5,
        "WEB_SEARCH": 0.0, "IMAGE_GENERATION": 0.0, "UNCERTAIN": 0.5, "MULTI_INTENT": 0.5
    },
    "gpt-4.1-nano": {
        "CODING": 0.45, "MATH": 0.4, "RESEARCH": 0.5, "DECISION_SUPPORT": 0.45, "GENERAL_QA": 0.55,
        "CREATIVE": 0.5, "DOCUMENT": 0.5, "DATA_ANALYSIS": 0.45, "PLANNING": 0.4, "AGENT_TASK": 0.4,
        "WEB_SEARCH": 0.0, "IMAGE_GENERATION": 0.0, "UNCERTAIN": 0.5, "MULTI_INTENT": 0.5
    },
    "gpt-4o": {
        "CODING": 0.7, "MATH": 0.65, "RESEARCH": 0.7, "DECISION_SUPPORT": 0.7, "GENERAL_QA": 0.8,
        "CREATIVE": 0.75, "DOCUMENT": 0.75, "DATA_ANALYSIS": 0.7, "PLANNING": 0.7, "AGENT_TASK": 0.6,
        "WEB_SEARCH": 0.0, "IMAGE_GENERATION": 0.9, "UNCERTAIN": 0.5, "MULTI_INTENT": 0.8
    },
    "gpt-4o-mini": {
        "CODING": 0.55, "MATH": 0.5, "RESEARCH": 0.55, "DECISION_SUPPORT": 0.55, "GENERAL_QA": 0.65,
        "CREATIVE": 0.6, "DOCUMENT": 0.6, "DATA_ANALYSIS": 0.55, "PLANNING": 0.55, "AGENT_TASK": 0.5,
        "WEB_SEARCH": 0.0, "IMAGE_GENERATION": 0.9, "UNCERTAIN": 0.5, "MULTI_INTENT": 0.5
    },
    "gpt-5": {
        "CODING": 0.95, "MATH": 1.0, "RESEARCH": 0.9, "DECISION_SUPPORT": 0.9, "GENERAL_QA": 0.95,
        "CREATIVE": 0.85, "DOCUMENT": 0.85, "DATA_ANALYSIS": 0.9, "PLANNING": 0.9, "AGENT_TASK": 0.9,
        "WEB_SEARCH": 1.0, "IMAGE_GENERATION": 0.9, "UNCERTAIN": 0.5, "MULTI_INTENT": 0.8
    },
    "gpt-5-mini": {
        "CODING": 0.55, "MATH": 0.5, "RESEARCH": 0.55, "DECISION_SUPPORT": 0.55, "GENERAL_QA": 0.65,
        "CREATIVE": 0.6, "DOCUMENT": 0.6, "DATA_ANALYSIS": 0.55, "PLANNING": 0.55, "AGENT_TASK": 0.5,
        "WEB_SEARCH": 1.0, "IMAGE_GENERATION": 0.9, "UNCERTAIN": 0.5, "MULTI_INTENT": 0.5
    },
    "gpt-5-nano": {
        "CODING": 0.45, "MATH": 0.4, "RESEARCH": 0.5, "DECISION_SUPPORT": 0.45, "GENERAL_QA": 0.55,
        "CREATIVE": 0.5, "DOCUMENT": 0.5, "DATA_ANALYSIS": 0.45, "PLANNING": 0.4, "AGENT_TASK": 0.4,
        "WEB_SEARCH": 1.0, "IMAGE_GENERATION": 0.9, "UNCERTAIN": 0.5, "MULTI_INTENT": 0.5
    },
    "gpt-5.1": {
        "CODING": 0.95, "MATH": 1.0, "RESEARCH": 0.9, "DECISION_SUPPORT": 0.9, "GENERAL_QA": 0.95,
        "CREATIVE": 0.85, "DOCUMENT": 0.85, "DATA_ANALYSIS": 0.9, "PLANNING": 0.9, "AGENT_TASK": 0.9,
        "WEB_SEARCH": 1.0, "IMAGE_GENERATION": 0.9, "UNCERTAIN": 0.5, "MULTI_INTENT": 0.8
    },
    "gpt-5.1-codex": {
        "CODING": 1.0, "MATH": 1.0, "RESEARCH": 0.9, "DECISION_SUPPORT": 0.9, "GENERAL_QA": 0.95,
        "CREATIVE": 0.85, "DOCUMENT": 0.85, "DATA_ANALYSIS": 0.9, "PLANNING": 0.9, "AGENT_TASK": 0.9,
        "WEB_SEARCH": 1.0, "IMAGE_GENERATION": 0.9, "UNCERTAIN": 0.5, "MULTI_INTENT": 0.8
    },
    "gpt-5.1-codex-mini": {
        "CODING": 0.8, "MATH": 0.5, "RESEARCH": 0.55, "DECISION_SUPPORT": 0.55, "GENERAL_QA": 0.65,
        "CREATIVE": 0.6, "DOCUMENT": 0.6, "DATA_ANALYSIS": 0.55, "PLANNING": 0.55, "AGENT_TASK": 0.5,
        "WEB_SEARCH": 1.0, "IMAGE_GENERATION": 0.9, "UNCERTAIN": 0.5, "MULTI_INTENT": 0.5
    },
    "gpt-5.2": {
        "CODING": 0.95, "MATH": 1.0, "RESEARCH": 0.9, "DECISION_SUPPORT": 0.9, "GENERAL_QA": 0.95,
        "CREATIVE": 0.85, "DOCUMENT": 0.85, "DATA_ANALYSIS": 0.9, "PLANNING": 0.9, "AGENT_TASK": 0.9,
        "WEB_SEARCH": 1.0, "IMAGE_GENERATION": 0.9, "UNCERTAIN": 0.5, "MULTI_INTENT": 0.8
    },
    "gpt-5.2-codex": {
        "CODING": 1.0, "MATH": 1.0, "RESEARCH": 0.9, "DECISION_SUPPORT": 0.9, "GENERAL_QA": 0.95,
        "CREATIVE": 0.85, "DOCUMENT": 0.85, "DATA_ANALYSIS": 0.9, "PLANNING": 0.9, "AGENT_TASK": 0.9,
        "WEB_SEARCH": 1.0, "IMAGE_GENERATION": 0.9, "UNCERTAIN": 0.5, "MULTI_INTENT": 0.8
    },
    "gpt-5.3-codex": {
        "CODING": 1.0, "MATH": 1.0, "RESEARCH": 0.9, "DECISION_SUPPORT": 0.9, "GENERAL_QA": 0.95,
        "CREATIVE": 0.85, "DOCUMENT": 0.85, "DATA_ANALYSIS": 0.9, "PLANNING": 0.9, "AGENT_TASK": 0.9,
        "WEB_SEARCH": 1.0, "IMAGE_GENERATION": 0.9, "UNCERTAIN": 0.5, "MULTI_INTENT": 0.8
    },
    "gpt-5.4": {
        "CODING": 0.95, "MATH": 1.0, "RESEARCH": 0.9, "DECISION_SUPPORT": 0.9, "GENERAL_QA": 0.95,
        "CREATIVE": 0.85, "DOCUMENT": 0.85, "DATA_ANALYSIS": 0.9, "PLANNING": 0.9, "AGENT_TASK": 0.9,
        "WEB_SEARCH": 1.0, "IMAGE_GENERATION": 0.9, "UNCERTAIN": 0.5, "MULTI_INTENT": 0.8
    },
    "gpt-5.4-mini": {
        "CODING": 0.55, "MATH": 0.5, "RESEARCH": 0.55, "DECISION_SUPPORT": 0.55, "GENERAL_QA": 0.65,
        "CREATIVE": 0.6, "DOCUMENT": 0.6, "DATA_ANALYSIS": 0.55, "PLANNING": 0.55, "AGENT_TASK": 0.5,
        "WEB_SEARCH": 1.0, "IMAGE_GENERATION": 0.9, "UNCERTAIN": 0.5, "MULTI_INTENT": 0.5
    },
    "gpt-5.4-nano": {
        "CODING": 0.45, "MATH": 0.4, "RESEARCH": 0.5, "DECISION_SUPPORT": 0.45, "GENERAL_QA": 0.55,
        "CREATIVE": 0.5, "DOCUMENT": 0.5, "DATA_ANALYSIS": 0.45, "PLANNING": 0.4, "AGENT_TASK": 0.4,
        "WEB_SEARCH": 1.0, "IMAGE_GENERATION": 0.9, "UNCERTAIN": 0.5, "MULTI_INTENT": 0.5
    },
    "mimo-v2.5": {
        "CODING": 0.45, "MATH": 0.4, "RESEARCH": 0.5, "DECISION_SUPPORT": 0.45, "GENERAL_QA": 0.55,
        "CREATIVE": 0.5, "DOCUMENT": 0.5, "DATA_ANALYSIS": 0.45, "PLANNING": 0.4, "AGENT_TASK": 0.4,
        "WEB_SEARCH": 0.0, "IMAGE_GENERATION": 0.0, "UNCERTAIN": 0.5, "MULTI_INTENT": 0.5
    },
    "mimo-v2.5-pro": {
        "CODING": 0.8, "MATH": 0.8, "RESEARCH": 0.75, "DECISION_SUPPORT": 0.75, "GENERAL_QA": 0.8,
        "CREATIVE": 0.75, "DOCUMENT": 0.75, "DATA_ANALYSIS": 0.75, "PLANNING": 0.75, "AGENT_TASK": 0.7,
        "WEB_SEARCH": 0.0, "IMAGE_GENERATION": 0.0, "UNCERTAIN": 0.5, "MULTI_INTENT": 0.8
    },
    "MiniMax-M2.7-highspeed": {
        "CODING": 0.45, "MATH": 0.4, "RESEARCH": 0.5, "DECISION_SUPPORT": 0.45, "GENERAL_QA": 0.55,
        "CREATIVE": 0.5, "DOCUMENT": 0.5, "DATA_ANALYSIS": 0.45, "PLANNING": 0.4, "AGENT_TASK": 0.4,
        "WEB_SEARCH": 0.0, "IMAGE_GENERATION": 0.0, "UNCERTAIN": 0.5, "MULTI_INTENT": 0.5
    },
    "MiniMax-M3": {
        "CODING": 0.65, "MATH": 0.6, "RESEARCH": 0.7, "DECISION_SUPPORT": 0.65, "GENERAL_QA": 0.7,
        "CREATIVE": 0.65, "DOCUMENT": 0.65, "DATA_ANALYSIS": 0.65, "PLANNING": 0.6, "AGENT_TASK": 0.6,
        "WEB_SEARCH": 0.0, "IMAGE_GENERATION": 0.0, "UNCERTAIN": 0.5, "MULTI_INTENT": 0.5
    },
    "qwen3.6-flash": {
        "CODING": 0.45, "MATH": 0.4, "RESEARCH": 0.5, "DECISION_SUPPORT": 0.45, "GENERAL_QA": 0.55,
        "CREATIVE": 0.5, "DOCUMENT": 0.5, "DATA_ANALYSIS": 0.45, "PLANNING": 0.4, "AGENT_TASK": 0.4,
        "WEB_SEARCH": 0.0, "IMAGE_GENERATION": 0.0, "UNCERTAIN": 0.5, "MULTI_INTENT": 0.5
    },
    "qwen3.6-plus": {
        "CODING": 0.65, "MATH": 0.6, "RESEARCH": 0.7, "DECISION_SUPPORT": 0.65, "GENERAL_QA": 0.7,
        "CREATIVE": 0.65, "DOCUMENT": 0.65, "DATA_ANALYSIS": 0.65, "PLANNING": 0.6, "AGENT_TASK": 0.6,
        "WEB_SEARCH": 0.0, "IMAGE_GENERATION": 0.0, "UNCERTAIN": 0.5, "MULTI_INTENT": 0.5
    },
    "qwen3.7-max": {
        "CODING": 1.0, "MATH": 0.9, "RESEARCH": 0.95, "DECISION_SUPPORT": 0.95, "GENERAL_QA": 0.9,
        "CREATIVE": 0.7, "DOCUMENT": 0.9, "DATA_ANALYSIS": 0.9, "PLANNING": 0.95, "AGENT_TASK": 1.0,
        "WEB_SEARCH": 1.0, "IMAGE_GENERATION": 0.9, "UNCERTAIN": 0.5, "MULTI_INTENT": 0.8
    }
}

