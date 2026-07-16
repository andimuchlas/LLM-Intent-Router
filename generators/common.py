import random

VALID_SUBTASKS = {
    "CODING": ["FE", "BE", "DATABASE", "DEVOPS", "ARCH", "SECURITY", "MOBILE", "EMBEDDED", "GAME_DEV", "TEST", "SCRIPTS", "REVIEW"],
    "DATA": ["ML_MODELING", "MLOPS", "DATA_ENGINEERING", "STATISTICS", "VISUALIZATION", "DATA_CLEANING", "FEATURE_ENG"],
    "MATH": ["ALGEBRA_CALCULUS", "DISCRETE_MATH", "PROBABILITY", "FORMULA_PROOF", "SCIENTIFIC_THEORY"],
    "BUSINESS": ["STRATEGY", "FINANCE", "MARKETING", "SALES", "HR", "PRODUCT_MGMT", "OPERATIONS", "CUSTOMER_SUPPORT", "STARTUP"],
    "LEGAL": ["CONTRACT_DRAFT", "CONTRACT_REVIEW", "COMPLIANCE", "IP", "LABOR_LAW"],
    "CREATIVE": ["STORY_SCRIPT", "POETRY", "BLOG_ARTICLE", "COPYWRITING", "SOCIAL_MEDIA", "PROFESSIONAL_EMAIL", "GAME_NARRATIVE"],
    "DOCUMENT": ["SUMMARIZE", "EXTRACT", "DRAFT_FORMAL", "REVIEW_DOC", "FORMATTING", "TRANSCRIPTION", "TRANSLATION"],
    "EDUCATION": ["EXPLAIN_CONCEPT", "QUIZ_GENERATE", "CURRICULUM", "TUTORING", "FLASHCARD"],
    "HEALTH": ["MEDICAL_INFO", "NUTRITION", "MENTAL_HEALTH", "FITNESS", "MEDICATION"],
    "GENERAL": ["CHITCHAT", "FACT_LOOKUP", "ADVICE", "CAREER", "RESEARCH_GENERAL", "NEWS_CURRENT"]
}

EXECUTION_BY_SUBTASK = {
    # CODING
    "FE": "DIRECT_ANSWER", "BE": "DIRECT_ANSWER", "DATABASE": "DIRECT_ANSWER", "DEVOPS": "REASONING",
    "ARCH": "REASONING", "SECURITY": "REASONING", "MOBILE": "DIRECT_ANSWER", "EMBEDDED": "REASONING",
    "GAME_DEV": "DIRECT_ANSWER", "TEST": "REASONING", "SCRIPTS": "DIRECT_ANSWER", "REVIEW": "REASONING",
    # DATA
    "ML_MODELING": "REASONING", "MLOPS": "REASONING", "DATA_ENGINEERING": "REASONING", "STATISTICS": "REASONING",
    "VISUALIZATION": "DIRECT_ANSWER", "DATA_CLEANING": "REASONING", "FEATURE_ENG": "REASONING",
    # MATH
    "ALGEBRA_CALCULUS": "REASONING", "DISCRETE_MATH": "REASONING", "PROBABILITY": "REASONING",
    "FORMULA_PROOF": "REASONING", "SCIENTIFIC_THEORY": "REASONING",
    # BUSINESS
    "STRATEGY": "REASONING", "FINANCE": "REASONING", "MARKETING": "DIRECT_ANSWER", "SALES": "DIRECT_ANSWER",
    "HR": "DIRECT_ANSWER", "PRODUCT_MGMT": "REASONING", "OPERATIONS": "REASONING", "CUSTOMER_SUPPORT": "DIRECT_ANSWER",
    "STARTUP": "REASONING",
    # LEGAL
    "CONTRACT_DRAFT": "DIRECT_ANSWER", "CONTRACT_REVIEW": "REASONING", "COMPLIANCE": "REASONING",
    "IP": "REASONING", "LABOR_LAW": "REASONING",
    # CREATIVE
    "STORY_SCRIPT": "DIRECT_ANSWER", "POETRY": "DIRECT_ANSWER", "BLOG_ARTICLE": "DIRECT_ANSWER",
    "COPYWRITING": "DIRECT_ANSWER", "SOCIAL_MEDIA": "DIRECT_ANSWER", "PROFESSIONAL_EMAIL": "DIRECT_ANSWER",
    "GAME_NARRATIVE": "DIRECT_ANSWER",
    # DOCUMENT
    "SUMMARIZE": "DIRECT_ANSWER", "EXTRACT": "TOOL_ASSISTED", "DRAFT_FORMAL": "DIRECT_ANSWER",
    "REVIEW_DOC": "DIRECT_ANSWER", "FORMATTING": "DIRECT_ANSWER", "TRANSCRIPTION": "DIRECT_ANSWER",
    "TRANSLATION": "DIRECT_ANSWER",
    # EDUCATION
    "EXPLAIN_CONCEPT": "DIRECT_ANSWER", "QUIZ_GENERATE": "DIRECT_ANSWER", "CURRICULUM": "REASONING",
    "TUTORING": "DIRECT_ANSWER", "FLASHCARD": "DIRECT_ANSWER",
    # HEALTH
    "MEDICAL_INFO": "DIRECT_ANSWER", "NUTRITION": "DIRECT_ANSWER", "MENTAL_HEALTH": "DIRECT_ANSWER",
    "FITNESS": "DIRECT_ANSWER", "MEDICATION": "DIRECT_ANSWER",
    # GENERAL
    "CHITCHAT": "DIRECT_ANSWER", "FACT_LOOKUP": "DIRECT_ANSWER", "ADVICE": "DIRECT_ANSWER",
    "CAREER": "DIRECT_ANSWER", "RESEARCH_GENERAL": "REASONING", "NEWS_CURRENT": "TOOL_ASSISTED"
}

TOOL_BY_SUBTASK = {
    # CODING
    "FE": "NONE", "BE": "NONE", "DATABASE": "NONE", "DEVOPS": "NONE", "ARCH": "NONE", "SECURITY": "NONE",
    "MOBILE": "NONE", "EMBEDDED": "NONE", "GAME_DEV": "NONE", "TEST": "NONE", "SCRIPTS": "NONE", "REVIEW": "NONE",
    # DATA
    "ML_MODELING": "NONE", "MLOPS": "NONE", "DATA_ENGINEERING": "NONE", "STATISTICS": "NONE",
    "VISUALIZATION": "NONE", "DATA_CLEANING": "NONE", "FEATURE_ENG": "NONE",
    # MATH
    "ALGEBRA_CALCULUS": "NONE", "DISCRETE_MATH": "NONE", "PROBABILITY": "NONE", "FORMULA_PROOF": "NONE",
    "SCIENTIFIC_THEORY": "NONE",
    # BUSINESS
    "STRATEGY": "NONE", "FINANCE": "NONE", "MARKETING": "NONE", "SALES": "NONE", "HR": "NONE",
    "PRODUCT_MGMT": "NONE", "OPERATIONS": "NONE", "CUSTOMER_SUPPORT": "NONE", "STARTUP": "NONE",
    # LEGAL
    "CONTRACT_DRAFT": "NONE", "CONTRACT_REVIEW": "NONE", "COMPLIANCE": "NONE", "IP": "NONE", "LABOR_LAW": "NONE",
    # CREATIVE
    "STORY_SCRIPT": "NONE", "POETRY": "NONE", "BLOG_ARTICLE": "NONE", "COPYWRITING": "NONE", "SOCIAL_MEDIA": "NONE",
    "PROFESSIONAL_EMAIL": "NONE", "GAME_NARRATIVE": "NONE",
    # DOCUMENT
    "SUMMARIZE": "NONE", "EXTRACT": "DOCUMENT_PARSE", "DRAFT_FORMAL": "NONE", "REVIEW_DOC": "NONE",
    "FORMATTING": "NONE", "TRANSCRIPTION": "NONE", "TRANSLATION": "NONE",
    # EDUCATION
    "EXPLAIN_CONCEPT": "NONE", "QUIZ_GENERATE": "NONE", "CURRICULUM": "NONE", "TUTORING": "NONE",
    "FLASHCARD": "NONE",
    # HEALTH
    "MEDICAL_INFO": "NONE", "NUTRITION": "NONE", "MENTAL_HEALTH": "NONE", "FITNESS": "NONE",
    "MEDICATION": "NONE",
    # GENERAL
    "CHITCHAT": "NONE", "FACT_LOOKUP": "NONE", "ADVICE": "NONE", "CAREER": "NONE", "RESEARCH_GENERAL": "NONE",
    "NEWS_CURRENT": "WEB_SEARCH"
}

suffixes_id = ["", " dong", " cuy", " sih", " gan", " bray", " woy", " ya", " tolong", " pls", " dlu"]
prefixes_id = ["", "bantu ", "tolong ", "coba ", "bisa tulisin ", "bagaimana ", "gua pengen ", "gw mau "]

suffixes_en = ["", " please", " thanks", " asap", " urgently", " now", " for me"]
prefixes_en = ["", "please ", "can you ", "help me to ", "how to ", "I want to ", "try to "]

prefixes_clean = ["bantu", "tolong", "coba", "bisa tulisin", "bagaimana", "gua pengen", "gw mau", "gua", "gw", "bisa"]
suffixes_clean = ["cuy", "dong", "sih", "gan", "bray", "woy", "ya", "pls", "dlu", "tolong"]

prefixes_clean_en = ["please", "can", "you", "help", "me", "to", "how", "i", "want", "try"]
suffixes_clean_en = ["please", "thanks", "asap", "urgently", "now", "for", "me"]

def get_base_prompt(prompt):
    p = prompt.lower().strip("?,.!")
    words = p.split()
    while words and words[0] in prefixes_clean:
        words.pop(0)
    while words and words[-1] in suffixes_clean:
        words.pop()
    while words and words[0] in prefixes_clean_en:
        words.pop(0)
    while words and words[-1] in suffixes_clean_en:
        words.pop()
    return " ".join(words)

def apply_style(prompt, lang="en"):
    lower_prompt = prompt.lower().strip()
    
    if lang == "en":
        pref = random.choice(prefixes_en)
        suf = random.choice(suffixes_en)
        # Apply prefix cleanly
        if pref and not lower_prompt.startswith(pref.strip()):
            prompt_with_pref = f"{pref}{prompt[0].lower()}{prompt[1:]}"
        else:
            prompt_with_pref = prompt
        return f"{prompt_with_pref}{suf}".strip()

    forbidden_prefixes = set()
    
    # Block double command prefixes
    if lower_prompt.startswith("tolong"):
        forbidden_prefixes.update(["tolong ", "bantu ", "gua pengen ", "gw mau "])
    if lower_prompt.startswith("bantu"):
        forbidden_prefixes.update(["tolong ", "bantu ", "bisa tulisin "])
    if lower_prompt.startswith("buat") or lower_prompt.startswith("tulis") or lower_prompt.startswith("susun"):
        forbidden_prefixes.update(["bisa tulisin "])
    if lower_prompt.startswith("bagaimana") or lower_prompt.startswith("gimana"):
        forbidden_prefixes.update(["bagaimana ", "bantu "])
        
    # Block questions/explanations from getting how-to command verbs
    if lower_prompt.startswith("jelaskan") or lower_prompt.startswith("terangkan") or lower_prompt.startswith("apa itu"):
        forbidden_prefixes.update(["bagaimana ", "gua pengen ", "gw mau ", "bisa tulisin "])
        
    # Block request questions from getting double request keywords
    if lower_prompt.startswith("bisa tolong") or lower_prompt.startswith("bisa bantu"):
        forbidden_prefixes.update(["bagaimana ", "gua pengen ", "gw mau ", "coba ", "tolong ", "bantu ", "bisa tulisin "])
        
    allowed_prefixes = [p for p in prefixes_id if p not in forbidden_prefixes]
    pref = random.choice(allowed_prefixes) if allowed_prefixes else ""
    suf = random.choice(suffixes_id)
    
    prompt_with_pref = f"{pref}{prompt[0].lower()}{prompt[1:]}" if (pref and not prompt.startswith(pref.strip())) else prompt
    final_prompt = f"{prompt_with_pref}{suf}".strip()
    return final_prompt


MAX_SUBTOPIC_LABELS = 3

def assign_skills(prompt, topic, sub_topics):
    """
    Determine a list of skill_req based on context-aware rules: keyword matches + topic/sub-topic context.
    """
    skills = []
    p_lower = prompt.lower()
    words = set(p_lower.split())
    
    # 0. Inherit skills from TOOL_BY_SUBTASK automatically
    for s in sub_topics:
        tool = TOOL_BY_SUBTASK.get(s)
        if tool and tool != "NONE":
            skills.append(tool)
    
    # 1. WEB_SEARCH: search for current info or explicit search terms
    # Ensure it's not database query search or file search
    search_keywords = ["googling", "search internet", "browse internet", "latest news", "breaking news", "current price", "exchange rate", "weather today"]
    if any(phrase in p_lower for phrase in search_keywords) or ("internet" in words and "search" in words) or ("news" in words and ("latest" in words or "today" in words)):
        if not any(k in p_lower for k in ["database", "db", "tabel", "file", "pdf", "excel", "csv"]):
            skills.append("WEB_SEARCH")
            
    # 2. VISION: analyzing/viewing image input
    vision_keywords = ["view image", "analyze photo", "analyze image", "read image", "parse image", "describe image", "describe photo", "image below"]
    if any(phrase in p_lower for phrase in vision_keywords):
        skills.append("VISION")
        
    # 3. IMAGE_GENERATION: generating a brand new image
    image_keywords = ["create image", "make image", "generate image", "generate an image", "draw an image", "create a picture", "draw a picture", "create an illustration"]
    is_diagram = any(x in p_lower for x in ["diagram", "flowchart", "schema", "database", "architecture", "wireframe", "mockup"])
    if any(phrase in p_lower for phrase in image_keywords) or (("draw" in words or "paint" in words or "illustrate" in words) and not is_diagram):
        if "VISION" not in skills:
            skills.append("IMAGE_GENERATION")
            
    # 4. CODE_EXECUTION: running/testing code sandbox
    if topic == "CODING" or any(s in sub_topics for s in ["SCRIPTS", "TEST", "BE"]):
        code_exec_keywords = ["run code", "execute code", "run the code", "test code", "run test", "execute script", "compiler"]
        if any(phrase in p_lower for phrase in code_exec_keywords) or ("execute" in words and "script" in words) or ("run" in words and "test" in words):
            skills.append("CODE_EXECUTION")
            
    # 5. DOCUMENT_PARSE: parsing file attachments
    doc_keywords = ["read file", "parse file", "parse pdf", "extract excel", "extract table", "docx content", "docx file", "read document", "file attachment"]
    if any(phrase in p_lower for phrase in doc_keywords):
        skills.append("DOCUMENT_PARSE")
        
    # 6. RAG: knowledge retrieval
    rag_keywords = ["knowledge base", "internal documents", "internal doc", "search in kb", "retrieve from kb"]
    if any(phrase in p_lower for phrase in rag_keywords):
        skills.append("RAG")
        
    # 7. API_CALL: external service integrations
    api_keywords = ["call api", "trigger api", "invoke api", "request api", "hit endpoint", "service integration", "integrate service"]
    if any(phrase in p_lower for phrase in api_keywords) or "webhook" in words:
        skills.append("API_CALL")
        
    if not skills:
        skills.append("NONE")
        
    return list(set(skills))

