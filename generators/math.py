import random
from generators.common import apply_style, EXECUTION_BY_SUBTASK, TOOL_BY_SUBTASK

def generate(target_count=250):
    samples = []
    
    # Subtopics: ALGEBRA_CALCULUS, DISCRETE_MATH, PROBABILITY, FORMULA_PROOF, SCIENTIFIC_THEORY
    subtopics = ["ALGEBRA_CALCULUS", "DISCRETE_MATH", "PROBABILITY", "FORMULA_PROOF", "SCIENTIFIC_THEORY"]
    
    concepts_calc = [
        "Integral Calculus", "Partial Derivative", "Linear Algebra", "Trigonometric Derivative",
        "Differential Equation", "Fourier Series", "Laplace Transform", "Vector Analysis",
        "Gradient and Divergence", "Double Integral"
    ]
    concepts_proof = [
        "Pythagorean Theorem", "Irrationality of Prime Square Roots", "Chinese Remainder Theorem",
        "Fermat's Last Theorem", "Cauchy-Schwarz Inequality", "Bayes' Theorem",
        "Central Limit Theorem", "Fundamental Theorem of Calculus"
    ]
    concepts_theory = [
        "Theory of Special Relativity", "Quantum Mechanics", "Statistical Thermodynamics",
        "String Theory", "Chaos Theory", "Newton's Laws of Motion", "Maxwell's Electromagnetic Theory"
    ]
    discrete_objects = ["colored balls", "playing cards", "marbles in a bag", "six-sided dice", "people in a queue"]
    prob_events = ["coin toss", "random sampling", "Poisson distribution", "binomial distribution", "normal distribution"]

    for sub in subtopics:
        print(f"  -> Generating subtopic: {sub}...")
        sub_samples = []
        seen = set()
        attempts = 0
        while len(sub_samples) < target_count and attempts < 25000:
            attempts += 1
            calc = random.choice(concepts_calc)
            proof = random.choice(concepts_proof)
            theory = random.choice(concepts_theory)
            obj = random.choice(discrete_objects)
            event = random.choice(prob_events)
            a = random.randint(2, 9)
            
            if sub == "ALGEBRA_CALCULUS":
                tpl = random.choice([
                    f"solve the linear equation {a}x + {a*3} = 0",
                    f"calculate the integral of {a}x^2 with respect to dx",
                    f"calculate the first derivative of the trigonometric function sin({a}x) + cos(x)",
                    f"how to solve a system of linear equations using the matrix in {calc}"
                ])
            elif sub == "DISCRETE_MATH":
                tpl = random.choice([
                    f"what is the number of combinations to choose {a} objects from 10 {obj}",
                    f"prove using mathematical induction for the sequence {a}n + 1",
                    f"find the shortest path in this graph using Dijkstra's algorithm",
                    f"calculate the permutation ways to arrange {a} {obj} in a circle"
                ])
            elif sub == "PROBABILITY":
                tpl = random.choice([
                    f"calculate the probability of a {event} getting {a} successes",
                    f"how to apply Bayes' theorem to the medical case of {event}",
                    f"determine the probability distribution of a binomial random variable for {event}"
                ])
            elif sub == "FORMULA_PROOF":
                tpl = random.choice([
                    f"prove mathematically the truth of {proof}",
                    f"derive the formal formula proof for {proof}",
                    f"what are the steps for proof by contradiction to prove {proof}"
                ])
            elif sub == "SCIENTIFIC_THEORY":
                tpl = random.choice([
                    f"explain the basic concept of {theory}",
                    f"what is the scientific hypothesis behind {theory}",
                    f"what is the mathematical formulation of the theory {theory}"
                ])
                
            if tpl not in seen:
                seen.add(tpl)
                sub_samples.append({
                    "prompt": apply_style(tpl),
                    "task": "MATH",
                    "sub_task": sub,
                    "tool": TOOL_BY_SUBTASK[sub],
                    "difficulty": random.choice(["EASY", "MEDIUM", "HARD"]),
                    "execution": EXECUTION_BY_SUBTASK[sub]
                })
        print(f"    Completed subtopic: {sub} (generated {len(sub_samples)} samples in {attempts} attempts)")
        samples.extend(sub_samples)
        
    return samples
