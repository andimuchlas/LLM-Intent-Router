import os
import re
import time
import json
import torch
import numpy as np
import pickle
from predict import predict_orthogonal_heads, get_model_and_tokenizer, is_indonesian, translate_id_to_en
import model_metadata

# Helper for difficulty categorization for ceiling checks
DIFFICULTY_LEVELS = {
    "TRIVIAL": 0,
    "EASY": 1,
    "MEDIUM": 2,
    "HARD": 3,
    "EXPERT": 4
}

def float_to_difficulty_label(d: float) -> str:
    if d <= 20.0:
        return "TRIVIAL"
    elif d <= 40.0:
        return "EASY"
    elif d <= 70.0:
        return "MEDIUM"
    elif d <= 85.0:
        return "HARD"
    return "EXPERT"

def float_to_difficulty_level(d: float) -> int:
    return DIFFICULTY_LEVELS[float_to_difficulty_label(d)]

class IntentRouter:
    def __init__(self, threshold_uncertain=0.70):
        # Warm up the cached model
        get_model_and_tokenizer()
        self.threshold_uncertain = threshold_uncertain
        self.log_dir = "logs"
        os.makedirs(self.log_dir, exist_ok=True)
        self.log_file = os.path.join(self.log_dir, "routing_decisions.jsonl")

    def _apply_pre_rules(self, query: str):
        q_lower = query.lower().strip()

        # --- CODING: Code block (triple backtick) ---
        if "```" in query:
            return ("CODING", "BE", "NONE", 55.0, "reasoning", "PRE_RULE_SIGNAL:code_block")

        # --- CODING: Code syntax at the start of a line ---
        code_syntax_pattern = re.compile(
            r"^\s*(def |func |class |import |from .+ import|package |"
            r"SELECT |INSERT |UPDATE |DELETE |CREATE TABLE|ALTER TABLE)",
            re.MULTILINE | re.IGNORECASE
        )
        if code_syntax_pattern.search(query):
            return ("CODING", "BE", "NONE", 55.0, "reasoning", "PRE_RULE_SIGNAL:code_syntax")

        # --- CREATIVE / IMAGE: Visual generation phrases ---
        image_phrases = [
            "draw me ", "create an image", "create image of", "create a picture",
            "generate a picture", "generate picture", "make an illustration",
            "generate an image", "draw a poster", "create a digital illustration",
            "create photo", "generate photo", "create concept art", "create an icon",
            "create a thumbnail", "create wallpaper"
        ]
        for phrase in image_phrases:
            if phrase in q_lower:
                return ("CREATIVE", "SOCIAL_MEDIA", "IMAGE_GENERATION", 50.0, "reasoning", "PRE_RULE_SIGNAL:image_generation")

        return (None, None, None, None, None, None)

    def _apply_post_rules(self, query: str):
        q_lower = query.lower().strip()

        # --- CODING: Error/debug/implementation keywords ---
        coding_keywords = [
            "fix code", "debug code", "review code", "refactor",
            "traceback", "stacktrace", "stack trace", "stack overflow",
            "syntax error", "runtime error", "compile error", "build error",
            "nullpointerexception", "segmentation fault", "index out of bounds",
            "memory leak", "race condition", "goroutine leak",
            "why error", "why it fails", "why crash",
            "oomkilled", "seq scan", "explain analyze",
            "implement function", "how is the code", "code example",
            "how to implement", "how to create a function",
            "connection pool", "slow query",
        ]
        for kw in coding_keywords:
            if kw in q_lower:
                return ("CODING", "BE", "NONE", 60.0, "reasoning", "POST_RULE_RESCUE:coding_signal")

        # CODING: File extension in technical context
        if re.search(r'\.(py|go|js|ts|java|rs|cpp|c|rb|php|kt|swift)\b', q_lower):
            return ("CODING", "BE", "NONE", 50.0, "reasoning", "POST_RULE_RESCUE:file_extension")

        # --- MATH: Calculation keywords ---
        math_keywords = [
            "calculate ", "what is the result", "calculation", "calculator",
            "integral of", "derivative of", "quadratic equation", "square root of",
            "logarithm", "what percent", "unit conversion",
        ]
        for kw in math_keywords:
            if kw in q_lower:
                return ("MATH", "ALGEBRA_CALCULUS", "NONE", 45.0, "reasoning", "POST_RULE_RESCUE:math_signal")
        # Pure numeric expression
        if re.match(r'^[\d\s\+\-\*\/\^\(\)\.\,\%]+$', query.strip()):
            return ("MATH", "ALGEBRA_CALCULUS", "NONE", 15.0, "instant", "POST_RULE_RESCUE:numeric_expression")

        # --- GENERAL: Temporal / recency keywords (routed to General / Factual QA with Web Search tool) ---
        web_search_keywords = [
            "today", "latest", "current", "this week", "this month",
            "latest news", "latest update", "breaking news",
            "current price", "exchange rate now", "weather today",
            "schedule today", "who won", "match results",
            "latest release", "latest version",
        ]
        for kw in web_search_keywords:
            if kw in q_lower:
                return ("GENERAL", "FACT_LOOKUP", "WEB_SEARCH", 15.0, "reasoning", "POST_RULE_RESCUE:temporal_signal")

        # --- DOCUMENT: Document creation keywords ---
        document_keywords = [
            "create document", "make document", "create draft", "make draft",
            "create template", "make template", "postmortem", "post-mortem",
            "technical design document", " rfc ", "rfc migration",
            " sop ", "standard operating procedure", "create report",
            "make report", "official report", "migration proposal",
            "create proposal", "official document",
        ]
        for kw in document_keywords:
            if kw in q_lower:
                return ("DOCUMENT", "DRAFT_FORMAL", "NONE", 50.0, "instant", "POST_RULE_RESCUE:document_signal")

        # --- BUSINESS: Analytical / strategic opinion keywords ---
        business_keywords = [
            "architecture evaluation", "architecture analysis", "do you think",
            "opinion on architecture", "is it worth it", "suitable to use",
            "architecturally better", "comparison between", "compare architecture",
            "when is it worth it", "when should we use", "pros and cons",
            "is it still viable", "tradeoff", "trade-off", "trade off",
            "event sourcing", "cqrs", "eventual consistency",
            "relational database", "vector database", "graph database",
        ]
        for kw in business_keywords:
            if kw in q_lower:
                return ("BUSINESS", "STRATEGY", "NONE", 65.0, "reasoning", "POST_RULE_RESCUE:business_signal")

        return (None, None, None, None, None, None)

    def get_model_cost(self, model_name: str) -> float:
        m_caps = model_metadata.MODEL_CAPABILITIES.get(model_name, {})
        cost = m_caps.get("cost_index", 0.0)
        if cost <= 0.0:
            m_max_diff = m_caps.get("max_difficulty", "MEDIUM")
            diff_defaults = {
                "TRIVIAL": 0.1,
                "EASY": 0.3,
                "MEDIUM": 0.7,
                "HARD": 2.0,
                "EXPERT": 5.0
            }
            cost = diff_defaults.get(m_max_diff, 1.0)
        return cost

    def derive_capabilities(self, topic: str, sub_topic, attachments: dict = None) -> dict:
        reqs = {
            "vision": False,
            "image_generation": False,
            "web_search": False,
            "code_execution": False,
            "document_parse": False
        }
        
        if attachments:
            if attachments.get("images"):
                reqs["vision"] = True
            if attachments.get("files"):
                reqs["document_parse"] = True
                
        sub_topics = [sub_topic] if isinstance(sub_topic, str) else sub_topic
        
        for sub in sub_topics:
            if sub == "EXTRACT":
                reqs["document_parse"] = True
            elif sub in ["FE", "BE", "DATABASE", "DEVOPS", "ARCH", "EMBEDDED", "GAME_DEV", "TEST"]:
                reqs["code_execution"] = True
            
        return reqs

    def score_model_with_details(self, model_name: str, model_caps: dict, topic: str, sub_topic, difficulty: float, mode_selection: str, eligible_caps_list: list) -> dict:
        costs = [m.get("cost_index", 0.0) for m in eligible_caps_list]
        min_cost = min(costs) if costs else 0.0
        max_cost = max(costs) if costs else 0.0
        
        cost = model_caps.get("cost_index", 0.0)
        if max_cost > min_cost:
            cost_score = 1.0 - ((cost - min_cost) / (max_cost - min_cost))
        else:
            cost_score = 1.0
            
        # Component 2: Topic affinity
        affinity_matrix = model_metadata.MODEL_TASK_AFFINITY.get(model_name, {})
        sub_topic_val = sub_topic[0] if isinstance(sub_topic, list) and sub_topic else sub_topic
        affinity_score = affinity_matrix.get(topic, affinity_matrix.get(sub_topic_val, 0.5))
        
        # Component 3: Difficulty headroom (sweet spot with V2 clamped formula)
        m_max_diff = model_caps.get("max_difficulty", "MEDIUM")
        ceilings = {"TRIVIAL": 20.0, "EASY": 40.0, "MEDIUM": 70.0, "HARD": 85.0, "EXPERT": 100.0}
        floors = {"TRIVIAL": 0.0, "EASY": 21.0, "MEDIUM": 41.0, "HARD": 71.0, "EXPERT": 86.0}
        
        model_ceiling = ceilings.get(m_max_diff, 70.0)
        model_floor = floors.get(m_max_diff, 41.0)
        
        raw_headroom = 1.0 - max(0.0, (difficulty - model_ceiling) / 20.0) * 2.0 - max(0.0, (model_floor - difficulty) / 30.0)
        headroom_score = max(0.0, min(1.0, raw_headroom))
        
        # Component 4: Mode Selection fit
        opt_modes = model_caps.get("optimal_execution_modes", ["DIRECT", "DIRECT_ANSWER"])
        mapped_modes = []
        for m in opt_modes:
            m_upper = m.upper()
            if m_upper in ["DIRECT", "DIRECT_ANSWER"]:
                mapped_modes.append("instant")
            elif m_upper in ["REASONING", "TOOL_ASSISTED"]:
                mapped_modes.append("reasoning")
            elif m_upper in ["MULTI_STEP", "AGENTIC"]:
                mapped_modes.append("agentic")
                
        is_fit = mode_selection in mapped_modes
        execution_score = 1.0 if is_fit else 0.5
        
        total_score = (
            0.35 * cost_score +
            0.30 * affinity_score +
            0.20 * headroom_score +
            0.15 * execution_score
        )
        
        return {
            "cost_score": cost_score,
            "affinity_score": affinity_score,
            "headroom_score": headroom_score,
            "execution_score": execution_score,
            "total_score": total_score
        }

    def select_cheapest_model(self, reqs: dict, difficulty: float, topic: str = None, sub_topic: str = None, mode_selection: str = None) -> str:
        if not topic:
            topic = "GENERAL_QA"
        if not sub_topic:
            sub_topic = "QA_ANSWER"
        if not mode_selection:
            mode_selection = "instant"
            
        req_diff_level = float_to_difficulty_level(difficulty)
        
        eligible = []
        for m_name, m_caps in model_metadata.MODEL_CAPABILITIES.items():
            match = True
            for cap, required in reqs.items():
                if required and not m_caps.get(cap, False):
                    match = False
                    break
            if not match:
                continue
                
            m_max_diff = m_caps.get("max_difficulty", "MEDIUM")
            m_diff_level = DIFFICULTY_LEVELS.get(m_max_diff, 2)
            if m_diff_level < req_diff_level:
                continue
                
            eligible.append((m_name, m_caps))
            
        if not eligible:
            self.last_routing_reasoning = "No eligible models found. Selected fallback: gpt-3.5-turbo."
            return "gpt-3.5-turbo"
            
        eligible_caps_list = [caps for name, caps in eligible]
        scores = {}
        scored_candidates = []
        for m_name, m_caps in eligible:
            details = self.score_model_with_details(m_name, m_caps, topic, sub_topic, difficulty, mode_selection, eligible_caps_list)
            scores[m_name] = details["total_score"]
            scored_candidates.append((m_name, m_caps, details))
            
        scored_candidates.sort(key=lambda x: x[2]["total_score"], reverse=True)
        
        reasoning_details = []
        reasoning_details.append(f"Query difficulty = {difficulty:.2f} ({float_to_difficulty_label(difficulty)}), topic = {topic}, mode_selection = {mode_selection}")
        reasoning_details.append(f"Eligible models count = {len(eligible)}")
        reasoning_details.append("Detailed Scores breakdown for Top 5 candidates:")
        for rank, (m_name, m_caps, details) in enumerate(scored_candidates[:5], 1):
            formula = (
                f"     * Formula calculation:\n"
                f"       Total = 0.35 * (cost_score) + 0.30 * (affinity_score) + 0.20 * (headroom_score) + 0.15 * (execution_score)\n"
                f"       Total = 0.35 * ({details['cost_score']:.4f}) + 0.30 * ({details['affinity_score']:.4f}) + 0.20 * ({details['headroom_score']:.4f}) + 0.15 * ({details['execution_score']:.4f})\n"
                f"       Total = {details['total_score']:.4f}"
            )
            reasoning_details.append(
                f"  {rank}. {m_name} (Total Score: {details['total_score']:.4f})\n"
                f"     * Cost score   : {details['cost_score']:.4f} (Raw Cost: {m_caps.get('cost_index', 0.0):.2f}, weight: 0.35)\n"
                f"     * Affinity     : {details['affinity_score']:.4f} (weight: 0.30)\n"
                f"     * Headroom     : {details['headroom_score']:.4f} (Max Diff: {m_caps.get('max_difficulty')}, weight: 0.20)\n"
                f"     * Execution fit: {details['execution_score']:.4f} (weight: 0.15)\n"
                f"{formula}"
            )
            
        self.last_routing_reasoning = "\n".join(reasoning_details)
        return max(scores, key=scores.get)

    def route_query(self, query: str, attachments: dict = None):
        start_time = time.time()
        self.last_routing_reasoning = ""
        
        # Translate query if it is in Indonesian
        if is_indonesian(query):
            query = translate_id_to_en(query)
        
        # --- Step 1: Pre-routing rules ---
        pre_topic, pre_sub_topic, pre_tool, pre_diff, pre_mode, pre_strategy = self._apply_pre_rules(query)
        if pre_topic:
            caps = self.derive_capabilities(pre_topic, pre_sub_topic, attachments)
            routed_model = self.select_cheapest_model(caps, pre_diff, topic=pre_topic, sub_topic=pre_sub_topic, mode_selection=pre_mode)
            decision = {
                "schema_version": "2.0",
                "query": query,
                "topic": pre_topic,
                "sub_topic": [pre_sub_topic],
                "skill_req": [pre_tool],
                "difficulty": pre_diff,
                "difficulty_confidence": 1.0,
                "mode_selection": pre_mode,
                "confidence": 1.0,
                "routing_strategy": pre_strategy,
                "routed_model": routed_model,
                "routed_model_cost": self.get_model_cost(routed_model),
                "required_capabilities": [c for c, req in caps.items() if req],
                "selection_reasoning": self.last_routing_reasoning
            }
            self._log_decision(decision, start_time)
            return decision

        # --- Step 2: Run model inference ---
        res = predict_orthogonal_heads(query)
        probs = np.array(res["sub_topic_probs"])

        _, _, label_encoders, _ = get_model_and_tokenizer()
        sub_topic_encoder = label_encoders["sub_topic"]

        top_indices = np.argsort(probs)[::-1][:2]
        p_top1, p_top2 = probs[top_indices[0]], probs[top_indices[1]]

        sub_topic_top1 = sub_topic_encoder.classes_[top_indices[0]]
        sub_topic_top2 = sub_topic_encoder.classes_[top_indices[1]]

        confidence = res["topic_confidence"]

        # --- Step 3: Uncertainty check (V2 flow) ---
        if confidence < self.threshold_uncertain:
            post_topic, post_sub_topic, post_tool, post_diff, post_mode, post_strategy = self._apply_post_rules(query)
            if post_topic:
                caps = self.derive_capabilities(post_topic, post_sub_topic, attachments)
                routed_model = self.select_cheapest_model(caps, post_diff, topic=post_topic, sub_topic=post_sub_topic, mode_selection=post_mode)
                decision = {
                    "schema_version": "2.0",
                    "query": query,
                    "topic": post_topic,
                    "sub_topic": [post_sub_topic],
                    "skill_req": [post_tool],
                    "difficulty": post_diff,
                    "difficulty_confidence": 1.0,
                    "mode_selection": post_mode,
                    "confidence": float(confidence),
                    "routing_strategy": post_strategy,
                    "routed_model": routed_model,
                    "routed_model_cost": self.get_model_cost(routed_model),
                    "required_capabilities": [c for c, req in caps.items() if req],
                    "top_predictions": [(sub_topic_encoder.classes_[i], float(probs[i])) for i in top_indices],
                    "selection_reasoning": self.last_routing_reasoning
                }
                self._log_decision(decision, start_time)
                return decision
            
            # No rescue possible — return UNCERTAIN
            caps = self.derive_capabilities("UNCERTAIN", "UNCERTAIN", attachments)
            routed_model = self.select_cheapest_model(caps, 50.0, topic="UNCERTAIN", sub_topic="UNCERTAIN", mode_selection="instant")
            decision = {
                "schema_version": "2.0",
                "query": query,
                "topic": "UNCERTAIN",
                "sub_topic": ["UNCERTAIN"],
                "skill_req": ["NONE"],
                "difficulty": 50.0,
                "difficulty_confidence": 1.0,
                "mode_selection": "instant",
                "confidence": float(confidence),
                "routing_strategy": "UNCERTAIN_FALLBACK",
                "routed_model": routed_model,
                "routed_model_cost": self.get_model_cost(routed_model),
                "required_capabilities": [c for c, req in caps.items() if req],
                "top_predictions": [(sub_topic_encoder.classes_[i], float(probs[i])) for i in top_indices],
                "selection_reasoning": self.last_routing_reasoning
            }
            self._log_decision(decision, start_time)
            return decision

        # --- Step 4: Multi-Intent check ---
        gap = p_top1 - p_top2
        if p_top1 > 0.50 and p_top2 > 0.30 and gap < 0.15:
            # Under MULTI_INTENT: difficulty = max, mode = highest severity priority
            difficulty_val = res["difficulty"]
            mode_sel = res["mode_selection"]
            
            caps = self.derive_capabilities(res["topic"], "MULTI_INTENT", attachments)
            routed_model = self.select_cheapest_model(caps, difficulty_val, topic=res["topic"], sub_topic="MULTI_INTENT", mode_selection=mode_sel)
            decision = {
                "schema_version": "2.0",
                "query": query,
                "topic": res["topic"],
                "sub_topic": ["MULTI_INTENT"],
                "skill_req": res["skill_req"],
                "difficulty": difficulty_val,
                "difficulty_confidence": float(res["difficulty_confidence"]),
                "mode_selection": mode_sel,
                "intents_detected": [sub_topic_top1, sub_topic_top2],
                "confidence": float(confidence),
                "routing_strategy": f"MULTI_INTENT_DETECTED (Gap: {gap:.4f})",
                "routed_model": routed_model,
                "routed_model_cost": self.get_model_cost(routed_model),
                "required_capabilities": [c for c, req in caps.items() if req],
                "fallback_action": "UNCERTAIN_FALLBACK",
                "top_predictions": [(sub_topic_top1, float(p_top1)), (sub_topic_top2, float(p_top2))],
                "selection_reasoning": self.last_routing_reasoning
            }
            self._log_decision(decision, start_time)
            return decision

        # --- Step 5: Direct route ---
        topic = res["topic"]
        sub_topic = res["sub_topic"]
        from training.generators.common import VALID_SUBTASKS
        
        found_parent = None
        first_sub_topic = sub_topic[0] if isinstance(sub_topic, list) and sub_topic else sub_topic
        for parent_task, subtasks in VALID_SUBTASKS.items():
            if first_sub_topic in subtasks:
                found_parent = parent_task
                break
                
        if found_parent and found_parent != topic:
            topic = found_parent
            
        caps = self.derive_capabilities(topic, sub_topic, attachments)
        routed_model = self.select_cheapest_model(caps, res["difficulty"], topic=topic, sub_topic=sub_topic, mode_selection=res["mode_selection"])
        
        decision = {
            "schema_version": "2.0",
            "query": query,
            "topic": topic,
            "sub_topic": sub_topic,
            "skill_req": res["skill_req"],
            "difficulty": res["difficulty"],
            "difficulty_confidence": float(res["difficulty_confidence"]),
            "mode_selection": res["mode_selection"],
            "confidence": float(confidence),
            "routing_strategy": "MODEL_DIRECT",
            "routed_model": routed_model,
            "routed_model_cost": self.get_model_cost(routed_model),
            "required_capabilities": [c for c, req in caps.items() if req],
            "selection_reasoning": self.last_routing_reasoning
        }
        self._log_decision(decision, start_time)
        return decision

    def _log_decision(self, decision, start_time):
        latency_ms = (time.time() - start_time) * 1000.0
        log_entry = {
            "query": decision.get("query"),
            "topic": decision.get("topic"),
            "sub_topic": decision.get("sub_topic"),
            "skill_req": decision.get("skill_req"),
            "difficulty": decision.get("difficulty"),
            "mode_selection": decision.get("mode_selection"),
            "routing_strategy": decision.get("routing_strategy"),
            "routed_model": decision.get("routed_model"),
            "confidence": decision.get("confidence"),
            "latency_ms": latency_ms
        }
        try:
            with open(self.log_file, "a", encoding="utf-8") as f:
                f.write(json.dumps(log_entry) + "\n")
        except Exception as e:
            print(f"Failed to log decision: {e}")

    def execute_routed_query(self, query: str, attachments: dict = None):
        """
        Executes query routing with dynamic fallback and circuit breaker logic.
        """
        decision = self.route_query(query, attachments)
        model = decision.get("routed_model")
        
        # Simulate downstream execution with timeout and retries
        max_retries = 1
        timeout = 3.0
        
        print(f"[EXECUTION] Query routed to {model}. Executing with {timeout}s timeout...")
        for attempt in range(max_retries + 1):
            try:
                # Simulate request execution
                # (For demonstration, we mock success. In real code, call API here)
                success = True
                if success:
                    print(f"[EXECUTION] Successful response from {model}")
                    return decision
            except Exception as e:
                print(f"[EXECUTION] Attempt {attempt + 1} failed for {model}: {e}")
                
        # If execution fails, perform fallback to tier below (cost_tier - 1)
        print(f"[EXECUTION] Downstream model {model} failed. Commencing fallback rescue...")
        cost_tier = self.get_model_cost(model)
        
        fallback_candidates = []
        for m_name, m_caps in model_metadata.MODEL_CAPABILITIES.items():
            if m_caps.get("cost_index", 0.0) < cost_tier:
                fallback_candidates.append((m_name, m_caps.get("cost_index", 0.0)))
                
        if fallback_candidates:
            fallback_candidates.sort(key=lambda x: x[1], reverse=True)
            fallback_model = fallback_candidates[0][0]
            print(f"[EXECUTION] Falling back to next tier model: {fallback_model}")
            decision["routed_model"] = fallback_model
            decision["routing_strategy"] = "FALLBACK_RESCUE"
            return decision
            
        decision["routed_model"] = "NONE"
        decision["routing_strategy"] = "FALLBACK_ERROR"
        decision["error_code"] = 503
        print("[EXECUTION] [ERROR 503] All eligible routing tiers unavailable.")
        return decision

def main():
    print("====================================================")
    print("      PRODUCTION MULTI-TASK INTENT ROUTER CLI")
    print("====================================================\n")

    version_path = os.path.join(os.path.dirname(__file__), "VERSION")
    if os.path.exists(version_path):
        with open(version_path, "r") as f:
            version = f.read().strip()
    else:
        version = "v15"

    print(f"Initializing router with active model version: {version}...")
    router = IntentRouter(threshold_uncertain=0.70)

    test_prompts = [
        "calculate 12 percent of 1500 please",
        "create an image of a cyberpunk city filled with drones",
        "```python\nprint('hello world')\n```",
        "I am evaluating whether we need to implement CQRS architecturally",
        "latest news about SpaceX Starship today",
        "create a postmortem draft for yesterday's server down incident",
        "review the latest Personal Data Protection law",
        "design a concrete bridge with a structural load of 50 tons",
        "explain the symptoms of diabetes mellitus",
        "create a short story about the adventure of an astronaut cat",
        "please help me create a REST API backend architecture and a PostgreSQL database schema design for an e-commerce platform",
        "read this monthly sales data PDF file, search for the latest competitor news on the internet, and then create a chart visualization image",
        "please review my python API code, and then run its test script while loading the server log docx file to search for security vulnerabilities",
    ]

    print("\n--- Running Sanity Test on Edge Prompts ---")
    for prompt in test_prompts:
        res = router.route_query(prompt)
        print(f"Prompt: \"{prompt[:80]}\"")
        print(f"  -> Topic      : {res.get('topic')} (Conf: {res.get('confidence', 0.0):.4f})")
        print(f"  -> Sub-topic  : {res.get('sub_topic')}")
        print(f"  -> Routed LLM : {res.get('routed_model')} (Cost Index: {res.get('routed_model_cost', 0.0):.2f})")
        print(f"  -> Skill Req  : {res.get('skill_req')}")
        print(f"  -> Difficulty : {res.get('difficulty'):.2f} ({float_to_difficulty_label(res.get('difficulty'))})")
        print(f"  -> Mode Sel.  : {res.get('mode_selection')}")
        print(f"  -> Strategy   : {res.get('routing_strategy')}")
        if "intents_detected" in res:
            print(f"  -> Detected   : {res['intents_detected']}")
        print(f"  -> Selection Reasoning:\n{res.get('selection_reasoning')}")
        print("-" * 60)

    # Interactive loop
    print("\nInteractive Mode Active. Type your prompt below to test classification.")
    print("Press Enter without typing anything to quit.\n")

    while True:
        try:
            query = input("Enter prompt: ").strip()
            if not query:
                print("Exiting interactive CLI...")
                break

            res = router.route_query(query)
            print("\nRESULT:")
            print(f"  Query      : \"{res['query']}\"")
            print(f"  Topic      : \033[92m{res['topic']}\033[0m (Conf: {res.get('confidence', 0.0):.4f})")
            print(f"  Sub-topic  : {res.get('sub_topic')}")
            print(f"  Routed LLM : \033[96m{res.get('routed_model')}\033[0m (Cost Index: {res.get('routed_model_cost', 0.0):.2f})")
            print(f"  Skill Req  : {res.get('skill_req')}")
            print(f"  Difficulty : {res.get('difficulty'):.2f} ({float_to_difficulty_label(res.get('difficulty'))})")
            print(f"  Mode Sel.  : {res.get('mode_selection')}")
            print(f"  Strategy   : {res['routing_strategy']}")
            if "intents_detected" in res:
                print(f"  Intents    : {res['intents_detected']}")
                print(f"  Fallback   : {res['fallback_action']}")
            if "top_predictions" in res:
                print(f"  Top preds  : {res['top_predictions']}")
            print(f"  Selection Reasoning:\n{res.get('selection_reasoning')}")
            print("-" * 50 + "\n")
        except KeyboardInterrupt:
            print("\nExiting interactive CLI...")
            break
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    main()
