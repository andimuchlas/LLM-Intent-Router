import random
from generators.common import apply_style, EXECUTION_BY_SUBTASK, TOOL_BY_SUBTASK

def generate(target_count=250):
    samples = []
    
    # Subtopics: SUMMARIZE, EXTRACT, DRAFT_FORMAL, REVIEW_DOC, FORMATTING, TRANSCRIPTION, TRANSLATION
    subtopics = ["SUMMARIZE", "EXTRACT", "DRAFT_FORMAL", "REVIEW_DOC", "FORMATTING", "TRANSCRIPTION", "TRANSLATION"]
    
    docs = [
        "Q2 Financial Report", "NDA Agreement", "Monthly Meeting Minutes", "IT Security SOP",
        "Migration Project Proposal", "Candidate CV", "Privacy Policy Draft",
        "API Technical Specification", "Annual Sales Report", "Shop Lease Agreement"
    ]
    entities = [
        "Total budget", "Signatory name", "Indemnity clause", "Contract expiration date",
        "Company asset list", "Vendor contact info", "Transaction nominal value", "Shipping address"
    ]
    languages = ["English", "Japanese", "Mandarin", "German", "French", "Spanish"]
    meetings = ["marketing team monthly meeting", "developer job interview", "annual press conference", "system architecture discussion"]

    for sub in subtopics:
        print(f"  -> Generating subtopic: {sub}...")
        sub_samples = []
        seen = set()
        attempts = 0
        while len(sub_samples) < target_count and attempts < 25000:
            attempts += 1
            doc = random.choice(docs)
            ent = random.choice(entities)
            lang = random.choice(languages)
            meet = random.choice(meetings)
            
            if sub == "SUMMARIZE":
                tpl = random.choice([
                    f"summarize the contents of this {doc} document into a 3-paragraph executive summary",
                    f"make a summary of the following {doc} file, focusing on the main points",
                    f"write the key summary and important conclusions of the {doc} content in bullet points"
                ])
            elif sub == "EXTRACT":
                tpl = random.choice([
                    f"extract {ent} information from the {doc} PDF file",
                    f"read the {doc} document and retrieve the value of {ent}",
                    f"please find and copy the {ent} section shown in the {doc} document"
                ])
            elif sub == "DRAFT_FORMAL":
                tpl = random.choice([
                    f"create a formal official letter draft to request {doc}",
                    f"draft the official legal agreement for {doc}",
                    f"write an official cover letter requesting funds for {doc}"
                ])
            elif sub == "REVIEW_DOC":
                tpl = random.choice([
                    f"proofread this {doc} draft document and provide correction annotations",
                    f"review the grammar of the {doc} document to check if it matches standard guidelines",
                    f"annotate and provide feedback for improvements on the {doc} proposal draft"
                ])
            elif sub == "FORMATTING":
                tpl = random.choice([
                    f"convert the following raw text list of {doc} into a structured markdown table",
                    f"format the address text data from {doc} into valid JSON format",
                    f"convert the meeting minutes from paragraph text to structured CSV format"
                ])
            elif sub == "TRANSCRIPTION":
                tpl = random.choice([
                    f"create a verbatim transcription of the {meet} recording audio file",
                    f"convert the {meet} recorded audio file into written text minutes",
                    f"transcribe the {meet} meeting recording sound into a formal text document"
                ])
            elif sub == "TRANSLATION":
                tpl = random.choice([
                    f"translate this {doc} document from English to {lang}",
                    f"translate the manual book text of {doc} into natural {lang}",
                    f"localize the content of the {doc} draft to suit the {lang} audience"
                ])
                
            if tpl not in seen:
                seen.add(tpl)
                sub_samples.append({
                    "prompt": apply_style(tpl),
                    "task": "DOCUMENT",
                    "sub_task": sub,
                    "tool": TOOL_BY_SUBTASK[sub],
                    "difficulty": random.choice(["EASY", "MEDIUM", "HARD"]),
                    "execution": EXECUTION_BY_SUBTASK[sub]
                })
        print(f"    Completed subtopic: {sub} (generated {len(sub_samples)} samples in {attempts} attempts)")
        samples.extend(sub_samples)
        
    return samples
