import random
from generators.common import apply_style, EXECUTION_BY_SUBTASK, TOOL_BY_SUBTASK

def generate(target_count=250):
    samples = []
    
    # Subtopics: CONTRACT_DRAFT, CONTRACT_REVIEW, COMPLIANCE, IP, LABOR_LAW
    subtopics = ["CONTRACT_DRAFT", "CONTRACT_REVIEW", "COMPLIANCE", "IP", "LABOR_LAW"]
    
    contracts = [
        "Vendor cooperation agreement", "Shop lease-purchase contract", "Non-Disclosure Agreement (NDA)", "Employment Agreement",
        "Software license agreement", "Notice of infringement letter", "IT outsourcing service contract", "Fixed-term employment agreement",
        "Partnership agreement", "Franchise profit-sharing contract", "Freelance work contract", "Shop rental agreement"
    ]
    compliances = [
        "Personal Data Protection Law regulation", "OJK fintech regulatory compliance", "ISO 27001 standard", "Business entity tax rules",
        "European Union GDPR standard", "BPJPH halal certification", "AML/CFT compliance regulations", "ESG environmental governance"
    ]
    ips = [
        "Software patent registration", "Brand logo copyright", "Trade secret protection", "Trademark dispute",
        "Music copyright licensing", "Industrial design protection", "Patent infringement claim", "IP intellectual property registration"
    ]
    industries = ["Fintech", "E-commerce", "Cargo logistics", "Edtech", "Healthtech", "Ride sharing", "Manufacturing"]
    disputes = ["Unilateral termination", "Overtime wage dispute", "Non-compete clause", "Leave rights violation", "Industrial relations dispute"]

    for sub in subtopics:
        print(f"  -> Generating subtopic: {sub}...")
        sub_samples = []
        seen = set()
        attempts = 0
        while len(sub_samples) < target_count and attempts < 25000:
            attempts += 1
            contract = random.choice(contracts)
            comp = random.choice(compliances)
            ip = random.choice(ips)
            ind = random.choice(industries)
            disp = random.choice(disputes)
            
            if sub == "CONTRACT_DRAFT":
                tpl = random.choice([
                    f"create a contract draft clause for compensation of {contract}",
                    f"draft the legal document for a Non-Disclosure Agreement or {contract}",
                    f"write a confidentiality clause for the {contract} document",
                    f"help design a breach of contract clause in {contract}"
                ])
            elif sub == "CONTRACT_REVIEW":
                tpl = random.choice([
                    f"please review this {contract} agreement draft",
                    f"analyze if there are any unfavorable clauses in {contract}",
                    f"review the non-compete clause in the {contract} contract draft",
                    f"audit the legal gaps of this {contract} agreement draft"
                ])
            elif sub == "COMPLIANCE":
                tpl = random.choice([
                    f"does our startup operations comply with {comp}",
                    f"what is the regulatory compliance checklist according to {comp}",
                    f"audit the legal compliance of our {ind} startup against {comp}",
                    f"what are the legal consequences of failing to comply with the {comp} standard"
                ])
            elif sub == "IP":
                tpl = random.choice([
                    f"how to register a patent or intellectual property for {ip}",
                    f"explain the difference between copyright and trademark for {ip}",
                    f"what are the validity requirements for software patent registration of {ip}",
                    f"analyze the legal dispute over the {ip} infringement claim"
                ])
            elif sub == "LABOR_LAW":
                tpl = random.choice([
                    f"what are the legal rules of a {disp} according to labor law",
                    f"what are the contract employee rights based on the latest {disp} regulation",
                    f"how to handle an industrial relations {disp} at a {ind} startup",
                    f"what are the legal sanctions for companies violating the {disp} rules"
                ])
                
            if tpl not in seen:
                seen.add(tpl)
                sub_samples.append({
                    "prompt": apply_style(tpl),
                    "task": "LEGAL",
                    "sub_task": sub,
                    "tool": TOOL_BY_SUBTASK[sub],
                    "difficulty": random.choice(["EASY", "MEDIUM", "HARD"]),
                    "execution": EXECUTION_BY_SUBTASK[sub]
                })
        print(f"    Completed subtopic: {sub} (generated {len(sub_samples)} samples in {attempts} attempts)")
        samples.extend(sub_samples)
        
    return samples
