import random
from generators.common import apply_style, EXECUTION_BY_SUBTASK, TOOL_BY_SUBTASK

def generate(target_count=250):
    samples = []
    
    # Subtopics: STORY_SCRIPT, POETRY, BLOG_ARTICLE, COPYWRITING, SOCIAL_MEDIA, PROFESSIONAL_EMAIL, GAME_NARRATIVE
    subtopics = ["STORY_SCRIPT", "POETRY", "BLOG_ARTICLE", "COPYWRITING", "SOCIAL_MEDIA", "PROFESSIONAL_EMAIL", "GAME_NARRATIVE"]
    
    products = [
        "skincare serum", "trendy milk coffee", "coding learning app", "SaaS platform",
        "IoT smart home", "accounting software", "indie game", "health supplement",
        "online course", "local running shoes"
    ]
    platforms = ["Instagram", "Twitter / X", "LinkedIn", "TikTok", "Facebook", "YouTube"]
    subjects = [
        "mechanical dragon", "old wizard", "hacker in a cyberpunk city", "astronaut cat",
        "iron knight", "private detective", "space pirate", "friendly alien",
        "ancient robot", "time traveler"
    ]
    themes = [
        "beauty of nature", "urban life", "nostalgia", "life struggles",
        "true love", "future technology", "wisdom of life"
    ]

    for sub in subtopics:
        print(f"  -> Generating subtopic: {sub}...")
        sub_samples = []
        seen = set()
        attempts = 0
        while len(sub_samples) < target_count and attempts < 25000:
            attempts += 1
            prod = random.choice(products)
            plat = random.choice(platforms)
            sbj = random.choice(subjects)
            theme = random.choice(themes)
            
            if sub == "STORY_SCRIPT":
                tpl = random.choice([
                    f"write a short narrative fiction story about the tale of {sbj}",
                    f"write a sci-fi film dialogue screenplay script about the adventure of {sbj}",
                    f"create a synopsis of a fantasy novel story telling the story of {sbj}"
                ])
            elif sub == "POETRY":
                tpl = random.choice([
                    f"write a beautiful poem about the silence of {sbj}",
                    f"create poetic song lyrics themed around the destiny of {sbj}",
                    f"write a romantic poem themed around {theme} in a modern city"
                ])
            elif sub == "BLOG_ARTICLE":
                tpl = random.choice([
                    f"create a casual blog article draft about 5 benefits of using {prod}",
                    f"write a 500-word blog post about current trends in {prod}",
                    f"write an informative tips article on a blog about how to optimize {prod}"
                ])
            elif sub == "COPYWRITING":
                tpl = random.choice([
                    f"create a persuasive landing page copy to offer {prod}",
                    f"write an eye-catching marketing ad headline for buyers of {prod}",
                    f"design a memorable brand slogan for {prod}"
                ])
            elif sub == "SOCIAL_MEDIA":
                tpl = random.choice([
                    f"create a viral {plat} post caption for {prod}",
                    f"write an informative thread on platform {plat} regarding {prod}",
                    f"make a creative social media post idea to promote {prod}"
                ])
            elif sub == "PROFESSIONAL_EMAIL":
                tpl = random.choice([
                    f"write a formal email proposing sponsorship collaboration for {prod}",
                    f"create a draft response email to a job interview invitation for a {sbj} position",
                    f"design a cold outreach email offering professional consulting services"
                ])
            elif sub == "GAME_NARRATIVE":
                tpl = random.choice([
                    f"design a gatekeeper NPC dialogue in a fantasy RPG game themed around {sbj}",
                    f"create background world lore for the city of {sbj}",
                    f"write a description for a main quest to rescue {sbj} from the dungeon"
                ])
                
            if tpl not in seen:
                seen.add(tpl)
                sub_samples.append({
                    "prompt": apply_style(tpl),
                    "task": "CREATIVE",
                    "sub_task": sub,
                    "tool": TOOL_BY_SUBTASK[sub],
                    "difficulty": random.choice(["EASY", "MEDIUM", "HARD"]),
                    "execution": EXECUTION_BY_SUBTASK[sub]
                })
        print(f"    Completed subtopic: {sub} (generated {len(sub_samples)} samples in {attempts} attempts)")
        samples.extend(sub_samples)
        
    return samples
