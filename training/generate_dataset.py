import json
import os
import random
from generators import (
    general_qa, research, coding, math, creative, document,
    data_analysis, planning, education, health
)
from generators.common import VALID_SUBTASKS, get_base_prompt, apply_style, assign_skills
from generators.translator import translate_to_english

def generate_hard_negatives():
    samples = []
    
    # 1. Coding Hard Negatives
    subjects_coding = [
        "jwt golang", "rest api python", "query sql join", "nginx configuration"
    ]
    for subj in subjects_coding:
        samples.append({
            "prompt": apply_style(f"buat kode backend API {subj}"),
            "task": "CODING",
            "sub_task": "BE",
            "difficulty": "MEDIUM",
            "execution": "DIRECT_ANSWER"
        })
        samples.append({
            "prompt": apply_style(f"buat dockerfile devops {subj}"),
            "task": "CODING",
            "sub_task": "DEVOPS",
            "difficulty": "MEDIUM",
            "execution": "REASONING"
        })

    # 2. Data vs Business Hard Negatives
    samples.append({
        "prompt": apply_style("buat pipeline data ETL untuk forecasting saham"),
        "task": "DATA",
        "sub_task": "DATA_ENGINEERING",
        "difficulty": "HARD",
        "execution": "REASONING"
    })
    samples.append({
        "prompt": apply_style("buat analisis cashflow finansial proyeksi saham"),
        "task": "BUSINESS",
        "sub_task": "FINANCE",
        "difficulty": "HARD",
        "execution": "REASONING"
    })

    return samples

def generate_boundary_negatives():
    samples = []
    
    # 1. EDUCATION vs GENERAL
    edu_templates = [
        "jelaskan konsep {topic} secara mendalam",
        "bagaimana cara kerja {topic} dalam kehidupan sehari-hari",
        "buat kuis pilihan ganda tentang {topic}",
        "bantu saya belajar {topic} dari dasar"
    ]
    gen_templates = [
        "apa pendapatmu tentang orang yang suka {topic}?",
        "menurutmu apakah {topic} itu membosankan?",
        "ceritakan pengalaman lucu tentang belajar {topic}",
        "saran karir untuk seseorang yang ahli di bidang {topic}"
    ]
    edu_topics = ["aljabar", "sejarah dunia", "fotosintesis", "hukum Newton", "sel biologi", "tata surya"]
    for _ in range(50):
        t_edu = random.choice(edu_templates).format(topic=random.choice(edu_topics))
        t_gen = random.choice(gen_templates).format(topic=random.choice(edu_topics))
        samples.append({"prompt": apply_style(t_edu, "id"), "task": "EDUCATION", "sub_task": "EXPLAIN_CONCEPT", "difficulty": "MEDIUM", "execution": "DIRECT_ANSWER"})
        samples.append({"prompt": apply_style(t_gen, "id"), "task": "GENERAL", "sub_task": "ADVICE", "difficulty": "EASY", "execution": "DIRECT_ANSWER"})
        
        t_edu_en = translate_to_english(t_edu)
        t_gen_en = translate_to_english(t_gen)
        samples.append({"prompt": apply_style(t_edu_en, "en"), "task": "EDUCATION", "sub_task": "EXPLAIN_CONCEPT", "difficulty": "MEDIUM", "execution": "DIRECT_ANSWER"})
        samples.append({"prompt": apply_style(t_gen_en, "en"), "task": "GENERAL", "sub_task": "ADVICE", "difficulty": "EASY", "execution": "DIRECT_ANSWER"})

    # 2. DATA vs CODING
    data_templates = [
        "buat script python untuk membersihkan missing value di kolom {col}",
        "bagaimana cara normalize data dengan min-max scaler pada {col}",
        "tulis kode pandas untuk grouping data berdasarkan {col}",
        "buat visualisasi histogram untuk sebaran data {col}"
    ]
    code_templates = [
        "buat REST API backend untuk menyimpan data {col}",
        "bagaimana cara setup database migration untuk tabel {col}",
        "buat query SQL insert data ke dalam tabel {col}",
        "tulis unit test untuk fungsi validation input {col}"
    ]
    cols = ["users", "transactions", "products", "logs", "sensor_readings"]
    for _ in range(50):
        t_data = random.choice(data_templates).format(col=random.choice(cols))
        t_code = random.choice(code_templates).format(col=random.choice(cols))
        samples.append({"prompt": apply_style(t_data, "id"), "task": "DATA", "sub_task": "DATA_CLEANING", "difficulty": "MEDIUM", "execution": "DIRECT_ANSWER"})
        samples.append({"prompt": apply_style(t_code, "id"), "task": "CODING", "sub_task": "BE", "difficulty": "MEDIUM", "execution": "DIRECT_ANSWER"})
        
        t_data_en = translate_to_english(t_data)
        t_code_en = translate_to_english(t_code)
        samples.append({"prompt": apply_style(t_data_en, "en"), "task": "DATA", "sub_task": "DATA_CLEANING", "difficulty": "MEDIUM", "execution": "DIRECT_ANSWER"})
        samples.append({"prompt": apply_style(t_code_en, "en"), "task": "CODING", "sub_task": "BE", "difficulty": "MEDIUM", "execution": "DIRECT_ANSWER"})

    # 3. CREATIVE vs DOCUMENT
    creative_templates = [
        "tulis puisi romantis tentang {theme}",
        "buat naskah drama komedi pendek dengan tema {theme}",
        "tulis cerita fiksi ilmiah tentang petualangan di {theme}",
        "buat caption instagram menarik untuk mempromosikan {theme}"
    ]
    doc_templates = [
        "buat ringkasan eksekutif formal tentang laporan {theme}",
        "rapikan format dokumen surat perjanjian kerja {theme}",
        "ekstrak poin-poin penting dari isi dokumen {theme}",
        "buat draf memo resmi internal mengenai kebijakan {theme}"
    ]
    themes = ["kecerdasan buatan", "keindahan alam", "teknologi hijau", "pemasaran digital", "kuliner nusantara"]
    for _ in range(50):
        t_creative = random.choice(creative_templates).format(theme=random.choice(themes))
        t_doc = random.choice(doc_templates).format(theme=random.choice(themes))
        samples.append({"prompt": apply_style(t_creative, "id"), "task": "CREATIVE", "sub_task": "POETRY", "difficulty": "MEDIUM", "execution": "DIRECT_ANSWER"})
        samples.append({"prompt": apply_style(t_doc, "id"), "task": "DOCUMENT", "sub_task": "DRAFT_FORMAL", "difficulty": "MEDIUM", "execution": "DIRECT_ANSWER"})
        
        t_creative_en = translate_to_english(t_creative)
        t_doc_en = translate_to_english(t_doc)
        samples.append({"prompt": apply_style(t_creative_en, "en"), "task": "CREATIVE", "sub_task": "POETRY", "difficulty": "MEDIUM", "execution": "DIRECT_ANSWER"})
        samples.append({"prompt": apply_style(t_doc_en, "en"), "task": "DOCUMENT", "sub_task": "DRAFT_FORMAL", "difficulty": "MEDIUM", "execution": "DIRECT_ANSWER"})

    # 4. LEGAL vs BUSINESS
    legal_templates = [
        "tinjau pasal klausul non-compete dalam perjanjian kerja {topic}",
        "apakah syarat keabsahan pendaftaran hak paten {topic}",
        "tulis draf surat somasi pelanggaran hak cipta {topic}",
        "analisis risiko hukum dari lisensi penggunaan software {topic}"
    ]
    biz_templates = [
        "buat analisis SWOT untuk bisnis baru di bidang {topic}",
        "bagaimana strategi pemasaran produk baru untuk {topic}",
        "susun rencana keuangan proyeksi profitabilitas {topic}",
        "tulis draf SOP operasional untuk tim sales {topic}"
    ]
    biz_topics = ["e-commerce", "fintech", "kopi susu", "SaaS startup", "logistik kargo"]
    for _ in range(50):
        t_legal = random.choice(legal_templates).format(topic=random.choice(biz_topics))
        t_biz = random.choice(biz_templates).format(topic=random.choice(biz_topics))
        samples.append({"prompt": apply_style(t_legal, "id"), "task": "LEGAL", "sub_task": "CONTRACT_REVIEW", "difficulty": "HARD", "execution": "REASONING"})
        samples.append({"prompt": apply_style(t_biz, "id"), "task": "BUSINESS", "sub_task": "STRATEGY", "difficulty": "MEDIUM", "execution": "REASONING"})
        
        t_legal_en = translate_to_english(t_legal)
        t_biz_en = translate_to_english(t_biz)
        samples.append({"prompt": apply_style(t_legal_en, "en"), "task": "LEGAL", "sub_task": "CONTRACT_REVIEW", "difficulty": "HARD", "execution": "REASONING"})
        samples.append({"prompt": apply_style(t_biz_en, "en"), "task": "BUSINESS", "sub_task": "STRATEGY", "difficulty": "MEDIUM", "execution": "REASONING"})

    # 5. MATH vs DATA
    math_templates = [
        "buktikan bahwa jumlah kuadrat dua bilangan prima {topic}",
        "selesaikan persamaan integral tentu dari {topic}",
        "turunkan rumus matematika untuk {topic}",
        "jelaskan teorema limit pusat dalam matematika murni {topic}"
    ]
    stat_templates = [
        "bagaimana cara menghitung p-value dari hasil uji A/B testing {topic}",
        "tulis rumus statistika untuk menghitung standard deviasi {topic}",
        "jelaskan perbedaan statistik inferensial dan deskriptif pada data {topic}",
        "buat hipotesis nol dan alternatif untuk eksperimen data {topic}"
    ]
    math_topics = ["aljabar linear", "kalkulus multivariabel", "analisis regresi", "probabilitas binomial", "teori graf"]
    for _ in range(50):
        t_math = random.choice(math_templates).format(topic=random.choice(math_topics))
        t_stat = random.choice(stat_templates).format(topic=random.choice(math_topics))
        samples.append({"prompt": apply_style(t_math, "id"), "task": "MATH", "sub_task": "FORMULA_PROOF", "difficulty": "HARD", "execution": "REASONING"})
        samples.append({"prompt": apply_style(t_stat, "id"), "task": "DATA", "sub_task": "STATISTICS", "difficulty": "MEDIUM", "execution": "REASONING"})
        
        t_math_en = translate_to_english(t_math)
        t_stat_en = translate_to_english(t_stat)
        samples.append({"prompt": apply_style(t_math_en, "en"), "task": "MATH", "sub_task": "FORMULA_PROOF", "difficulty": "HARD", "execution": "REASONING"})
        samples.append({"prompt": apply_style(t_stat_en, "en"), "task": "DATA", "sub_task": "STATISTICS", "difficulty": "MEDIUM", "execution": "REASONING"})
        
    return samples

def map_difficulty(dif):
    if isinstance(dif, (int, float)):
        return float(dif)
    dif_str = str(dif).upper()
    if dif_str == "TRIVIAL":
        return float(random.randint(0, 20))
    elif dif_str in ["EASY", "SIMPLE"]:
        return float(random.randint(21, 40))
    elif dif_str == "MEDIUM":
        return float(random.randint(41, 70))
    elif dif_str == "HARD":
        return float(random.randint(71, 80))
    elif dif_str == "EXPERT":
        return float(random.randint(81, 100))
    return float(random.randint(41, 70))


def map_execution(exec_val):
    exec_str = str(exec_val).upper()
    if exec_str in ["DIRECT_ANSWER", "DIRECT"]:
        return "instant"
    elif exec_str in ["REASONING", "TOOL_ASSISTED"]:
        return "reasoning"
    elif exec_str in ["MULTI_STEP", "AGENTIC"]:
        return "agentic"
    return "instant"

def main():
    random.seed(42)
    dataset = []
    
    # Increase target_count to 1500 per generator to target 12,000+ unique samples
    generators_list = [
        ("general_qa", general_qa),
        ("research", research),
        ("coding", coding),
        ("math", math),
        ("creative", creative),
        ("document", document),
        ("data_analysis", data_analysis),
        ("planning", planning),
        ("education", education),
        ("health", health)
    ]
    
    for name, gen in generators_list:
        print(f"Generating from {name}...")
        dataset.extend(gen.generate(target_count=1500))
    
    # Add hard negatives & boundary negatives
    print("Adding hard negatives...")
    dataset.extend(generate_hard_negatives())
    print("Adding boundary negatives...")
    dataset.extend(generate_boundary_negatives())
    
    # Translate all samples to English
    print("Translating all samples to English...")
    for sample in dataset:
        sample["prompt"] = translate_to_english(sample["prompt"])

    # Shuffle and filter to ensure 100% semantic uniqueness
    random.shuffle(dataset)
    seen_semantic_bases = set()
    cleaned_dataset = []
    
    # Track subtopic counts
    subtopic_counts = {}
    
    for sample in dataset:
        base = get_base_prompt(sample["prompt"])
        if base not in seen_semantic_bases:
            seen_semantic_bases.add(base)
            
            sub_topic_val = sample["sub_task"]
            # Limit to max 3 labels (currently generators output 1, but we enforce list format)
            sub_topic_list = [sub_topic_val]
            
            mapped_sample = {
                "schema_version": "2.0",
                "prompt": sample["prompt"],
                "topic": sample["task"],
                "sub_topic": sub_topic_list,
                "skill_req": assign_skills(sample["prompt"], sample["task"], sub_topic_list),
                "difficulty": map_difficulty(sample["difficulty"]),
                "mode_selection": map_execution(sample["execution"])
            }
            cleaned_dataset.append(mapped_sample)
            
            subtopic_counts[sub_topic_val] = subtopic_counts.get(sub_topic_val, 0) + 1
            
    print(f"\n[STATISTICS] Total Samples Generated: {len(dataset)}")
    print(f"[STATISTICS] Semantically Unique Samples: {len(cleaned_dataset)}")
    uniqueness_ratio = (len(cleaned_dataset) / len(dataset)) * 100
    print(f"[STATISTICS] Semantic Uniqueness Ratio: {uniqueness_ratio:.2f}%\n")
    
    # Verify subtopic distribution
    print("Verifying subtopic sample counts...")
    underrepresented = []
    for topic, subtasks in VALID_SUBTASKS.items():
        for subtask in subtasks:
            count = subtopic_counts.get(subtask, 0)
            print(f"  - {subtask}: {count} samples")
            if count < 150:
                underrepresented.append(f"{subtask} ({count} < 150)")
            elif count < 200:
                print(f"    [WARNING] {subtask} is below the preferred 200 threshold ({count})")
                
    if underrepresented:
        print(f"[WARNING] Some subtopics have fewer than 150 samples: {', '.join(underrepresented)}")
        # We don't raise exception here to allow training code path to run but print loud warnings
        
    # Validate each sample before saving
    print("Validating dataset matrix...")
    for idx, sample in enumerate(cleaned_dataset):
        topic = sample["topic"]
        sub_topics = sample["sub_topic"]
        if topic not in VALID_SUBTASKS:
            raise Exception(f"Invalid topic: {topic} at sample {idx}")
        for sub_topic in sub_topics:
            if sub_topic not in VALID_SUBTASKS[topic]:
                raise Exception(f"Invalid sub_topic '{sub_topic}' for topic '{topic}' at sample {idx}")
            
    # Save dataset.json
    dataset_path = "data/dataset.json"
    with open(dataset_path, "w", encoding="utf-8") as f:
        json.dump(cleaned_dataset, f, indent=2, ensure_ascii=False)
    print(f"Dataset successfully saved to {dataset_path}")

    # Generate adversarial test set
    adversarial_path = "data/adversarial_test_set.json"
    adversarial_samples = []
    custom_adversarials = generate_hard_negatives() + generate_boundary_negatives()
    for idx, s in enumerate(custom_adversarials):
        prompt = translate_to_english(s["prompt"])
        sub_topic_list = [s["sub_task"]]
        mapped_s = {
            "schema_version": "2.0",
            "prompt": prompt + " - test query",
            "topic": s["task"],
            "sub_topic": sub_topic_list,
            "skill_req": assign_skills(prompt, s["task"], sub_topic_list),
            "difficulty": map_difficulty(s["difficulty"]),
            "mode_selection": map_execution(s["execution"])
        }
        adversarial_samples.append(mapped_s)
        
    with open(adversarial_path, "w", encoding="utf-8") as f:
        json.dump(adversarial_samples, f, indent=2, ensure_ascii=False)
    print(f"Adversarial test set saved to {adversarial_path}")

if __name__ == "__main__":
    main()
