import random
from generators.common import apply_style, EXECUTION_BY_SUBTASK, TOOL_BY_SUBTASK

def generate(target_count=250):
    samples = []
    
    decisions = [
        ("using AWS DynamoDB", "using hosted PostgreSQL"),
        ("outsourcing to an external software house", "building an in-house developer team"),
        ("migrating to serverless lambda", "using kubernetes containers"),
        ("using open-source Llama model", "using OpenAI GPT-4o API"),
        ("choosing monolithic architecture", "choosing microservice architecture"),
        ("using gRPC", "using REST API"),
        ("using Redis cache", "using Memcached"),
        ("implementing Kafka", "implementing RabbitMQ"),
        ("using Auth0", "building custom auth internally"),
        ("using GitLab CI", "using GitHub Actions"),
        ("using Next.js SSR", "using React SPA Create-React-App"),
        ("using TailwindCSS", "writing custom Vanilla CSS")
    ]
    
    contexts = [
        "early-stage startup with limited budget",
        "high-traffic e-commerce system",
        "small developer team with 3 junior members",
        "low-latency mobile application",
        "large-scale multi-region infrastructure",
        "fintech service requiring strict compliance audit",
        "internal project with tight deadline",
        "healthcare application requiring HIPAA certification"
    ]

    # Subtask: DECISION_COMPARE
    sub_samples = []
    seen = set()
    attempts = 0
    while len(sub_samples) < target_count and attempts < 3000:
        attempts += 1
        opt1, opt2 = random.choice(decisions)
        ctx = random.choice(contexts)
        tpl = random.choice([
            f"is it more worth it to {opt1} or {opt2} for our {ctx}",
            f"choose between {opt1} or {opt2} to handle {ctx}",
            f"operational and cost trade-offs if we decide to {opt1} compared to {opt2} on {ctx}",
            f"practical pros and cons of {opt1} vs {opt2} if implemented on {ctx}"
        ])
        if tpl not in seen:
            seen.add(tpl)
            sub_samples.append({
                "prompt": apply_style(tpl),
                "task": "DECISION_SUPPORT",
                "sub_task": "DECISION_COMPARE",
                "tool": TOOL_BY_SUBTASK["DECISION_COMPARE"],
                "difficulty": random.choice(["EASY", "MEDIUM", "HARD"]),
                "execution": EXECUTION_BY_SUBTASK["DECISION_COMPARE"]
            })
    samples.extend(sub_samples)

    # Subtask: DECISION_RECOMMEND
    sub_samples = []
    seen = set()
    attempts = 0
    while len(sub_samples) < target_count and attempts < 3000:
        attempts += 1
        opt1, opt2 = random.choice(decisions)
        ctx = random.choice(contexts)
        tpl = random.choice([
            f"provide a decision recommendation on whether we should {opt1} or {opt2} for the case of {ctx}",
            f"give the best architecture decision advice, whether to {opt1} or {opt2} for {ctx}",
            f"given the condition of {ctx}, recommend the best choice between {opt1} and {opt2}",
            f"please determine whether we should {opt1} or {opt2} for {ctx}"
        ])
        if tpl not in seen:
            seen.add(tpl)
            sub_samples.append({
                "prompt": apply_style(tpl),
                "task": "DECISION_SUPPORT",
                "sub_task": "DECISION_RECOMMEND",
                "tool": TOOL_BY_SUBTASK["DECISION_RECOMMEND"],
                "difficulty": random.choice(["MEDIUM", "HARD"]),
                "execution": EXECUTION_BY_SUBTASK["DECISION_RECOMMEND"]
            })
    samples.extend(sub_samples)

    # Subtask: DECISION_RISK
    sub_samples = []
    seen = set()
    attempts = 0
    while len(sub_samples) < target_count and attempts < 3000:
        attempts += 1
        opt1, _ = random.choice(decisions)
        ctx = random.choice(contexts)
        tpl = random.choice([
            f"what is the biggest risk if we decide to {opt1} on {ctx}",
            f"identify potential operational hazards and system failures if we decide to {opt1}",
            f"what worst-case scenarios can occur if we decide to {opt1} for {ctx}",
            f"analyze scalability failure risk if we choose the option of {opt1}"
        ])
        if tpl not in seen:
            seen.add(tpl)
            sub_samples.append({
                "prompt": apply_style(tpl),
                "task": "DECISION_SUPPORT",
                "sub_task": "DECISION_RISK",
                "tool": TOOL_BY_SUBTASK["DECISION_RISK"],
                "difficulty": random.choice(["EASY", "MEDIUM", "HARD"]),
                "execution": EXECUTION_BY_SUBTASK["DECISION_RISK"]
            })
    samples.extend(sub_samples)

    return samples
