import json
import os
import time
import pickle
import pandas as pd
import numpy as np
import torch
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score, f1_score, precision_recall_fscore_support
from transformers import AutoTokenizer, AutoModelForSequenceClassification

def load_data_split():
    dataset_path = os.path.join("data", "dataset.json")
    label_encoder_path = os.path.join("models", "encoders", "label_encoder.pkl")
    
    with open(dataset_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    df = pd.DataFrame(data)
    
    # Strip suffixes to be consistent
    df['prompt_clean'] = df['prompt'].str.replace(r"\s*\(\d{5}\)$", "", regex=True)
    
    X = df['prompt_clean'].tolist()
    y = df['intent'].tolist()
    
    with open(label_encoder_path, "rb") as f:
        label_encoder = pickle.load(f)
    y_encoded = label_encoder.transform(y)
    
    # Recreate the exact same test split as training scripts
    _, X_test, _, y_test = train_test_split(
        X, y_encoded, test_size=0.20, stratify=y_encoded, random_state=42
    )
    
    return X_test, y_test, label_encoder

def get_directory_size(path):
    total_size = 0
    if os.path.isfile(path):
        return os.path.getsize(path)
    for dirpath, _, filenames in os.walk(path):
        for f in filenames:
            fp = os.path.join(dirpath, f)
            # skip symbolic links
            if not os.path.islink(fp):
                total_size += os.path.getsize(fp)
    return total_size

def run_evaluation():
    print("=== Model Comparison and Error Analysis ===")
    
    # 1. Load data split
    X_test, y_test, label_encoder = load_data_split()
    classes = label_encoder.classes_
    
    # 2. Evaluate Baseline
    print("Loading Baseline model...")
    with open(os.path.join("models", "encoders", "tfidf.pkl"), "rb") as f:
        tfidf = pickle.load(f)
    with open(os.path.join("models", "encoders", "logistic_regression.pkl"), "rb") as f:
        lr = pickle.load(f)
        
    # Measure baseline training time
    if os.path.exists(os.path.join("models", "encoders", "baseline_training_time.txt")):
        with open(os.path.join("models", "encoders", "baseline_training_time.txt"), "r") as f:
            baseline_train_time = float(f.read().strip())
    else:
        baseline_train_time = 0.0
        
    # Measure baseline inference latency
    start_inf = time.time()
    X_test_vec = tfidf.transform(X_test)
    baseline_preds = lr.predict(X_test_vec)
    baseline_probs = lr.predict_proba(X_test_vec)
    baseline_inf_time = (time.time() - start_inf) / len(X_test) * 1000 # in ms
    
    baseline_acc = accuracy_score(y_test, baseline_preds)
    baseline_f1 = f1_score(y_test, baseline_preds, average='weighted')
    
    # Calculate baseline size
    baseline_size = get_directory_size(os.path.join("models", "encoders", "tfidf.pkl")) + \
                    get_directory_size(os.path.join("models", "encoders", "logistic_regression.pkl"))
    baseline_size_mb = baseline_size / (1024 * 1024)
    
    # 3. Evaluate DistilBERT
    print("Loading DistilBERT model...")
    distilbert_path = os.path.join("models", "checkpoints", "distilbert_v15")
    tokenizer = AutoTokenizer.from_pretrained(distilbert_path)
    db_model = AutoModelForSequenceClassification.from_pretrained(distilbert_path)
    
    device = "cuda" if torch.cuda.is_available() else "cpu"
    db_model.to(device)
    db_model.eval()
    
    # Measure DistilBERT training time
    if os.path.exists(os.path.join("models", "encoders", "distilbert_training_time.txt")):
        with open(os.path.join("models", "encoders", "distilbert_training_time.txt"), "r") as f:
            db_train_time = float(f.read().strip())
    else:
        db_train_time = 0.0
        
    # Measure DistilBERT inference latency
    db_preds = []
    db_probs = []
    start_inf = time.time()
    with torch.no_grad():
        for text in X_test:
            inputs = tokenizer(text, return_tensors="pt", truncation=True, padding=True, max_length=128).to(device)
            outputs = db_model(**inputs)
            prob = torch.nn.functional.softmax(outputs.logits, dim=-1).cpu().numpy()[0]
            pred = np.argmax(prob)
            db_preds.append(pred)
            db_probs.append(prob)
    db_inf_time = (time.time() - start_inf) / len(X_test) * 1000 # in ms
    db_preds = np.array(db_preds)
    
    db_acc = accuracy_score(y_test, db_preds)
    db_f1 = f1_score(y_test, db_preds, average='weighted')
    
    # Calculate DistilBERT size
    db_size = get_directory_size(distilbert_path)
    db_size_mb = db_size / (1024 * 1024)
    
    # 4. Generate comparison table
    comparison_data = {
        "Model": ["TF-IDF + Logistic Regression", "DistilBERT (English)"],
        "Accuracy": [f"{baseline_acc:.4f}", f"{db_acc:.4f}"],
        "Weighted F1": [f"{baseline_f1:.4f}", f"{db_f1:.4f}"],
        "Training Time (s)": [f"{baseline_train_time:.2f}", f"{db_train_time:.2f}"],
        "Avg Inference Latency (ms)": [f"{baseline_inf_time:.4f}", f"{db_inf_time:.4f}"],
        "Model Size (MB)": [f"{baseline_size_mb:.2f}", f"{db_size_mb:.2f}"]
    }
    
    df_compare = pd.DataFrame(comparison_data)
    print("\n--- MODEL COMPARISON TABLE ---")
    print(df_compare.to_string(index=False))
    
    df_compare.to_csv(os.path.join("reports", "comparison_report.csv"), index=False)
    print("\nSaved comparison report to reports/comparison_report.csv")
    
    # 5. Error Analysis
    print("\n--- ERROR ANALYSIS ---")
    
    # Find lowest performing classes for both models
    baseline_prec, baseline_rec, baseline_f1_class, _ = precision_recall_fscore_support(y_test, baseline_preds)
    db_prec, db_rec, db_f1_class, _ = precision_recall_fscore_support(y_test, db_preds)
    
    baseline_f1_dict = dict(zip(classes, baseline_f1_class))
    db_f1_dict = dict(zip(classes, db_f1_class))
    
    print("\nLowest performing classes (F1-score):")
    print("  Baseline model:")
    for cls, val in sorted(baseline_f1_dict.items(), key=lambda x: x[1])[:3]:
        print(f"    - {cls}: {val:.4f}")
    print("  DistilBERT model:")
    for cls, val in sorted(db_f1_dict.items(), key=lambda x: x[1])[:3]:
        print(f"    - {cls}: {val:.4f}")
        
    # Find confusion pairs (predicted as Y when actual is X)
    baseline_confused = []
    db_confused = []
    for i in range(len(y_test)):
        actual = y_test[i]
        base_p = baseline_preds[i]
        db_p = db_preds[i]
        
        if actual != base_p:
            baseline_confused.append((classes[actual], classes[base_p]))
        if actual != db_p:
            db_confused.append((classes[actual], classes[db_p]))
            
    from collections import Counter
    print("\nMost common confusions (Actual -> Predicted):")
    print("  Baseline model:")
    for (act, pred), count in Counter(baseline_confused).most_common(3):
        print(f"    - {act} -> {pred}: {count} times")
    print("  DistilBERT model:")
    for (act, pred), count in Counter(db_confused).most_common(3):
        print(f"    - {act} -> {pred}: {count} times")
        
    # Identify candidates for mislabeled samples
    # Criteria: Both models predicted the same class, which differs from the ground truth.
    # Often, if both baseline and transformer agree on an incorrect class, it's a labeling error.
    mislabeled_candidates = []
    for i in range(len(y_test)):
        actual = y_test[i]
        base_p = baseline_preds[i]
        db_p = db_preds[i]
        
        if base_p == db_p and actual != base_p:
            mislabeled_candidates.append({
                "sample": X_test[i],
                "ground_truth": classes[actual],
                "predicted_intent": classes[base_p],
                "baseline_confidence": float(np.max(baseline_probs[i])),
                "distilbert_confidence": float(np.max(db_probs[i]))
            })
            
    print(f"\nFound {len(mislabeled_candidates)} candidates for potentially mislabeled samples.")
    if mislabeled_candidates:
        print("\nExamples of potentially mislabeled samples (where both models agree on the correction):")
        # Print top 5 ordered by product of confidences
        sorted_candidates = sorted(mislabeled_candidates, key=lambda x: x["baseline_confidence"] * x["distilbert_confidence"], reverse=True)
        for i, cand in enumerate(sorted_candidates[:5]):
            print(f"  {i+1}. Prompt: \"{cand['sample']}\"")
            print(f"     Ground Truth: {cand['ground_truth']}")
            print(f"     Predicted Correction: {cand['predicted_intent']}")
            print(f"     Confidences: Baseline={cand['baseline_confidence']:.2f}, DistilBERT={cand['distilbert_confidence']:.2f}\n")
            
        with open(os.path.join("reports", "error_analysis.json"), "w") as f:
            json.dump(mislabeled_candidates, f, indent=2)
            
if __name__ == "__main__":
    run_evaluation()
