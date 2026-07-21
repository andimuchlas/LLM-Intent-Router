import random
from generators.common import apply_style, EXECUTION_BY_SUBTASK, TOOL_BY_SUBTASK

def generate(target_count=250):
    samples = []
    
    # Subtopics: MEDICAL_INFO, NUTRITION, MENTAL_HEALTH, FITNESS, MEDICATION
    subtopics = ["MEDICAL_INFO", "NUTRITION", "MENTAL_HEALTH", "FITNESS", "MEDICATION"]
    
    conditions = [
        "Diabetes mellitus", "Hypertension", "Acid reflux (GERD)", "Insomnia", "Migraine", 
        "Anemia", "Asthma", "High cholesterol", "Gout", "Tonsillitis", "Obesity",
        "Dengue fever", "Malaria", "Tuberculosis", "Vertigo", "Bronchitis", "Sinusitis"
    ]
    foods = [
        "Keto diet", "Low carbohydrate", "High fiber diet", "Caloric deficit",
        "Intermittent fasting", "Mediterranean diet", "Vegan diet", "Low salt diet",
        "High protein diet", "Gluten-free diet"
    ]
    exercises = [
        "Weight lifting (strength training)", "Cardio morning run", "Stretching yoga", "HIIT",
        "Skipping", "Swimming", "Pilates", "Calisthenics", "Leisure cycling", "Aerobic gymnastics"
    ]
    stressors = [
        "Work pressure", "Academic issues", "Mental burnout", "Anxiety",
        "Irregular sleep schedule", "Overthinking", "Interpersonal conflict", "Life demands"
    ]
    activities = [
        "Meditation practice", "Daily journaling", "Mindfulness breathing", "Relaxation therapy",
        "Light exercise", "Deep sleep therapy", "Social media detox"
    ]
    medications = [
        "Paracetamol", "Ibuprofen", "Metformin", "Amlodipine", "Omeprazole", "Antibiotics",
        "Antihistamine", "Aspirin", "Simvastatin", "Antacid"
    ]

    for sub in subtopics:
        print(f"  -> Generating subtopic: {sub}...")
        sub_samples = []
        seen = set()
        attempts = 0
        while len(sub_samples) < target_count and attempts < 25000:
            attempts += 1
            cond = random.choice(conditions)
            food = random.choice(foods)
            ex = random.choice(exercises)
            stress = random.choice(stressors)
            act = random.choice(activities)
            med = random.choice(medications)
            
            if sub == "MEDICAL_INFO":
                tpl = random.choice([
                    f"explain the early symptoms, common causes, and management of {cond}",
                    f"what are the medical risk factors for {cond}",
                    f"how to best prevent and avoid contracting {cond}",
                    f"explain the difference between type 1 and type 2 in {cond}"
                ])
            elif sub == "NUTRITION":
                tpl = random.choice([
                    f"create a healthy daily meal plan for a {food} program",
                    f"what foods are recommended if I want to do a {food}",
                    f"calculate the daily protein and macronutrient requirements for {food}",
                    f"is it safe to consume vitamins while doing a {food}"
                ])
            elif sub == "MENTAL_HEALTH":
                tpl = random.choice([
                    f"how to manage excess stress caused by {stress}",
                    f"tips on {act} to reduce anxiety and {stress}",
                    f"how does a healthy lifestyle help recovery from {stress}",
                    f"how to deal with panic attacks caused by {stress} on your own"
                ])
            elif sub == "FITNESS":
                tpl = random.choice([
                    f"create a weekly exercise training schedule for {ex}",
                    f"what is the correct technique to perform movements in {ex}",
                    f"tips for muscle recovery after doing {ex}",
                    f"what is the ideal exercise duration of {ex} for beginners"
                ])
            elif sub == "MEDICATION":
                tpl = random.choice([
                    f"explain the primary function of the drug {med} and its side effects",
                    f"is it safe to take the drug {med} along with {cond} medication",
                    f"explain the general dosage and rules of taking medication for patients with {cond}",
                    f"what drug interactions should be watched out for if taking medication for {cond}"
                ])
                
            if tpl not in seen:
                seen.add(tpl)
                sub_samples.append({
                    "prompt": apply_style(tpl),
                    "task": "HEALTH",
                    "sub_task": sub,
                    "tool": TOOL_BY_SUBTASK[sub],
                    "difficulty": random.choice(["EASY", "MEDIUM", "HARD"]),
                    "execution": EXECUTION_BY_SUBTASK[sub]
                })
        print(f"    Completed subtopic: {sub} (generated {len(sub_samples)} samples in {attempts} attempts)")
        samples.extend(sub_samples)
        
    return samples
