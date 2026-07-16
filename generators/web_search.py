import random
from generators.common import apply_style, EXECUTION_BY_SUBTASK, TOOL_BY_SUBTASK

def generate(target_count=250):
    samples = []
    
    entities = [
        "Antam gold price", "Jakarta weather", "football match scores",
        "Nvidia stock price", "concert ticket prices", "smartphone release schedule",
        "earthquake disaster news", "Rupiah exchange rate to USD",
        "most popular theater movies", "newly elected President of the United States",
        "Soekarno-Hatta airport flight schedule status", "Cikampek highway traffic congestion",
        "English Premier League standings update", "Oscar movie award winners",
        "non-subsidized fuel prices", "weather conditions in Mount Bromo tourist area"
    ]
    
    times = [
        "today", "yesterday evening", "this week", "this month",
        "latest this afternoon", "updated today", "this morning"
    ]

    # Subtask: SEARCH_LOOKUP
    sub_samples = []
    seen = set()
    attempts = 0
    while len(sub_samples) < target_count and attempts < 3000:
        attempts += 1
        ent = random.choice(entities)
        t = random.choice(times)
        tpl = random.choice([
            f"find info about {ent} {t}",
            f"what is the latest update regarding {ent} {t}",
            f"please check the current news and status of {ent} {t}",
            f"find price details / hottest news around {ent} {t}"
        ])
        if tpl not in seen:
            seen.add(tpl)
            sub_samples.append({
                "prompt": apply_style(tpl),
                "task": "WEB_SEARCH",
                "sub_task": "SEARCH_LOOKUP",
                "tool": TOOL_BY_SUBTASK["SEARCH_LOOKUP"],
                "difficulty": random.choice(["TRIVIAL", "EASY", "MEDIUM"]),
                "execution": EXECUTION_BY_SUBTASK["SEARCH_LOOKUP"]
            })
    samples.extend(sub_samples)

    return samples
