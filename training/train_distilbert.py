import json
import os
import pickle
import shutil
import time
import pandas as pd
import numpy as np
import torch
import torch.nn as nn
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score, f1_score
from transformers import (
    AutoTokenizer, 
    DistilBertModel, 
    Trainer, 
    TrainingArguments,
    EarlyStoppingCallback,
    TrainerCallback
)

class MultiTaskDataset(torch.utils.data.Dataset):
    def __init__(self, encodings, labels_topic, labels_sub_topic, labels_skill_req, labels_difficulty, labels_mode_selection):
        self.encodings = encodings
        self.labels_topic = labels_topic
        self.labels_sub_topic = labels_sub_topic
        self.labels_skill_req = labels_skill_req
        self.labels_difficulty = labels_difficulty
        self.labels_mode_selection = labels_mode_selection

    def __getitem__(self, idx):
        item = {key: torch.tensor(val[idx]) for key, val in self.encodings.items()}
        item['labels_topic'] = torch.tensor(self.labels_topic[idx], dtype=torch.long)
        item['labels_sub_topic'] = torch.tensor(self.labels_sub_topic[idx], dtype=torch.float)
        item['labels_skill_req'] = torch.tensor(self.labels_skill_req[idx], dtype=torch.float)
        item['labels_difficulty'] = torch.tensor(self.labels_difficulty[idx], dtype=torch.float)
        item['labels_mode_selection'] = torch.tensor(self.labels_mode_selection[idx], dtype=torch.long)
        return item

    def __len__(self):
        return len(self.labels_sub_topic)

class MultiTaskDistilBert(nn.Module):
    def __init__(self, model_name, num_labels_dict):
        super().__init__()
        self.distilbert = DistilBertModel.from_pretrained(model_name)
        self.pre_classifier = nn.Linear(self.distilbert.config.hidden_size, self.distilbert.config.hidden_size)
        self.relu = nn.ReLU()
        self.dropout = nn.Dropout(0.2)
        
        # Topic, sub_topic, skill_req, mode_selection heads
        self.heads = nn.ModuleDict({
            task: nn.Linear(self.distilbert.config.hidden_size, num_classes)
            for task, num_classes in num_labels_dict.items() if task != "difficulty"
        })
        
        # Difficulty head conditioned on topic + sub-topic logits
        topic_dim = num_labels_dict["topic"]
        sub_topic_dim = num_labels_dict["sub_topic"]
        difficulty_input_dim = self.distilbert.config.hidden_size + topic_dim + sub_topic_dim
        
        # Regression difficulty output (normalized [0, 1] output)
        self.heads["difficulty"] = nn.Sequential(
            nn.Linear(difficulty_input_dim, 256),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(256, 1)
        )
        
    def forward(self, input_ids, attention_mask=None, **kwargs):
        outputs = self.distilbert(input_ids=input_ids, attention_mask=attention_mask)
        hidden_state = outputs[0]
        pooled_output = hidden_state[:, 0]
        pooled_output = self.pre_classifier(pooled_output)
        pooled_output = self.relu(pooled_output)
        pooled_output = self.dropout(pooled_output)
        
        logits_topic = self.heads["topic"](pooled_output)
        logits_sub_topic = self.heads["sub_topic"](pooled_output)
        logits_skill_req = self.heads["skill_req"](pooled_output)
        logits_mode_selection = self.heads["mode_selection"](pooled_output)
        
        # Concatenate topic & sub-topic logits (detached) with pooled_output for difficulty
        diff_input = torch.cat([pooled_output, logits_topic.detach(), logits_sub_topic.detach()], dim=-1)
        raw_difficulty = self.heads["difficulty"](diff_input).squeeze(-1)
        
        # Bounded between 0.0 and 1.0 via Sigmoid
        logits_difficulty = torch.sigmoid(raw_difficulty)
        
        return logits_topic, logits_sub_topic, logits_skill_req, logits_difficulty, logits_mode_selection

class MultiTaskTrainer(Trainer):
    def __init__(self, *args, pos_weight_sub_topic=None, pos_weight_skill_req=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.pos_weight_sub_topic = pos_weight_sub_topic
        self.pos_weight_skill_req = pos_weight_skill_req

    def create_optimizer(self):
        if self.optimizer is None:
            decay_parameters = self.get_decay_parameter_names(self.model)
            backbone_params = []
            head_params = []
            for name, param in self.model.named_parameters():
                if not param.requires_grad:
                     continue
                if "distilbert" in name:
                    backbone_params.append(param)
                else:
                    head_params.append(param)
            
            optimizer_grouped_parameters = [
                {
                    "params": backbone_params,
                    "weight_decay": self.args.weight_decay,
                    "lr": self.args.learning_rate,
                },
                {
                    "params": head_params,
                    "weight_decay": self.args.weight_decay,
                    "lr": 1e-3,  # Elevated LR for classifier heads
                }
            ]
            optimizer_cls, optimizer_kwargs = Trainer.get_optimizer_cls_and_kwargs(self.args)
            self.optimizer = optimizer_cls(optimizer_grouped_parameters, **optimizer_kwargs)
        return self.optimizer

    def compute_loss(self, model, inputs, return_outputs=False, **kwargs):
        labels_topic = inputs.pop("labels_topic")
        labels_sub_topic = inputs.pop("labels_sub_topic")
        labels_skill_req = inputs.pop("labels_skill_req")
        labels_difficulty = inputs.pop("labels_difficulty")
        labels_mode_selection = inputs.pop("labels_mode_selection")
        
        logits_topic, logits_sub_topic, logits_skill_req, logits_difficulty, logits_mode_selection = model(**inputs)
        
        device = logits_sub_topic.device
        pos_weight_sub = self.pos_weight_sub_topic.to(device) if self.pos_weight_sub_topic is not None else None
        pos_weight_skill = self.pos_weight_skill_req.to(device) if self.pos_weight_skill_req is not None else None
        
        loss_fn_cls = nn.CrossEntropyLoss()
        loss_fn_sub_topic = nn.BCEWithLogitsLoss(pos_weight=pos_weight_sub)
        loss_fn_skill_req = nn.BCEWithLogitsLoss(pos_weight=pos_weight_skill)
        loss_fn_reg = nn.HuberLoss(delta=0.05)
        
        loss_topic = loss_fn_cls(logits_topic, labels_topic)
        loss_sub_topic = loss_fn_sub_topic(logits_sub_topic, labels_sub_topic)
        loss_skill = loss_fn_skill_req(logits_skill_req, labels_skill_req)
        # Normalize continuous difficulty values to [0, 1] range
        loss_difficulty = loss_fn_reg(logits_difficulty, labels_difficulty / 100.0)
        loss_mode_selection = loss_fn_cls(logits_mode_selection, labels_mode_selection)
        
        # Combined weighted loss
        loss = 1.0 * loss_topic + 0.8 * loss_sub_topic + 0.5 * loss_skill + 1.5 * loss_difficulty + 0.7 * loss_mode_selection
        
        return (loss, (logits_topic, logits_sub_topic, logits_skill_req, logits_difficulty, logits_mode_selection)) if return_outputs else loss

    def prediction_step(self, model, inputs, prediction_loss_only, ignore_keys=None, **kwargs):
        labels_topic = inputs.get("labels_topic")
        labels_sub_topic = inputs.get("labels_sub_topic")
        labels_skill_req = inputs.get("labels_skill_req")
        labels_difficulty = inputs.get("labels_difficulty")
        labels_mode_selection = inputs.get("labels_mode_selection")
        
        with torch.no_grad():
            inputs_model = {k: v for k, v in inputs.items() if not k.startswith("labels_")}
            device = next(model.parameters()).device
            inputs_model = {k: v.to(device) for k, v in inputs_model.items()}
            logits_topic, logits_sub_topic, logits_skill_req, logits_difficulty, logits_mode_selection = model(**inputs_model)
            
        loss = None
        if labels_sub_topic is not None:
            labels_topic = labels_topic.to(device)
            labels_sub_topic = labels_sub_topic.to(device)
            labels_skill_req = labels_skill_req.to(device)
            labels_difficulty = labels_difficulty.to(device)
            labels_mode_selection = labels_mode_selection.to(device)
            
            pos_weight_sub = self.pos_weight_sub_topic.to(device) if self.pos_weight_sub_topic is not None else None
            pos_weight_skill = self.pos_weight_skill_req.to(device) if self.pos_weight_skill_req is not None else None
            
            loss_fn_cls = nn.CrossEntropyLoss()
            loss_fn_sub_topic = nn.BCEWithLogitsLoss(pos_weight=pos_weight_sub)
            loss_fn_skill_req = nn.BCEWithLogitsLoss(pos_weight=pos_weight_skill)
            loss_fn_reg = nn.HuberLoss(delta=0.05)
            
            loss_topic = loss_fn_cls(logits_topic, labels_topic)
            loss_sub_topic = loss_fn_sub_topic(logits_sub_topic, labels_sub_topic)
            loss_skill = loss_fn_skill_req(logits_skill_req, labels_skill_req)
            loss_difficulty = loss_fn_reg(logits_difficulty, labels_difficulty / 100.0)
            loss_mode_selection = loss_fn_cls(logits_mode_selection, labels_mode_selection)
            loss = 1.0 * loss_topic + 0.8 * loss_sub_topic + 0.5 * loss_skill + 1.5 * loss_difficulty + 0.7 * loss_mode_selection
            
        if prediction_loss_only:
            return (loss, None, None)
            
        return (
            loss, 
            (logits_topic, logits_sub_topic, logits_skill_req, logits_difficulty, logits_mode_selection), 
            (labels_topic, labels_sub_topic, labels_skill_req, labels_difficulty, labels_mode_selection)
        )

class CleanupCallback(TrainerCallback):
    def on_save(self, args, state, control, **kwargs):
        output_dir = args.output_dir
        if not os.path.exists(output_dir):
            return
        
        print("CleanupCallback: Checking for optimizer states to delete...")
        for root, dirs, files in os.walk(output_dir):
            for d in dirs:
                if d.startswith("checkpoint-"):
                    checkpoint_path = os.path.join(root, d)
                    for file_to_delete in ["optimizer.pt", "scheduler.pt", "rng_state.pth"]:
                        fp = os.path.join(checkpoint_path, file_to_delete)
                        if os.path.exists(fp):
                            try:
                                os.remove(fp)
                                print(f"CleanupCallback: Deleted {fp}")
                            except Exception as e:
                                print(f"CleanupCallback: Failed to delete {fp}: {e}")

class FreezeCallback(TrainerCallback):
    def on_epoch_begin(self, args, state, control, model=None, **kwargs):
        if state.epoch is not None and model is not None:
            epoch = int(round(state.epoch))
            if epoch < 2:
                print(f"Epoch {epoch}: Freezing DistilBERT backbone layers...")
                for param in model.distilbert.parameters():
                    param.requires_grad = False
            else:
                print(f"Epoch {epoch}: Unfreezing DistilBERT backbone layers...")
                for param in model.distilbert.parameters():
                    param.requires_grad = True

# Helper to read encoders inside compute_metrics or dynamically pass classes
encoders_loaded = None
def get_encoders():
    global encoders_loaded
    if encoders_loaded is None:
        try:
            with open(os.path.join("models", "encoders", "label_encoders.pkl"), "rb") as f:
                encoders_loaded = pickle.load(f)
        except:
            pass
    return encoders_loaded

def compute_metrics(eval_pred):
    predictions, labels = eval_pred
    logits_topic, logits_sub_topic, logits_skill_req, logits_difficulty, logits_mode_selection = predictions
    labels_topic, labels_sub_topic, labels_skill_req, labels_difficulty, labels_mode_selection = labels
    
    preds_topic = np.argmax(logits_topic, axis=1)
    preds_sub_topic = (logits_sub_topic >= 0.0).astype(int)
    preds_skill_req = (logits_skill_req >= 0.0).astype(int)
    preds_mode_selection = np.argmax(logits_mode_selection, axis=1)
    
    acc_topic = accuracy_score(labels_topic, preds_topic)
    acc_mode_selection = accuracy_score(labels_mode_selection, preds_mode_selection)
    
    f1_sub_topic_macro = f1_score(labels_sub_topic, preds_sub_topic, average='macro', zero_division=0)
    f1_sub_topic_micro = f1_score(labels_sub_topic, preds_sub_topic, average='micro', zero_division=0)
    f1_skill_macro = f1_score(labels_skill_req, preds_skill_req, average='macro', zero_division=0)
    
    # Scale back to 0-100 to compute MAE
    mae_difficulty = np.mean(np.abs(logits_difficulty * 100.0 - labels_difficulty))
    
    # Log detailed F1 report per subtopic and print occasionally
    encoders = get_encoders()
    if encoders and "sub_topic" in encoders:
        sub_topic_names = encoders["sub_topic"].classes_
        print("\n--- Validation F1 Score Per Sub-Topic ---")
        for i, name in enumerate(sub_topic_names):
            class_f1 = f1_score(labels_sub_topic[:, i], preds_sub_topic[:, i], zero_division=0)
            if class_f1 < 0.60:
                print(f"  [LOW PERFORMING] {name}: {class_f1:.4f}")
            else:
                print(f"  {name}: {class_f1:.4f}")
        print("------------------------------------------\n")
        
    # Topic Confusion Matrix to verify boundary classes
    if encoders and "topic" in encoders:
        cm = confusion_matrix(labels_topic, preds_topic)
        print("\n--- Topic Confusion Matrix ---")
        print(cm)
        print("--------------------------------\n")
        
    # Custom weighted acceptance metric:
    # 0.6 * topic_acc + 0.3 * mode_f1 + 0.1 * (1.0 - diff_mae/100.0)
    f1_mode = f1_score(labels_mode_selection, preds_mode_selection, average='macro', zero_division=0)
    weighted_score = 0.6 * acc_topic + 0.3 * f1_mode + 0.1 * (1.0 - min(1.0, mae_difficulty / 100.0))
    
    return {
        "topic_accuracy": acc_topic,
        "sub_topic_macro_f1": f1_sub_topic_macro,
        "sub_topic_micro_f1": f1_sub_topic_micro,
        "skill_req_macro_f1": f1_skill_macro,
        "difficulty_mae": mae_difficulty,
        "mode_selection_accuracy": acc_mode_selection,
        "weighted_score": weighted_score,
        "accuracy": weighted_score  # mapped to metric_for_best_model
    }

def train_distilbert():
    print("=== Training Multi-Task DistilBERT Classifier (5 Heads) ===")
    
    # Load VERSION
    version_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "VERSION")
    if os.path.exists(version_path):
        with open(version_path, "r") as f:
            version = f.read().strip()
    else:
        version = "v15"
        
    dataset_path = os.path.join("data", "dataset.json")
    label_encoders_path = os.path.join("models", "encoders", "label_encoders.pkl")
    output_model_dir = os.path.join("models", "checkpoints", f"distilbert_{version}")
    os.makedirs(output_model_dir, exist_ok=True)
    os.makedirs("reports", exist_ok=True)
    
    if not os.path.exists(dataset_path):
        raise FileNotFoundError(f"{dataset_path} not found.")
        
    with open(dataset_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    df = pd.DataFrame(data)
    
    X = df['prompt'].tolist()
    
    # Encode all labels
    from sklearn.preprocessing import LabelEncoder, MultiLabelBinarizer
    encoders = {}
    encoded_labels = {}
    
    # Encode single-label tasks: topic, mode_selection
    for task in ["topic", "mode_selection"]:
        encoders[task] = LabelEncoder()
        encoded_labels[task] = encoders[task].fit_transform(df[task])
        print(f"Task '{task}' encoded classes: {encoders[task].classes_}")
        
    # Encode multi-label tasks: sub_topic, skill_req
    from generators.common import VALID_SUBTASKS
    all_subtopics = []
    for topic_key, sub_list in VALID_SUBTASKS.items():
        all_subtopics.extend(sub_list)
    encoders["sub_topic"] = MultiLabelBinarizer(classes=all_subtopics)
    encoded_labels["sub_topic"] = encoders["sub_topic"].fit_transform(df["sub_topic"])
    print(f"Task 'sub_topic' encoded classes count: {len(encoders['sub_topic'].classes_)}")
    
    encoders["skill_req"] = MultiLabelBinarizer(classes=["NONE", "WEB_SEARCH", "VISION", "IMAGE_GENERATION", "CODE_EXECUTION", "DOCUMENT_PARSE", "RAG", "API_CALL"])
    encoded_labels["skill_req"] = encoders["skill_req"].fit_transform(df["skill_req"])
    print(f"Task 'skill_req' encoded classes count: {len(encoders['skill_req'].classes_)}")
        
    # Save encoders
    os.makedirs("models", exist_ok=True)
    with open(label_encoders_path, "wb") as f:
        pickle.dump(encoders, f)
        
    num_labels_dict = {task: len(encoders[task].classes_) for task in encoders}
    num_labels_dict["difficulty"] = 1
    
    # Encode continuous difficulty values
    encoded_labels["difficulty"] = df["difficulty"].astype(float).tolist()
    
    # Train-test split
    indices = np.arange(len(X))
    train_idx, test_idx = train_test_split(
        indices, test_size=0.20, stratify=encoded_labels["topic"], random_state=42
    )
    
    X_train = [X[i] for i in train_idx]
    X_test = [X[i] for i in test_idx]
    
    y_train = {
        "topic": encoded_labels["topic"][train_idx],
        "sub_topic": encoded_labels["sub_topic"][train_idx],
        "skill_req": encoded_labels["skill_req"][train_idx],
        "difficulty": np.array(encoded_labels["difficulty"])[train_idx],
        "mode_selection": encoded_labels["mode_selection"][train_idx]
    }
    y_test = {
        "topic": encoded_labels["topic"][test_idx],
        "sub_topic": encoded_labels["sub_topic"][test_idx],
        "skill_req": encoded_labels["skill_req"][test_idx],
        "difficulty": np.array(encoded_labels["difficulty"])[test_idx],
        "mode_selection": encoded_labels["mode_selection"][test_idx]
    }
    
    # Calculate class-wise pos_weight for sub_topic and skill_req to counter remaining imbalance
    sub_topic_pos = y_train["sub_topic"].sum(axis=0)
    sub_topic_neg = len(y_train["sub_topic"]) - sub_topic_pos
    pos_weight_sub_topic = torch.clamp(torch.tensor(sub_topic_neg / (sub_topic_pos + 1e-5), dtype=torch.float), 1.0, 20.0)

    skill_pos = y_train["skill_req"].sum(axis=0)
    skill_neg = len(y_train["skill_req"]) - skill_pos
    pos_weight_skill = torch.clamp(torch.tensor(skill_neg / (skill_pos + 1e-5), dtype=torch.float), 1.0, 20.0)

    model_name = "distilbert-base-uncased"
    print(f"Loading tokenizer: {model_name}")
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    
    print("Tokenizing datasets...")
    train_encodings = tokenizer(X_train, truncation=True, padding=True, max_length=80)
    test_encodings = tokenizer(X_test, truncation=True, padding=True, max_length=80)
    
    train_dataset = MultiTaskDataset(
        train_encodings,
        y_train["topic"],
        y_train["sub_topic"],
        y_train["skill_req"],
        y_train["difficulty"],
        y_train["mode_selection"]
    )
    test_dataset = MultiTaskDataset(
        test_encodings,
        y_test["topic"],
        y_test["sub_topic"],
        y_test["skill_req"],
        y_test["difficulty"],
        y_test["mode_selection"]
    )
    
    print("Loading MultiTaskDistilBert...")
    model = MultiTaskDistilBert(model_name, num_labels_dict)
    
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Using device: {device.upper()}")
    model.to(device)
    
    training_args = TrainingArguments(
        output_dir="./results",
        num_train_epochs=10,
        per_device_train_batch_size=16,
        per_device_eval_batch_size=16,
        learning_rate=2e-5,
        weight_decay=0.01,
        eval_strategy="epoch",
        save_strategy="epoch",
        logging_dir="./logs",
        logging_steps=10,
        load_best_model_at_end=True,
        metric_for_best_model="weighted_score",
        greater_is_better=True,
        report_to="none",
        remove_unused_columns=False,
        lr_scheduler_type="cosine",
        warmup_ratio=0.10,
        max_grad_norm=1.0,
        label_names=["labels_topic", "labels_sub_topic", "labels_skill_req", "labels_difficulty", "labels_mode_selection"]
    )
    
    trainer = MultiTaskTrainer(
        model=model,
        args=training_args,
        train_dataset=train_dataset,
        eval_dataset=test_dataset,
        compute_metrics=compute_metrics,
        callbacks=[CleanupCallback(), FreezeCallback(), EarlyStoppingCallback(early_stopping_patience=3)],
        pos_weight_sub_topic=pos_weight_sub_topic,
        pos_weight_skill_req=pos_weight_skill
    )
    
    print("Starting Multi-Task DistilBERT fine-tuning...")
    start_time = time.time()
    trainer.train()
    training_time = time.time() - start_time
    print(f"Multi-Task DistilBERT training completed in {training_time:.2f} seconds.")
    
    # Save training time
    with open(os.path.join("models", "encoders", "distilbert_training_time.txt"), "w") as f:
        f.write(f"{training_time:.4f}")
        
    # Save fine-tuned model and tokenizer
    temp_model_dir = output_model_dir + "_tmp"
    if os.path.exists(temp_model_dir):
        shutil.rmtree(temp_model_dir)
    os.makedirs(temp_model_dir, exist_ok=True)
 
    print(f"Saving model artifacts to {temp_model_dir} (temp)...")
    torch.save(model.state_dict(), os.path.join(temp_model_dir, "pytorch_model.bin"))
    model.distilbert.config.save_pretrained(temp_model_dir)
    tokenizer.save_pretrained(temp_model_dir)
 
    del model
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
 
    # Rename safely
    if os.path.exists(output_model_dir):
        old_dir = output_model_dir + "_old"
        if os.path.exists(old_dir):
            shutil.rmtree(old_dir)
        os.rename(output_model_dir, old_dir)
        os.rename(temp_model_dir, output_model_dir)
        shutil.rmtree(old_dir)
    else:
        os.rename(temp_model_dir, output_model_dir)
    print(f"Model artifacts saved to {output_model_dir}")
    
if __name__ == "__main__":
    train_distilbert()
