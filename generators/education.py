import random
from generators.common import apply_style, EXECUTION_BY_SUBTASK, TOOL_BY_SUBTASK

def generate(target_count=250):
    samples = []
    
    # Subtopics: EXPLAIN_CONCEPT, QUIZ_GENERATE, CURRICULUM, TUTORING, FLASHCARD
    subtopics = ["EXPLAIN_CONCEPT", "QUIZ_GENERATE", "CURRICULUM", "TUTORING", "FLASHCARD"]
    
    subjects = [
        "Quantum Physics", "Python Programming", "World History", "Basic Calculus", "English Language",
        "Organic Chemistry", "Astronomy and Stars", "Cell Biology", "Plate Tectonics Geography", "Basic Sociology",
        "JavaScript Web Programming", "Data Structures and Algorithms", "Macroeconomics", "English Grammar",
        "Computer Network Basics", "Classical Music Art"
    ]

    for sub in subtopics:
        print(f"  -> Generating subtopic: {sub}...")
        sub_samples = []
        seen = set()
        attempts = 0
        while len(sub_samples) < target_count and attempts < 25000:
            attempts += 1
            sbj = random.choice(subjects)
            
            if sub == "EXPLAIN_CONCEPT":
                tpl = random.choice([
                    f"explain the basic concept of {sbj} for primary school students",
                    f"how to understand the topic of {sbj} easily",
                    f"what is {sbj} and provide concrete examples",
                    f"give a simple explanation of the theory of {sbj}"
                ])
            elif sub == "QUIZ_GENERATE":
                tpl = random.choice([
                    f"create 5 multiple choice questions about {sbj} along with answer keys",
                    f"create a mid-level practice quiz for {sbj}",
                    f"design essay practice questions to test understanding of {sbj}",
                    f"create questions for a self-evaluation test regarding {sbj}"
                ])
            elif sub == "CURRICULUM":
                tpl = random.choice([
                    f"design a 30-day self-study syllabus for {sbj}",
                    f"create a structured learning path if I want to master {sbj}",
                    f"draft a {sbj} curriculum module from basics to advanced",
                    f"what is an effective learning roadmap for {sbj}"
                ])
            elif sub == "TUTORING":
                tpl = random.choice([
                    f"guide me to learn {sbj} interactively step-by-step",
                    f"I am confused with this {sbj} question, please teach me the steps",
                    f"tutor me to understand the first chapter of {sbj}",
                    f"let's do an interactive Q&A to test my understanding of {sbj}"
                ])
            elif sub == "FLASHCARD":
                tpl = random.choice([
                    f"create flashcards of important definitions in {sbj}",
                    f"write a concise bullet point summary for studying {sbj}",
                    f"create a mnemonic to memorize the formula for {sbj}",
                    f"design quick Q&A flashcards for the topic of {sbj}"
                ])
                
            if tpl not in seen:
                seen.add(tpl)
                sub_samples.append({
                    "prompt": apply_style(tpl),
                    "task": "EDUCATION",
                    "sub_task": sub,
                    "tool": TOOL_BY_SUBTASK[sub],
                    "difficulty": random.choice(["EASY", "MEDIUM", "HARD"]),
                    "execution": EXECUTION_BY_SUBTASK[sub]
                })
        print(f"    Completed subtopic: {sub} (generated {len(sub_samples)} samples in {attempts} attempts)")
        samples.extend(sub_samples)
        
    return samples
