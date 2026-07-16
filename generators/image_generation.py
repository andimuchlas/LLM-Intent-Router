import random
from generators.common import apply_style, EXECUTION_BY_SUBTASK, TOOL_BY_SUBTASK

def generate(target_count=250):
    samples = []
    
    scenes = [
        "Mechanical dragon guarding the galaxy", "Astronaut cat sleeping on the moon",
        "Futuristic city full of flying cars", "Wooden cabin in the middle of a snowy forest at sunset",
        "Mechanical owl made of brass gears", "Misty mountain range landscape",
        "Portrait face of a wrinkled old woman", "Minimalist room with neon lights",
        "Robot playing chess against an alien on Mars", "Floating castle above the clouds with waterfalls"
    ]
    
    styles = [
        "Cyberpunk neon", "Black and white pencil sketch", "Watercolor painting",
        "Retro digital illustration", "Photorealistic 3D render", "Oil painting art",
        "Flat design vector", "Double exposure visualization"
    ]

    # Subtask: IMAGE_CREATE
    sub_samples = []
    seen = set()
    attempts = 0
    while len(sub_samples) < target_count and attempts < 3000:
        attempts += 1
        scene = random.choice(scenes)
        style = random.choice(styles)
        tpl = random.choice([
            f"create an image of {scene} with {style} style",
            f"make an illustration themed {scene} in {style} style",
            f"generate a 3D render image themed {scene} style {style}",
            f"visualize a portrait image of {scene} in {style} format"
        ])
        if tpl not in seen:
            seen.add(tpl)
            sub_samples.append({
                "prompt": apply_style(tpl),
                "task": "IMAGE_GENERATION",
                "sub_task": "IMAGE_CREATE",
                "tool": TOOL_BY_SUBTASK["IMAGE_CREATE"],
                "difficulty": random.choice(["EASY", "MEDIUM", "HARD"]),
                "execution": EXECUTION_BY_SUBTASK["IMAGE_CREATE"]
            })
    samples.extend(sub_samples)

    return samples
