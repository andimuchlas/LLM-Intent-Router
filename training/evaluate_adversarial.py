import os
import json
import pickle
import shutil
import torch
import numpy as np
import torch.nn as nn
from transformers import AutoTokenizer, DistilBertModel
from sklearn.metrics import accuracy_score, classification_report

class MultiTaskDistilBert(nn.Module):
    def __init__(self, model_name, num_labels_dict):
        super().__init__()
        self.distilbert = DistilBertModel.from_pretrained(model_name)
        self.pre_classifier = nn.Linear(self.distilbert.config.hidden_size, self.distilbert.config.hidden_size)
        self.relu = nn.ReLU()
        self.dropout = nn.Dropout(0.2)
        
        # Standard heads: task, sub_task, execution
        self.heads = nn.ModuleDict({
            task: nn.Linear(self.distilbert.config.hidden_size, num_classes)
            for task, num_classes in num_labels_dict.items() if task != "difficulty"
        })
        
        # Deeper difficulty head conditioned on task + sub-task logits
        task_dim = num_labels_dict["task"]
        sub_task_dim = num_labels_dict["sub_task"]
        difficulty_input_dim = self.distilbert.config.hidden_size + task_dim + sub_task_dim
        
        self.heads["difficulty"] = nn.Sequential(
            nn.Linear(difficulty_input_dim, 256),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(256, num_labels_dict["difficulty"])
        )
        
    def forward(self, input_ids, attention_mask=None, **kwargs):
        outputs = self.distilbert(input_ids=input_ids, attention_mask=attention_mask)
        hidden_state = outputs[0]
        pooled_output = hidden_state[:, 0]
        pooled_output = self.pre_classifier(pooled_output)
        pooled_output = self.relu(pooled_output)
        pooled_output = self.dropout(pooled_output)
        
        logits_task = self.heads["task"](pooled_output)
        logits_sub_task = self.heads["sub_task"](pooled_output)
        logits_execution = self.heads["execution"](pooled_output)
        
        # Concatenate task & sub-task logits (detached) with pooled_output for difficulty
        diff_input = torch.cat([pooled_output, logits_task.detach(), logits_sub_task.detach()], dim=-1)
        logits_difficulty = self.heads["difficulty"](diff_input)
        
        return logits_task, logits_sub_task, logits_difficulty, logits_execution

def run_adversarial_evaluation():
    print("=== Running Adversarial Regression Evaluation ===")
    
    # 1. Read VERSION
    version_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "VERSION")
    if os.path.exists(version_path):
        with open(version_path, "r") as f:
            version = f.read().strip()
    else:
        version = "v6"
        
    model_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "models", "checkpoints", f"distilbert_{version}")
    label_encoders_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "models", "encoders", "label_encoders.pkl")
    adversarial_set_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "adversarial_test_set.json")
    
    if not os.path.exists(model_dir):
        raise FileNotFoundError(f"Trained model not found at {model_dir}")
    if not os.path.exists(label_encoders_path):
        raise FileNotFoundError(f"Label encoders not found at {label_encoders_path}")
    if not os.path.exists(adversarial_set_path):
        raise FileNotFoundError(f"Adversarial test set not found at {adversarial_set_path}")
        
    # 2. Load Label Encoders
    with open(label_encoders_path, "rb") as f:
        encoders = pickle.load(f)
    num_labels_dict = {task: len(encoders[task].classes_) for task in encoders}
    
    # 3. Load Model and Tokenizer
    print(f"Loading tokenizer and model from {model_dir}...")
    tokenizer = AutoTokenizer.from_pretrained(model_dir)
    model = MultiTaskDistilBert("distilbert-base-multilingual-cased", num_labels_dict)
    
    # Load state dict
    state_dict_path = os.path.join(model_dir, "pytorch_model.bin")
    model.load_state_dict(torch.load(state_dict_path, map_location="cpu"))
    
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model.to(device)
    model.eval()
    
    # 4. Load Adversarial Test Set
    with open(adversarial_set_path, "r", encoding="utf-8") as f:
        adversarial_data = json.load(f)
        
    prompts = [x["prompt"] for x in adversarial_data]
    
    # Encodings and true labels for all 5 heads
    y_true_sub_task = encoders["sub_task"].transform([x["sub_task"] for x in adversarial_data])
    
    # 5. Run inference in batches
    print(f"Evaluating {len(prompts)} adversarial prompts on device: {device.upper()}...")
    y_pred_sub_task = []
    
    batch_size = 32
    for i in range(0, len(prompts), batch_size):
        batch_prompts = prompts[i:i+batch_size]
        inputs = tokenizer(
            batch_prompts,
            return_tensors="pt",
            truncation=True,
            padding=True,
            max_length=128
        ).to(device)
        
        with torch.no_grad():
            _, logits_sub_task, _, _ = model(**inputs)
            preds = torch.argmax(logits_sub_task, dim=-1).cpu().numpy()
            y_pred_sub_task.extend(preds)
            
    # 6. Calculate Accuracy on key sub_task head
    accuracy = accuracy_score(y_true_sub_task, y_pred_sub_task)
    print(f"\nAdversarial Sub-Task Classification Accuracy: {accuracy:.4f}")
    
    # Print report
    print("\nClassification Report (Sub-Task):")
    print(classification_report(y_true_sub_task, y_pred_sub_task, labels=np.arange(len(encoders["sub_task"].classes_)), target_names=encoders["sub_task"].classes_))
    
    # 7. Deployment Gate Check (Sub-task accuracy threshold)
    THRESHOLD = 0.80
    if accuracy >= THRESHOLD:
        print(f"SUCCESS: Model passed the adversarial gate (accuracy {accuracy:.4f} >= {THRESHOLD:.2f}).")
        
        # Parse version integer to auto-increment
        if version.startswith("v") and version[1:].isdigit():
            current_num = int(version[1:])
            next_version = f"v{current_num + 1}"
        else:
            next_version = "v7"
            
        print(f"Auto-incrementing model version from {version} to {next_version} in VERSION file...")
        with open(version_path, "w") as f:
            f.write(next_version)
            
        # Copy label_encoders.pkl and training time txt into the model output directory for completeness
        shutil.copy(label_encoders_path, os.path.join(model_dir, "label_encoders.pkl"))
        
        print("Model version successfully promoted and cataloged.")
    else:
        print(f"FAILURE: Model failed the adversarial gate (accuracy {accuracy:.4f} < {THRESHOLD:.2f}).")
        exit(1)

if __name__ == "__main__":
    run_adversarial_evaluation()
