import random
from generators.common import apply_style, EXECUTION_BY_SUBTASK, TOOL_BY_SUBTASK

def generate(target_count=250):
    samples = []
    
    # Subtopics: CHITCHAT, FACT_LOOKUP, ADVICE, CAREER, RESEARCH_GENERAL, NEWS_CURRENT
    subtopics = ["CHITCHAT", "FACT_LOOKUP", "ADVICE", "CAREER", "RESEARCH_GENERAL", "NEWS_CURRENT"]
    
    facts = [
        "Who is the creator of Python", "What does HTML stand for", "When was Java first released",
        "Who invented the World Wide Web", "What is the capital of Indonesia", "What is the chemical symbol for gold",
        "Who discovered gravity", "How many bones are in the human body", "What is the closest planet to the sun",
        "Who invented the steam engine", "What is the speed of light", "Who wrote the play Hamlet", "When did the second world war end",
        "What is the official language of Brazil", "Who invented the light bulb", "What is the most abundant chemical element in the universe"
    ]
    
    advice_topics = [
        "Managing work stress", "How to consistently learn coding", "Tips for saving monthly money",
        "How to communicate well", "Managing study time", "Starting investment from a young age",
        "Overcoming work burnout", "Building productive habits", "Increasing self-confidence",
        "Public speaking tips for beginners", "How to negotiate a job salary"
    ]
    careers = [
        "Software engineer", "Data scientist", "Product manager", "Devops engineer", "UI/UX designer",
        "Blockchain developer", "MLops engineer", "Cybersecurity specialist", "Cloud architect"
    ]
    chats = [
        "Hello, good morning", "How are you today", "What is your name", "What are you busy with", "Tell a funny joke",
        "Hi, how are you", "Good evening", "Good night", "Any fun tips for today", "Hello smart bot",
        "What are you doing", "Can you help me with a casual chat"
    ]
    research_topics = [
        "Development of artificial intelligence", "History of the industrial revolution", "Impact of global warming", "Circular economy",
        "Blockchain technology", "History of ancient civilizations", "Urban sociology", "Cognitive psychology",
        "Digital literacy of the younger generation", "Renewable energy transition", "National cybersecurity"
    ]
    news_topics = [
        "Launch of the SpaceX space mission", "Regional elections", "Global stock market trends", "Energy subsidy policy",
        "World Cup soccer tournament", "Latest gadget innovations", "International trade tariff dispute", "Public health updates"
    ]
    disasters = [
        "Tectonic earthquake", "Volcanic eruption", "Flash floods due to heavy rain", "Tropical cyclone storm",
        "Forest fires during dry season"
    ]

    for sub in subtopics:
        print(f"  -> Generating subtopic: {sub}...")
        sub_samples = []
        seen = set()
        attempts = 0
        while len(sub_samples) < target_count and attempts < 25000:
            attempts += 1
            fact = random.choice(facts)
            adv = random.choice(advice_topics)
            car = random.choice(careers)
            chat = random.choice(chats)
            res_topic = random.choice(research_topics)
            news_topic = random.choice(news_topics)
            disaster = random.choice(disasters)
            
            if sub == "CHITCHAT":
                tpl = random.choice([
                    f"{chat}",
                    f"hello bot, {chat[0].lower()}{chat[1:]}",
                    f"casual chat: {chat}",
                    f"hi! {chat[0].lower()}{chat[1:]}"
                ])
            elif sub == "FACT_LOOKUP":
                tpl = random.choice([
                    f"{fact}",
                    f"please state {fact[0].lower()}{fact[1:]}",
                    f"who knows {fact[0].lower()}{fact[1:]}",
                    f"what is the answer to the question {fact[0].lower()}{fact[1:]}"
                ])
            elif sub == "ADVICE":
                tpl = random.choice([
                    f"what is the advice or tips for {adv}",
                    f"please give me practical advice about {adv}",
                    f"what is the best recommendation if I want to {adv}",
                    f"provide wise guidance on how to {adv}"
                ])
            elif sub == "CAREER":
                tpl = random.choice([
                    f"what is the career path to become a {car}",
                    f"what skills are needed for a {car} career",
                    f"advice for a job interview for a {car} position",
                    f"what are the job prospects of the {car} industry in the future"
                ])
            elif sub == "RESEARCH_GENERAL":
                tpl = random.choice([
                    f"conduct deep interdisciplinary research on {res_topic}",
                    f"analyze the global socio-economic impact of {res_topic}",
                    f"review various academic literature regarding {res_topic}",
                    f"how does globalization affect {res_topic} according to recent studies"
                ])
            elif sub == "NEWS_CURRENT":
                tpl = random.choice([
                    f"find the latest news today regarding {news_topic}",
                    f"what is the latest update on the {disaster} that occurred recently",
                    f"how are the trends of {news_topic} this week based on recent news",
                    f"provide the latest news update from major media outlets regarding {news_topic}"
                ])
                
            if tpl not in seen:
                seen.add(tpl)
                sub_samples.append({
                    "prompt": apply_style(tpl),
                    "task": "GENERAL",
                    "sub_task": sub,
                    "tool": TOOL_BY_SUBTASK[sub],
                    "difficulty": random.choice(["TRIVIAL", "EASY", "MEDIUM"]),
                    "execution": EXECUTION_BY_SUBTASK[sub]
                })
        print(f"    Completed subtopic: {sub} (generated {len(sub_samples)} samples in {attempts} attempts)")
        samples.extend(sub_samples)
        
    return samples
